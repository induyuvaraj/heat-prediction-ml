
# Hyperlocal Urban Heat & Vulnerability Mapping

A Streamlit application that combines satellite-derived NDVI/NDBI values with a Random Forest temperature model to visualize urban heat and assess local heat risk.

## Features

- Interactive Folium heatmap
- Random Forest temperature prediction
- NDVI and NDBI satellite feature extraction through Google Earth Engine
- Local dataset fallback when Earth Engine is unavailable
- Low, moderate, and high heat-risk alerts
- Model MAE and R² metrics

## Dataset

`temperature_data.csv` contains 25,795 complete observations with these columns:

| Column | Description |
| --- | --- |
| `Latitude_x` | Observation latitude |
| `Longitude_x` | Observation longitude |
| `NDVI` | Sentinel-2 vegetation index |
| `NDBI` | Sentinel-2 built-up index |
| `Year` | Observation year |
| `Time` | 1 = morning, 2 = afternoon, 3 = evening |
| `Temp_C` | Observed temperature in degrees Celsius |

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Google Earth Engine authentication

Earth Engine is optional for running the dashboard; it uses nearest dataset values as a fallback.

For live satellite values:

1. Create or select a Google Cloud project and enable the Earth Engine API.
2. Register the project for Google Earth Engine.
3. Set `GEE_PROJECT` to the project ID, or update the default project in `app.py`.
4. Authenticate in the local terminal:

```bash
earthengine authenticate
```

When deployed, provide Earth Engine credentials through the platform's secret mechanism. Do not commit credentials to the repository.

## Run

```bash
streamlit run app.py
```

Open the local URL displayed by Streamlit, choose a location and time, and select **Predict temperature**.

## Additional scripts

- `preprocessing.py` removes duplicate and incomplete dataset rows.
- `Model Training.py` contains the model-training workflow.
- `Data collection.js` exports Landsat and Sentinel-2 data from Google Earth Engine.
- `Heat_NDVI & NDBI_Function.py` documents the NDVI and NDBI functions.
- `Read Me File_How to Run.txt` contains the original setup notes.
