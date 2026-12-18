from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
CDC_FILE = ROOT / "data" / "raw" / "cdc_places_illinois_county_2025.csv"

SELECTED_MEASURES = {
    "DIABETES": "diabetes_pct",
    "OBESITY": "obesity_pct",
    "BPHIGH": "high_blood_pressure_pct",
    "CHD": "coronary_heart_disease_pct",
    "COPD": "copd_pct",
    "CASTHMA": "asthma_pct",
    "DEPRESSION": "depression_pct",
    "CSMOKING": "smoking_pct",
    "LPA": "no_leisure_activity_pct",
    "GHLTH": "fair_poor_health_pct",
    "ACCESS2": "uninsured_18_64_pct",
    "FOODINSECU": "food_insecurity_pct",
    "HOUSINSECU": "housing_insecurity_pct",
    "LACKTRPT": "transportation_insecurity_pct",
    "EMOTIONSPT": "lack_emotional_support_pct",
}

df = pd.read_csv(CDC_FILE, low_memory=False)

filtered = df[
    (df["stateabbr"] == "IL")
    & (df["data_value_type"] == "Age-adjusted prevalence")
    & (df["measureid"].isin(SELECTED_MEASURES))
].copy()

filtered["data_value"] = pd.to_numeric(
    filtered["data_value"],
    errors="coerce",
)

print("Filtered rows:", len(filtered))
print("Counties:", filtered["locationname"].nunique())
print("Measures:", filtered["measureid"].nunique())
print("Missing values:", filtered["data_value"].isna().sum())
filtered["measure_column"] = filtered["measureid"].map(SELECTED_MEASURES)

filtered["county_key"] = (
    filtered["locationname"]
    .astype(str)
    .str.strip()
    .str.upper()
    .str.replace(r"[^A-Z0-9]", "", regex=True)
)

county = filtered.pivot_table(
    index=[
        "locationid",
        "locationname",
        "county_key",
        "totalpopulation",
        "totalpop18plus",
    ],
    columns="measure_column",
    values="data_value",
    aggfunc="first",
).reset_index()

county = county.rename(
    columns={
        "locationid": "county_fips",
        "locationname": "county",
        "totalpopulation": "total_population",
        "totalpop18plus": "adult_population",
    }
)

OUTPUT_FILE = ROOT / "data" / "processed" / "cdc_county_health.csv"
county.to_csv(OUTPUT_FILE, index=False)

print("\nWide county table:", county.shape)
print("Columns:", county.columns.tolist())
print("\nFirst five counties:")
print(
    county[
        [
            "county",
            "total_population",
            "diabetes_pct",
            "obesity_pct",
            "uninsured_18_64_pct",
        ]
    ].head().to_string(index=False)
)
print(f"\nSaved: {OUTPUT_FILE}")