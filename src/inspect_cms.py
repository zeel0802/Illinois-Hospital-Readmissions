from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
CMS_FILE = ROOT / "data" / "raw" / "cms_unplanned_hospital_visits.csv"

df = pd.read_csv(CMS_FILE, low_memory=False, dtype={"Facility ID": str})

print("Rows and columns:", df.shape)
print("\nColumn names:")
print(df.columns.tolist())

illinois = df[df["State"] == "IL"].copy()

print("\nIllinois rows:", len(illinois))
print("Illinois hospitals:", illinois["Facility ID"].nunique())
print("Illinois counties:", illinois["County/Parish"].nunique())

print("\nAvailable measures:")
measures = (
    illinois[["Measure ID", "Measure Name"]]
    .drop_duplicates()
    .sort_values("Measure ID")
)
print(measures.to_string(index=False))

print("\nFirst five Illinois rows:")
print(
    illinois[
        [
            "Facility Name",
            "City/Town",
            "County/Parish",
            "Measure ID",
            "Denominator",
            "Score",
        ]
    ].head().to_string(index=False)
)