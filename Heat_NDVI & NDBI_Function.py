
"""Reference implementations for urban heat index calculations."""


def encode_time(slot):
    if "Morning" in slot:
        return 1
    if "Afternoon" in slot:
        return 2
    return 3


def classify_heat(temp):
    if temp > 45:
        return "High"
    if temp > 40:
        return "Medium"
    return "Low"


def calculate_vulnerability(temp, ndvi, ndbi):
    temp_score = max(0.0, min(1.0, (temp - 30.0) / 30.0))
    ndvi_score = max(0.0, min(1.0, (1.0 - ndvi) / 2.0))
    ndbi_score = max(-1.0, min(1.0, ndbi))
    ndbi_score = (ndbi_score + 1.0) / 2.0
    score = 0.4 * temp_score + 0.3 * ndvi_score + 0.3 * ndbi_score
    return round(max(0.0, min(1.0, score)), 2)


def classify_risk(v):
    if v > 0.7:
        return "High Risk"
    if v > 0.4:
        return "Moderate Risk"
    return "Low Risk"


def get_indices(lat, lon, date):

    point = ee.Geometry.Point([lon, lat])
    start = ee.Date(str(date))
    end = start.advance(15, 'day')

    collection = (
        ee.ImageCollection("COPERNICUS/S2_SR")
        .filterBounds(point)
        .filterDate(start, end)
        .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 20))
    )

    if collection.size().getInfo() == 0:
        return 0, 0

    image = collection.median()

    nir = image.select("B8")
    red = image.select("B4")
    swir = image.select("B11")

    ndvi = nir.subtract(red).divide(nir.add(red))
    ndbi = swir.subtract(nir).divide(swir.add(nir))

    ndvi_val = ndvi.reduceRegion(
        reducer=ee.Reducer.mean(),
        geometry=point,
        scale=10
    ).get("B8").getInfo()

    ndbi_val = ndbi.reduceRegion(
        reducer=ee.Reducer.mean(),
        geometry=point,
        scale=10
    ).get("B11").getInfo()

    return ndvi_val or 0, ndbi_val or 0
