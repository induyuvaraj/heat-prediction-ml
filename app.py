import os
from pathlib import Path

import folium
import pandas as pd
import streamlit as st
from folium.plugins import HeatMap
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from streamlit_folium import st_folium
from urban_heat_utils import (
    calculate_vulnerability,
    classify_heat,
    classify_risk,
    encode_time,
    nearest_indices,
)


DATA_PATH = Path(__file__).resolve().parent / "temperature_data.csv"
FEATURE_COLUMNS = ["Latitude_x", "Longitude_x", "NDVI", "NDBI", "Year", "Time"]


def initialize_gee():
    try:
        import ee

        project = os.getenv("GEE_PROJECT") or "urbanheatmapping"
        ee.Initialize(project=project)
        return ee
    except Exception as exc:
        return exc


def get_indices(ee, lat, lon, date):
    point = ee.Geometry.Point([lon, lat]).buffer(300)
    start = ee.Date(str(date)).advance(-15, "day")
    end = ee.Date(str(date)).advance(15, "day")
    collection = (
        ee.ImageCollection("COPERNICUS/S2_SR")
        .filterBounds(point)
        .filterDate(start, end)
        .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 20))
    )
    if collection.size().getInfo() == 0:
        raise RuntimeError("No cloud-free Sentinel-2 imagery found for this location and date")

    image = collection.median()
    nir = image.select("B8")
    red = image.select("B4")
    swir = image.select("B11")
    ndvi = nir.subtract(red).divide(nir.add(red)).rename("NDVI")
    ndbi = swir.subtract(nir).divide(swir.add(nir)).rename("NDBI")
    indices = ndvi.addBands(ndbi)
    values = indices.reduceRegion(
        reducer=ee.Reducer.mean(),
        geometry=point,
        scale=30,
        maxPixels=1e9,
    ).getInfo()

    ndvi_value = values.get("NDVI")
    ndbi_value = values.get("NDBI")
    if ndvi_value is None or ndbi_value is None:
        raise RuntimeError("Sentinel-2 indices could not be calculated")
    return float(ndvi_value), float(ndbi_value)


@st.cache_data
def load_data():
    data = pd.read_csv(DATA_PATH)
    required = set(FEATURE_COLUMNS + ["Temp_C"])
    missing = required.difference(data.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {', '.join(sorted(missing))}")
    if data[list(required)].isna().any().any():
        raise ValueError("Dataset contains missing values")
    return data


@st.cache_resource
def train_model(data):
    features = data[FEATURE_COLUMNS]
    target = data["Temp_C"]
    x_train, x_test, y_train, y_test = train_test_split(
        features, target, test_size=0.2, random_state=42
    )
    model = RandomForestRegressor(n_estimators=200, random_state=42, n_jobs=-1)
    model.fit(x_train, y_train)
    prediction = model.predict(x_test)
    return model, mean_absolute_error(y_test, prediction), r2_score(y_test, prediction)


st.set_page_config(page_title="Urban Heat Alert System", layout="wide")
st.title("Hyperlocal Urban Heat & Vulnerability Mapping")
st.caption("Predict local temperature, assess heat risk, and view spatial hotspots.")

try:
    data = load_data()
except Exception as exc:
    st.error(f"Could not load the dataset: {exc}")
    st.stop()

model, mae, r2 = train_model(data)
metric_col1, metric_col2 = st.columns(2)
metric_col1.metric("Mean absolute error", f"{mae:.2f} °C")
metric_col2.metric("R² score", f"{r2:.2f}")

st.sidebar.header("Location and time")
lat = st.sidebar.number_input(
    "Latitude",
    min_value=-90.0,
    max_value=90.0,
    value=float(data["Latitude_x"].mean()),
    format="%.6f",
)
lon = st.sidebar.number_input(
    "Longitude",
    min_value=-180.0,
    max_value=180.0,
    value=float(data["Longitude_x"].mean()),
    format="%.6f",
)
date = st.sidebar.date_input("Select date")
time_slot = st.sidebar.selectbox(
    "Select time",
    ["Morning (9-12)", "Afternoon (12-3)", "Evening (3-6)"],
)
predict_button = st.sidebar.button("Predict temperature", type="primary")

st.subheader("Urban heat map")
center = [float(data["Latitude_x"].mean()), float(data["Longitude_x"].mean())]
heat_map = folium.Map(location=center, zoom_start=11, tiles="OpenStreetMap")
HeatMap(
    data[["Latitude_x", "Longitude_x", "Temp_C"]].values.tolist(),
    radius=35,
    blur=25,
).add_to(heat_map)
st_folium(heat_map, width="100%", height=500)

if predict_button:
    with st.spinner("Retrieving satellite indices..."):
        ee = initialize_gee()
        if isinstance(ee, Exception):
            ndvi, ndbi = nearest_indices(data, lat, lon, date.year, time_slot)
            st.warning("Live Google Earth Engine data is unavailable. Using the nearest available dataset values.")
        else:
            try:
                ndvi, ndbi = get_indices(ee, lat, lon, date)
            except Exception as exc:
                ndvi, ndbi = nearest_indices(data, lat, lon, date.year, time_slot)
                st.warning(f"Live indices unavailable; used dataset fallback. ({exc})")

    prediction = model.predict(
        pd.DataFrame(
            [[lat, lon, ndvi, ndbi, date.year, encode_time(time_slot)]],
            columns=FEATURE_COLUMNS,
        )
    )[0]
    vulnerability = calculate_vulnerability(prediction, ndvi, ndbi)
    risk = classify_risk(vulnerability)
    heat_level = classify_heat(prediction)

    st.session_state.prediction = {
        "temperature": float(prediction),
        "vulnerability": vulnerability,
        "risk": risk,
        "heat": heat_level,
        "lat": lat,
        "lon": lon,
    }

result = st.session_state.get("prediction")
if result:
    st.subheader("Prediction result")
    result_col1, result_col2, result_col3 = st.columns(3)
    result_col1.metric("Temperature", f"{result['temperature']:.2f} °C")
    result_col2.metric("Vulnerability score", f"{result['vulnerability']:.2f}")
    result_col3.metric("Heat level", result["heat"])

    if result["risk"] == "High Risk":
        st.error(f"Severe heat alert: {result['risk']}")
    elif result["risk"] == "Moderate Risk":
        st.warning(f"Moderate heat risk: {result['risk']}")
    else:
        st.success(f"Low heat risk: {result['risk']}")

    result_map = folium.Map(
        location=[result["lat"], result["lon"]],
        zoom_start=14,
        tiles="OpenStreetMap",
    )
    color = (
        "red"
        if result["risk"] == "High Risk"
        else "orange"
        if result["risk"] == "Moderate Risk"
        else "green"
    )
    folium.Marker(
        [result["lat"], result["lon"]],
        popup=f"{result['temperature']:.2f} °C",
        icon=folium.Icon(color=color),
    ).add_to(result_map)
    st_folium(result_map, width="100%", height=450)
