from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
CMS_FILE = ROOT / "data" / "raw" / "cms_unplanned_hospital_visits.csv"
OUTPUT_FILE = ROOT / "data" / "processed" / "cms_readmissions_illinois.csv"

READMISSION_MEASURES = {
    "READM_30_AMI": "Heart attack",
    "READM_30_CABG": "Coronary artery bypass graft",
    "READM_30_COPD": "COPD",
    "READM_30_HF": "Heart failure",
    "READM_30_HIP_KNEE": "Hip/knee replacement",
    "READM_30_PN": "Pneumonia",
    "Hybrid_HWR": "Hospital-wide",
}

df = pd.read_csv(CMS_FILE, low_memory=False, dtype={"Facility ID": str})

readmissions = df[
    (df["State"] == "IL")
    & (df["Measure ID"].isin(READMISSION_MEASURES))
].copy()

readmissions["condition"] = readmissions["Measure ID"].map(
    READMISSION_MEASURES
)

readmissions["score"] = pd.to_numeric(
    readmissions["Score"],
    errors="coerce",
)
readmissions["denominator"] = pd.to_numeric(
    readmissions["Denominator"],
    errors="coerce",
)

readmissions["county_key"] = (
    readmissions["County/Parish"]
    .astype(str)
    .str.strip()
    .str.upper()
    .str.replace(r"[^A-Z0-9]", "", regex=True)
)

readmissions = readmissions.rename(
    columns={
        "Facility ID": "facility_id",
        "Facility Name": "facility_name",
        "City/Town": "city",
        "County/Parish": "county",
        "Measure ID": "measure_id",
        "Measure Name": "measure_name",
        "Compared to National": "compared_to_national",
        "Start Date": "start_date",
        "End Date": "end_date",
    }
)

columns = [
    "facility_id",
    "facility_name",
    "city",
    "county",
    "county_key",
    "measure_id",
    "measure_name",
    "condition",
    "denominator",
    "score",
    "compared_to_national",
    "start_date",
    "end_date",
]

readmissions = readmissions[columns]
readmissions.to_csv(OUTPUT_FILE, index=False)

print("Cleaned rows:", len(readmissions))
print("Hospitals:", readmissions["facility_id"].nunique())
print("Counties:", readmissions["county"].nunique())
print("Reported scores:", readmissions["score"].notna().sum())
print("Missing scores:", readmissions["score"].isna().sum())

print("\nRows by condition:")
print(readmissions["condition"].value_counts().to_string())

print(f"\nSaved: {OUTPUT_FILE}")