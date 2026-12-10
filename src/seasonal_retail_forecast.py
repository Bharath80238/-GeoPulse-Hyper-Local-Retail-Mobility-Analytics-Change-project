"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Multi-Horizon Seasonal Footfall & Retail Turnover Forecaster
Author: Amit Prajapati (Member 3 - Spatial Mobility & Retail Catchment Analyst)
Role: Member 3 - Infotact Batch 22.1
"""

import os
import json
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
SVI_CSV = os.path.join(REPORTS_DIR, "store_viability_rankings.csv")
MONETIZATION_CSV = os.path.join(REPORTS_DIR, "catchment_monetization_estimates.csv")
WEATHER_CSV = os.path.join(REPORTS_DIR, "weather_precipitation_elasticity.csv")
OUTPUT_FORECAST_CSV = os.path.join(REPORTS_DIR, "seasonal_demand_forecasts.csv")
OUTPUT_SUMMARY_JSON = os.path.join(REPORTS_DIR, "seasonal_forecast_summary.json")

# Quarterly Melbourne CBD seasonal demand multipliers by commercial precinct
# Q1: Back-to-Uni & Summer Festival, Q2: Autumn Office Peak, Q3: Winter Weather Shift, Q4: Spring Racing & Christmas
PRECINCT_SEASONALITY_INDEX = {
    "Central Retail Core (Bourke St Mall)": {"Q1": 1.02, "Q2": 0.96, "Q3": 0.92, "Q4": 1.24},
    "Flinders Transit Hub (Commuter Spine)": {"Q1": 1.04, "Q2": 1.06, "Q3": 0.95, "Q4": 1.08},
    "Southbank Promenade & Waterfront": {"Q1": 1.15, "Q2": 0.88, "Q3": 0.78, "Q4": 1.22},
    "Chinatown & East End Dining": {"Q1": 1.00, "Q2": 0.98, "Q3": 0.94, "Q4": 1.14},
    "Docklands Harbourside Precinct": {"Q1": 1.18, "Q2": 0.85, "Q3": 0.74, "Q4": 1.26},
    "Northern University Corridor": {"Q1": 1.22, "Q2": 1.12, "Q3": 0.98, "Q4": 0.84},
}


def adjust_quarter_multiplier(base_mult, exposure_class, quarter):
    """Adjust winter/wet-season multiplier for weather-protected arcades vs open waterfronts."""
    if quarter in ("Q2", "Q3"):
        if "Covered" in str(exposure_class):
            return base_mult + 0.09
        if "High Exposure" in str(exposure_class):
            return max(0.65, base_mult - 0.06)
    return base_mult


def classify_seasonal_posture(swing_pct, peak_quarter):
    """Recommend inventory and promotional staffing posture based on seasonal amplitude."""
    if swing_pct >= 35.0:
        return f"High Seasonality ({peak_quarter} Peak) - Scale casual stock & flex leases"
    if swing_pct >= 18.0:
        return f"Moderate Seasonality ({peak_quarter} Peak) - Pre-stock 4 weeks ahead"
    return "All-Season Stable Anchor - Steady inventory replenishment"


def generate_seasonal_forecasts():
    print("=" * 70)
    print("GeoPulse: Modeling Q1-Q4 Seasonal Footfall & Retail Revenue Forecasts")
    print("=" * 70)

    for path in (SVI_CSV, MONETIZATION_CSV, WEATHER_CSV):
        if not os.path.exists(path):
            raise FileNotFoundError(f"Missing prerequisite report: {path}")

    df_svi = pd.read_csv(SVI_CSV)[[
        "sensor_id", "sensor_name", "precinct_name", "store_viability_index", "avg_hourly_footfall"
    ]]
    df_mon = pd.read_csv(MONETIZATION_CSV)[[
        "sensor_id", "recommended_tenant", "estimated_annual_turnover_aud"
    ]]
    df_wth = pd.read_csv(WEATHER_CSV)[["sensor_id", "exposure_classification"]]

    df = df_svi.merge(df_mon, on="sensor_id", how="inner").merge(df_wth, on="sensor_id", how="left")
    df["exposure_classification"] = df["exposure_classification"].fillna("Standard Open Street Boulevard")

    rows = []
    quarters = ("Q1", "Q2", "Q3", "Q4")

    for _, row in df.iterrows():
        precinct = row["precinct_name"]
        exposure = row["exposure_classification"]
        base_quarter_gmv = float(row["estimated_annual_turnover_aud"]) / 4.0
        base_footfall = float(row["avg_hourly_footfall"])

        p_mults = PRECINCT_SEASONALITY_INDEX.get(
            precinct, {"Q1": 1.0, "Q2": 1.0, "Q3": 1.0, "Q4": 1.0}
        )
        adj_mults = {q: adjust_quarter_multiplier(p_mults[q], exposure, q) for q in quarters}

        q_turnovers = {q: round(base_quarter_gmv * adj_mults[q], 2) for q in quarters}
        q_footfalls = {q: round(base_footfall * adj_mults[q], 1) for q in quarters}

        min_m = min(adj_mults.values())
        max_m = max(adj_mults.values())
        peak_quarter = max(adj_mults, key=adj_mults.get)
        swing_pct = round(((max_m - min_m) / max(0.01, min_m)) * 100.0, 2)
        seasonal_annual_total = round(sum(q_turnovers.values()), 2)

        rows.append({
            "sensor_id": int(row["sensor_id"]),
            "sensor_name": row["sensor_name"],
            "precinct_name": precinct,
            "recommended_tenant": row["recommended_tenant"],
            "exposure_classification": exposure,
            "q1_hourly_footfall": q_footfalls["Q1"],
            "q2_hourly_footfall": q_footfalls["Q2"],
            "q3_hourly_footfall": q_footfalls["Q3"],
            "q4_hourly_footfall": q_footfalls["Q4"],
            "q1_turnover_aud": q_turnovers["Q1"],
            "q2_turnover_aud": q_turnovers["Q2"],
            "q3_turnover_aud": q_turnovers["Q3"],
            "q4_turnover_aud": q_turnovers["Q4"],
            "seasonal_projected_annual_aud": seasonal_annual_total,
            "peak_quarter": peak_quarter,
            "peak_to_trough_swing_pct": swing_pct,
            "seasonal_strategy": classify_seasonal_posture(swing_pct, peak_quarter),
        })

    df_out = pd.DataFrame(rows).sort_values(
        by="seasonal_projected_annual_aud", ascending=False
    )
    df_out.to_csv(OUTPUT_FORECAST_CSV, index=False)
    print(f"[OK] Exported Q1-Q4 seasonal demand forecasts ({len(df_out)} sites) -> {OUTPUT_FORECAST_CSV}")

    precinct_quarterly = (
        df_out.groupby("precinct_name")[
            ["q1_turnover_aud", "q2_turnover_aud", "q3_turnover_aud", "q4_turnover_aud", "seasonal_projected_annual_aud"]
        ]
        .sum()
        .round(2)
        .to_dict(orient="index")
    )

    summary = {
        "module": "seasonal_retail_forecast",
        "author": "Amit Prajapati (Member 3)",
        "total_sites_forecasted": int(len(df_out)),
        "total_seasonal_annual_gmv_aud": round(float(df_out["seasonal_projected_annual_aud"].sum()), 2),
        "quarterly_citywide_gmv_aud": {
            q: round(float(df_out[f"{q.lower()}_turnover_aud"].sum()), 2) for q in quarters
        },
        "mean_seasonal_swing_pct": round(float(df_out["peak_to_trough_swing_pct"].mean()), 2),
        "peak_quarter_distribution": df_out["peak_quarter"].value_counts().to_dict(),
        "precinct_quarterly_totals_aud": precinct_quarterly,
    }

    with open(OUTPUT_SUMMARY_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(f"[OK] Exported seasonal forecast summary -> {OUTPUT_SUMMARY_JSON}")
    print("=" * 70)


if __name__ == "__main__":
    generate_seasonal_forecasts()
