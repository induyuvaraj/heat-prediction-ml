from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split


FEATURE_COLUMNS = ["Latitude_x", "Longitude_x", "NDVI", "NDBI", "Year", "Time"]
DATA_PATH = Path(__file__).resolve().parent / "temperature_data.csv"


def train_model(data):
    features = data[FEATURE_COLUMNS]
    target = data["Temp_C"]
    x_train, x_test, y_train, y_test = train_test_split(
        features,
        target,
        test_size=0.2,
        random_state=42,
    )
    model = RandomForestRegressor(n_estimators=200, random_state=42, n_jobs=-1)
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)
    return model, mean_absolute_error(y_test, predictions), r2_score(y_test, predictions)


def main():
    data = pd.read_csv(DATA_PATH)
    model, mae, r2 = train_model(data)
    print(f"MAE: {mae:.2f} °C")
    print(f"R²: {r2:.2f}")
    print(f"Trees: {model.n_estimators}")


if __name__ == "__main__":
    main()