import sqlite3
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED = PROJECT_ROOT / "data" / "processed"
DATABASE_FILE = PROCESSED / "illinois_hospital_readmissions.db"

TABLES = {
    "county_health_risk": "cdc_county_risk.csv",
    "hospital_info": "cms_hospital_info_illinois.csv",
    "readmissions": "cms_readmissions_illinois.csv",
    "joined_readmissions_risk": "joined_hospital_readmissions_risk.csv",
}


def main():
    with sqlite3.connect(DATABASE_FILE) as connection:
        for table_name, file_name in TABLES.items():
            data = pd.read_csv(
                PROCESSED / file_name,
                dtype={"facility_id": str},
            )

            data.to_sql(
                table_name,
                connection,
                if_exists="replace",
                index=False,
            )

            print(f"Loaded {table_name}: {len(data)} rows")

        print("\nTables in database:")
        tables = pd.read_sql_query(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            ORDER BY name
            """,
            connection,
        )
        print(tables.to_string(index=False))

    print("\nSaved:", DATABASE_FILE)


if __name__ == "__main__":
    main()