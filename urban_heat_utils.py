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


def classify_risk(value):
    if value > 0.7:
        return "High Risk"
    if value > 0.4:
        return "Moderate Risk"
    return "Low Risk"


def nearest_indices(data, lat, lon, year, time_slot):
    candidates = data.copy()
    candidates["distance"] = (
        (candidates["Latitude_x"] - lat) ** 2
        + (candidates["Longitude_x"] - lon) ** 2
    )
    year_candidates = candidates[candidates["Year"] == year]
    if not year_candidates.empty:
        candidates = year_candidates
    time_candidates = candidates[candidates["Time"] == encode_time(time_slot)]
    if not time_candidates.empty:
        candidates = time_candidates
    row = candidates.sort_values("distance").iloc[0]
    return float(row["NDVI"]), float(row["NDBI"])
