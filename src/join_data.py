from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED = PROJECT_ROOT / "data" / "processed"

READMISSIONS_FILE = PROCESSED / "cms_readmissions_illinois.csv"
HOSPITAL_INFO_FILE = PROCESSED / "cms_hospital_info_illinois.csv"
CDC_FILE = PROCESSED / "cdc_county_health.csv"
OUTPUT_FILE = PROCESSED / "joined_hospital_readmissions.csv"


def main():
    readmissions = pd.read_csv(
        READMISSIONS_FILE, dtype={"facility_id": str}
    )
    hospital_info = pd.read_csv(
        HOSPITAL_INFO_FILE, dtype={"facility_id": str}
    )
    cdc = pd.read_csv(CDC_FILE)

    hospital_columns = [
        "facility_id",
        "address",
        "state",
        "zip_code",
        "telephone_number",
        "hospital_type",
        "hospital_ownership",
        "emergency_services",
        "overall_rating",
    ]

    joined = readmissions.merge(
        hospital_info[hospital_columns],
        on="facility_id",
        how="left",
        validate="many_to_one",
    )

    cdc = cdc.rename(columns={"county": "cdc_county"})

    joined = joined.merge(
        cdc,
        on="county_key",
        how="left",
        validate="many_to_one",
    )

    joined.to_csv(OUTPUT_FILE, index=False)

    print("Readmission rows before join:", len(readmissions))
    print("Rows after join:", len(joined))
    print("Hospitals:", joined["facility_id"].nunique())
    print("Counties:", joined["county"].nunique())
    print(
        "Rows matched to hospital information:",
        joined["hospital_type"].notna().sum(),
    )
    print(
        "Hospitals matched to hospital information:",
        joined.loc[joined["hospital_type"].notna(), "facility_id"].nunique(),
    )
    print("Rows matched to CDC county data:", joined["cdc_county"].notna().sum())
    print(
        "Counties matched to CDC data:",
        joined.loc[joined["cdc_county"].notna(), "county_key"].nunique(),
    )
    print("Reported readmission scores:", joined["score"].notna().sum())

    unmatched = sorted(
        joined.loc[joined["cdc_county"].isna(), "county_key"].unique()
    )
    print("Unmatched county keys:", unmatched)
    print("Saved:", OUTPUT_FILE)


if __name__ == "__main__":
    main()