from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_FILE = PROJECT_ROOT / "data" / "raw" / "cms_hospital_general_information.csv"
OUTPUT_FILE = PROJECT_ROOT / "data" / "processed" / "cms_hospital_info_illinois.csv"


def main():
    hospitals = pd.read_csv(INPUT_FILE, dtype=str)

    illinois = hospitals[hospitals["State"] == "IL"].copy()

    cleaned = illinois[
        [
            "Facility ID",
            "Facility Name",
            "Address",
            "City/Town",
            "State",
            "ZIP Code",
            "County/Parish",
            "Telephone Number",
            "Hospital Type",
            "Hospital Ownership",
            "Emergency Services",
            "Hospital overall rating",
        ]
    ].rename(
        columns={
            "Facility ID": "facility_id",
            "Facility Name": "facility_name",
            "Address": "address",
            "City/Town": "city",
            "State": "state",
            "ZIP Code": "zip_code",
            "County/Parish": "county",
            "Telephone Number": "telephone_number",
            "Hospital Type": "hospital_type",
            "Hospital Ownership": "hospital_ownership",
            "Emergency Services": "emergency_services",
            "Hospital overall rating": "overall_rating",
        }
    )

    cleaned["facility_id"] = cleaned["facility_id"].str.strip()
    cleaned["county_key"] = (
        cleaned["county"]
        .str.upper()
        .str.replace(r"[^A-Z0-9]", "", regex=True)
    )
    cleaned["overall_rating"] = pd.to_numeric(
        cleaned["overall_rating"], errors="coerce"
    )
    cleaned["emergency_services"] = cleaned["emergency_services"].map(
        {"Yes": True, "No": False}
    )

    cleaned = cleaned.sort_values("facility_name")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(OUTPUT_FILE, index=False)

    print("Cleaned rows:", len(cleaned))
    print("Hospitals:", cleaned["facility_id"].nunique())
    print("Counties:", cleaned["county"].nunique())
    print("Duplicate facility IDs:", cleaned["facility_id"].duplicated().sum())
    print("Hospitals with a rating:", cleaned["overall_rating"].notna().sum())
    print("Hospitals without a rating:", cleaned["overall_rating"].isna().sum())
    print("Saved:", OUTPUT_FILE)


if __name__ == "__main__":
    main()