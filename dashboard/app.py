from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
JOINED_FILE = ROOT / "data" / "processed" / "joined_hospital_readmissions_risk.csv"
COUNTY_RISK_FILE = ROOT / "data" / "processed" / "cdc_county_risk.csv"

st.set_page_config(page_title="Illinois Hospital Readmissions", layout="wide")
st.title("Illinois Hospital Readmissions & Community Health Risk")
st.caption("CMS hospital readmissions joined with CDC PLACES county health data")

joined = pd.read_csv(JOINED_FILE, dtype={"facility_id": str})
county_risk = pd.read_csv(COUNTY_RISK_FILE)
reported = joined.dropna(subset=["score", "denominator"]).copy()
reported["weighted_score"] = reported["score"] * reported["denominator"]

col1, col2, col3, col4 = st.columns(4)
col1.metric("Reporting hospitals", reported["facility_id"].nunique())
col2.metric("Counties", joined["county"].nunique())
col3.metric("Reported scores", int(joined["score"].notna().sum()))
col4.metric("Hospital-condition rows", len(joined))

def weighted_rate(data, group_col):
    summary = (
        data.groupby(group_col)
        .agg(
            reporting_hospitals=("facility_id", "nunique"),
            weighted_score=("weighted_score", "sum"),
            total_denominator=("denominator", "sum"),
        )
        .reset_index()
    )
    summary["weighted_readmission_rate"] = (
        summary["weighted_score"] / summary["total_denominator"]
    )
    return summary

st.subheader("Readmission rate by condition")
condition_summary = weighted_rate(reported, "condition").sort_values(
    "weighted_readmission_rate", ascending=False
)
st.bar_chart(condition_summary.set_index("condition")["weighted_readmission_rate"])
st.dataframe(
    condition_summary[["condition", "reporting_hospitals", "weighted_readmission_rate"]],
    use_container_width=True,
    hide_index=True,
)

hospital_wide = reported[reported["condition"] == "Hospital-wide"].copy()

st.subheader("Hospital-wide readmissions by community-risk quartile")
risk_summary = weighted_rate(hospital_wide, "community_risk_quartile")
order = ["Lowest risk", "Lower-middle risk", "Upper-middle risk", "Highest risk"]
risk_summary["community_risk_quartile"] = pd.Categorical(
    risk_summary["community_risk_quartile"], categories=order, ordered=True
)
risk_summary = risk_summary.sort_values("community_risk_quartile")
st.bar_chart(risk_summary.set_index("community_risk_quartile")["weighted_readmission_rate"])
st.write("Rates are nearly flat across quartiles (16.27%-16.64%, r = 0.068).")

st.subheader("Hospital-wide readmissions by CMS overall rating")
rating_summary = weighted_rate(
    hospital_wide.dropna(subset=["overall_rating"]), "overall_rating"
).sort_values("overall_rating")
st.bar_chart(rating_summary.set_index("overall_rating")["weighted_readmission_rate"])

st.subheader("Community risk vs hospital-wide readmissions")
scatter = hospital_wide[hospital_wide["denominator"] >= 500]
st.scatter_chart(scatter, x="community_risk_score", y="score")

st.subheader("Highest community-risk counties")
st.dataframe(
    county_risk.nlargest(10, "community_risk_score")[
        ["county", "community_risk_score", "community_risk_quartile"]
    ],
    use_container_width=True,
    hide_index=True,
)

st.subheader("Hospital explorer")
condition = st.selectbox("Condition", sorted(joined["condition"].unique()))
explorer = joined[joined["condition"] == condition].sort_values("score", ascending=False)
st.dataframe(
    explorer[
        [
            "facility_name",
            "city",
            "county",
            "score",
            "denominator",
            "overall_rating",
            "community_risk_quartile",
        ]
    ],
    use_container_width=True,
    hide_index=True,
)

st.subheader("Key findings and limitations")
st.markdown(
    """
- Heart failure had the highest weighted readmission rate at 21.42%.
- Hospital-wide rates were nearly flat across community-risk quartiles.
- County measures describe the hospital's county, not each patient's personal risk.
- County-level associations do not prove causation.
- Some hospitals have missing or suppressed scores.
"""
)