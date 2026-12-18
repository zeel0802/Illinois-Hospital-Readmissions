from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED = PROJECT_ROOT / "data" / "processed"

CDC_FILE = PROCESSED / "cdc_county_health.csv"
JOINED_FILE = PROCESSED / "joined_hospital_readmissions.csv"
COUNTY_OUTPUT = PROCESSED / "cdc_county_risk.csv"
JOINED_OUTPUT = PROCESSED / "joined_hospital_readmissions_risk.csv"

RISK_MEASURES = [
    "diabetes_pct",
    "obesity_pct",
    "high_blood_pressure_pct",
    "smoking_pct",
    "no_leisure_activity_pct",
    "fair_poor_health_pct",
    "uninsured_18_64_pct",
    "food_insecurity_pct",
    "housing_insecurity_pct",
    "transportation_insecurity_pct",
    "lack_emotional_support_pct",
]


def main():
    counties = pd.read_csv(CDC_FILE)
    joined = pd.read_csv(JOINED_FILE, dtype={"facility_id": str})

    z_scores = pd.DataFrame(index=counties.index)

    for measure in RISK_MEASURES:
        mean = counties[measure].mean()
        standard_deviation = counties[measure].std()
        z_scores[measure] = (counties[measure] - mean) / standard_deviation

    counties["community_risk_score"] = z_scores.mean(axis=1)
    counties["community_risk_quartile"] = pd.qcut(
        counties["community_risk_score"],
        q=4,
        labels=[
            "Lowest risk",
            "Lower-middle risk",
            "Upper-middle risk",
            "Highest risk",
        ],
    )
    quartile_order = {
    "Lowest risk": 1,
    "Lower-middle risk": 2,
    "Upper-middle risk": 3,
    "Highest risk": 4,
    }
    counties["community_risk_quartile_order"] = (
    counties["community_risk_quartile"].astype(str).map(quartile_order)
    )

    risk_columns = [
        "county_key",
        "community_risk_score",
        "community_risk_quartile",
        "community_risk_quartile_order",
    ]

    joined_with_risk = joined.merge(
        counties[risk_columns],
        on="county_key",
        how="left",
        validate="many_to_one",
    )

    counties.to_csv(COUNTY_OUTPUT, index=False)
    joined_with_risk.to_csv(JOINED_OUTPUT, index=False)

    print("Counties scored:", len(counties))
    print("Missing risk scores:", counties["community_risk_score"].isna().sum())
    print("\nCounties by risk quartile:")
    print(counties["community_risk_quartile"].value_counts().to_string())

    print("\nHighest-risk counties:")
    print(
        counties.nlargest(5, "community_risk_score")[
            ["county", "community_risk_score"]
        ].to_string(index=False)
    )

    print("\nLowest-risk counties:")
    print(
        counties.nsmallest(5, "community_risk_score")[
            ["county", "community_risk_score"]
        ].to_string(index=False)
    )

    print("\nJoined rows:", len(joined_with_risk))
    print("Joined rows with risk score:", joined_with_risk["community_risk_score"].notna().sum())
    print("Saved:", COUNTY_OUTPUT)
    print("Saved:", JOINED_OUTPUT)


if __name__ == "__main__":
    main()