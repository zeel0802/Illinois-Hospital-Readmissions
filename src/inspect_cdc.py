from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
CDC_FILE = ROOT / "data" / "raw" / "cdc_places_illinois_county_2025.csv"

df = pd.read_csv(CDC_FILE, low_memory=False)

print("Rows and columns:", df.shape)
print("\nColumn names:")
print(df.columns.tolist())

print("\nNumber of counties:", df["locationname"].nunique())
print("Number of measures:", df["measure"].nunique())
print("Data value types:", df["data_value_type"].unique().tolist())

print("\nFirst five rows:")
print(
    df[
        [
            "locationname",
            "category",
            "measure",
            "data_value_type",
            "data_value",
        ]
    ].head().to_string(index=False)
)
print("\nAvailable measures:")

measures = (
    df[["measureid", "measure"]]
    .drop_duplicates()
    .sort_values("measureid")
)

print(measures.to_string(index=False))