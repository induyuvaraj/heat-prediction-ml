from pathlib import Path

import pandas as pd


DATA_PATH = Path(__file__).resolve().parent / "temperature_data.csv"
OUTPUT_PATH = Path(__file__).resolve().parent / "temperature_data_clean.csv"


def clean_dataset(input_path=DATA_PATH, output_path=OUTPUT_PATH):
    data = pd.read_csv(input_path)
    original_rows = len(data)
    data = data.drop_duplicates()
    data = data.dropna()
    data.to_csv(output_path, index=False)
    return original_rows - len(data)


if __name__ == "__main__":
    removed = clean_dataset()
    print(f"Removed {removed} duplicate or incomplete rows.")
