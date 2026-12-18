from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from scipy.stats import pearsonr


PROJECT_ROOT = Path(__file__).resolve().parents[1]
JOINED_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "joined_hospital_readmissions_risk.csv"
)
FIGURES = PROJECT_ROOT / "figures"
REPORTS = PROJECT_ROOT / "reports"


def weighted_rate(data):
    return (
        (data["score"] * data["denominator"]).sum()
        / data["denominator"].sum()
    )


def main():
    FIGURES.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)

    joined = pd.read_csv(JOINED_FILE, dtype={"facility_id": str})
    reported = joined.dropna(subset=["score", "denominator"]).copy()

    correlation_rows = []

    for condition, group in reported.groupby("condition"):
        clean = group.dropna(
            subset=["score", "community_risk_score"]
        )
        correlation, p_value = pearsonr(
            clean["community_risk_score"],
            clean["score"],
        )

        correlation_rows.append(
            {
                "condition": condition,
                "hospitals": len(clean),
                "pearson_r": correlation,
                "p_value": p_value,
            }
        )

    correlations = pd.DataFrame(correlation_rows).sort_values(
        "pearson_r", key=lambda values: values.abs(), ascending=False
    )

    correlations.to_csv(
        REPORTS / "community_risk_correlations.csv",
        index=False,
    )

    print("Community-risk correlation by condition:")
    print(correlations.round(3).to_string(index=False))

    condition_rates = (
        reported.groupby("condition")
        .apply(weighted_rate, include_groups=False)
        .sort_values(ascending=False)
    )

    plt.figure(figsize=(10, 6))
    condition_rates.plot(kind="bar", color="#2563eb")
    plt.ylabel("Weighted readmission rate (%)")
    plt.xlabel("Condition")
    plt.title("Illinois 30-Day Readmission Rate by Condition")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig(FIGURES / "readmission_by_condition.png", dpi=200)
    plt.close()

    hospital_wide = reported[
        reported["condition"] == "Hospital-wide"
    ].copy()

    quartile_order = [
        "Lowest risk",
        "Lower-middle risk",
        "Upper-middle risk",
        "Highest risk",
    ]

    quartile_rates = (
        hospital_wide.groupby("community_risk_quartile")
        .apply(weighted_rate, include_groups=False)
        .reindex(quartile_order)
    )

    plt.figure(figsize=(9, 6))
    quartile_rates.plot(kind="bar", color="#0f766e")
    plt.ylabel("Weighted readmission rate (%)")
    plt.xlabel("Community-risk quartile")
    plt.title("Hospital-Wide Readmissions by Community Risk")
    plt.xticks(rotation=20, ha="right")
    plt.tight_layout()
    plt.savefig(FIGURES / "readmission_by_risk_quartile.png", dpi=200)
    plt.close()

    plt.figure(figsize=(9, 6))
    plt.scatter(
        hospital_wide["community_risk_score"],
        hospital_wide["score"],
        alpha=0.7,
    )
    plt.xlabel("Community-risk score")
    plt.ylabel("Hospital-wide readmission rate (%)")
    plt.title("Community Risk vs Hospital-Wide Readmissions")
    plt.tight_layout()
    plt.savefig(FIGURES / "risk_vs_readmissions_scatter.png", dpi=200)
    plt.close()

    print("\nSaved charts:")
    print(FIGURES / "readmission_by_condition.png")
    print(FIGURES / "readmission_by_risk_quartile.png")
    print(FIGURES / "risk_vs_readmissions_scatter.png")
    print("Saved:", REPORTS / "community_risk_correlations.csv")


if __name__ == "__main__":
    main()