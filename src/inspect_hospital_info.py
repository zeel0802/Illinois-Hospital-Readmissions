from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_FILE = PROJECT_ROOT / "data" / "raw" / "cms_hospital_general_information.csv"


def main():
    hospitals = pd.read_csv(INPUT_FILE, dtype=str)

    print("Rows and columns:", hospitals.shape)
    print("\nColumns:")
    for column in hospitals.columns:
        print("-", column)

    illinois = hospitals[hospitals["State"] == "IL"].copy()

    print("\nIllinois rows:", len(illinois))
    print("Illinois hospitals:", illinois["Facility ID"].nunique())
    print("Illinois counties:", illinois["County/Parish"].nunique())

    columns_to_check = [
        "Hospital Type",
        "Hospital Ownership",
        "Emergency Services",
        "Hospital overall rating",
    ]

    for column in columns_to_check:
        if column in illinois.columns:
            print(f"\n{column}:")
            print(illinois[column].value_counts(dropna=False).to_string())


if __name__ == "__main__":
    main()