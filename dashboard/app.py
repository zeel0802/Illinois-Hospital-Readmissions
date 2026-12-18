from pathlib import Path

import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
CDC_FILE = ROOT / "data" / "raw" / "cdc_places_illinois_county_2025.csv"

st.set_page_config(
    page_title="Illinois Hospital Readmissions",
    layout="wide",
)

st.title("Illinois Hospital Readmissions & Community Health Risk")
st.caption("Live project dashboard - updates as we build each step")

df = pd.read_csv(CDC_FILE, low_memory=False)

col1, col2, col3 = st.columns(3)
col1.metric("CDC rows", f"{len(df):,}")
col2.metric("Illinois counties", df["locationname"].nunique())
col3.metric("Health measures", df["measure"].nunique())

st.subheader("Explore CDC county health measures")

selected_measure = st.selectbox(
    "Choose a health measure",
    sorted(df["measure"].unique()),
)

selected_type = st.radio(
    "Choose value type",
    sorted(df["data_value_type"].unique()),
    horizontal=True,
)

filtered = df[
    (df["measure"] == selected_measure)
    & (df["data_value_type"] == selected_type)
].copy()

filtered = filtered.sort_values("data_value", ascending=False)

st.subheader(f"Top 15 counties: {selected_measure}")

chart_data = filtered.head(15).set_index("locationname")[["data_value"]]
st.bar_chart(chart_data)

st.subheader("County data")
st.dataframe(
    filtered[
        [
            "locationname",
            "measure",
            "data_value_type",
            "data_value",
            "totalpopulation",
        ]
    ],
    use_container_width=True,
    hide_index=True,
)
COUNTY_FILE = ROOT / "data" / "processed" / "cdc_county_health.csv"

st.subheader("Cleaned CDC county table")

if COUNTY_FILE.exists():
    county = pd.read_csv(COUNTY_FILE)

    st.write(
        f"Cleaned table: {len(county)} counties × {len(county.columns)} columns"
    )

    st.dataframe(
        county,
        use_container_width=True,
        hide_index=True,
    )
else:
    st.warning("Run python src\\clean_cdc.py to create the cleaned county table.")
    JOINED_FILE = (
    ROOT
    / "data"
    / "processed"
    / "joined_hospital_readmissions_risk.csv"
)
COUNTY_RISK_FILE = ROOT / "data" / "processed" / "cdc_county_risk.csv"
JOINED_FILE = (
    ROOT
    / "data"
    / "processed"
    / "joined_hospital_readmissions_risk.csv"
)
COUNTY_RISK_FILE = ROOT / "data" / "processed" / "cdc_county_risk.csv"

st.subheader("Hospital readmissions and community risk")

if JOINED_FILE.exists():
    joined = pd.read_csv(JOINED_FILE, dtype={"facility_id": str})

    metric1, metric2, metric3 = st.columns(3)
    metric1.metric("Hospitals", joined["facility_id"].nunique())
    metric2.metric("Counties", joined["county"].nunique())
    metric3.metric("Reported scores", int(joined["score"].notna().sum()))

    reported = joined.dropna(subset=["score", "denominator"]).copy()
    reported["weighted_score"] = (
        reported["score"] * reported["denominator"]
    )

    condition_summary = (
        reported.groupby("condition")
        .agg(
            reporting_hospitals=("facility_id", "nunique"),
            total_denominator=("denominator", "sum"),
            weighted_score=("weighted_score", "sum"),
        )
        .reset_index()
    )

    condition_summary["weighted_readmission_rate"] = (
        condition_summary["weighted_score"]
        / condition_summary["total_denominator"]
    )

    condition_summary = condition_summary.sort_values(
        "weighted_readmission_rate", ascending=False
    )

    st.write("Denominator-weighted readmission rate by condition")
    st.bar_chart(
        condition_summary.set_index("condition")[
            "weighted_readmission_rate"
        ]
    )
    st.dataframe(
        condition_summary[
            [
                "condition",
                "reporting_hospitals",
                "weighted_readmission_rate",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )
else:
    st.warning("Run python src\\join_data.py and python src\\create_risk_score.py first.")

if COUNTY_RISK_FILE.exists():
    county_risk = pd.read_csv(COUNTY_RISK_FILE)

    st.write("Highest community-risk counties")
    st.dataframe(
        county_risk.nlargest(10, "community_risk_score")[
            [
                "county",
                "community_risk_score",
                "community_risk_quartile",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )
st.subheader("Project progress")
st.markdown(
    """
    - [x] Project setup
    - [x] CDC PLACES Illinois data downloaded
    - [x] Live dashboard created
    - [x] CDC data cleaned into one row per county
    - [ ] CMS hospital readmission data
    - [ ] CMS hospital information
    - [ ] Clean and join datasets
    - [ ] SQLite database and SQL analysis
    - [ ] Final Power BI or Tableau dashboard
    - [ ] GitHub README and executive summary
    - [x] Hospital, readmission, and CDC data joined
    - [x] Community-risk score created
    """
)