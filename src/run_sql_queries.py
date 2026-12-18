import sqlite3
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "illinois_hospital_readmissions.db"
)
SQL_FILE = PROJECT_ROOT / "sql" / "analysis_queries.sql"


def main():
    sql_text = SQL_FILE.read_text(encoding="utf-8")
    queries = [
        query.strip()
        for query in sql_text.split(";")
        if query.strip()
    ]

    with sqlite3.connect(DATABASE_FILE) as connection:
        for number, query in enumerate(queries, start=1):
            print(f"\nQuery {number}")
            print("-" * 40)
            result = pd.read_sql_query(query, connection)
            print(result.to_string(index=False))


if __name__ == "__main__":
    main()