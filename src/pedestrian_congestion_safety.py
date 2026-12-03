"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Pedestrian Congestion Pressure, Bottleneck Watch & Queue Spillover Profiler
Author: Amit Prajapati (Member 3 - Spatial Mobility & Retail Catchment Analyst)
Role: Member 3 - Infotact Batch 22.1
"""

import os
import json
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
SVI_CSV = os.path.join(REPORTS_DIR, "store_viability_rankings.csv")
RUSH_CSV = os.path.join(REPORTS_DIR, "rush_hour_arrival_velocity.csv")
LANEWAY_CSV = os.path.join(REPORTS_DIR, "laneway_permeability_metrics.csv")
OUTPUT_CONGESTION_CSV = os.path.join(REPORTS_DIR, "pedestrian_congestion_risk.csv")
OUTPUT_SAFETY_JSON = os.path.join(REPORTS_DIR, "crowd_safety_summary.json")


def normalize_bounds(series):
    """Min-max scale a pandas Series to [0.0, 1.0]."""
    lo, hi = float(series.min()), float(series.max())
    if hi <= lo:
        return pd.Series(0.5, index=series.index)
    return (series - lo) / (hi - lo)


def classify_crowd_tier(pressure_score):
    """Assign crowd flow management classification based on congestion pressure score."""
    if pressure_score >= 70.0:
        return "Critical Bottleneck Watch (Staged Entry & Queue Barrier)"
    if pressure_score >= 50.0:
        return "High-Flow Queue Managed (Pre-Order Lane Advised)"
    if pressure_score >= 30.0:
        return "Steady Fluid Spine (Natural Pedestrian Dispersion)"
    return "Uncongested Walkway (Ample Sidewalk Capacity)"


def generate_congestion_safety_profile():
    print("=" * 70)
    print("GeoPulse: Profiling Pedestrian Bottlenecks & Queue Spillover Risk")
    print("=" * 70)

    for path in (SVI_CSV, RUSH_CSV, LANEWAY_CSV):
        if not os.path.exists(path):
            raise FileNotFoundError(f"Missing prerequisite report: {path}")

    df_svi = pd.read_csv(SVI_CSV)[[
        "sensor_id", "sensor_name", "precinct_name", "avg_hourly_footfall", "peak_single_hour"
    ]]
    df_rush = pd.read_csv(RUSH_CSV)[["sensor_id", "rush_surge_multiplier"]]
    df_lane = pd.read_csv(LANEWAY_CSV)[[
        "sensor_id", "street_typology", "spillover_capture_ratio", "laneway_permeability_index"
    ]]

    df = df_svi.merge(df_rush, on="sensor_id", how="inner").merge(df_lane, on="sensor_id", how="inner")

    df["peak_burst_ratio"] = (df["peak_single_hour"] / df["avg_hourly_footfall"].clip(lower=1.0)).round(2)

    norm_peak = normalize_bounds(df["peak_single_hour"])
    norm_surge = normalize_bounds(df["rush_surge_multiplier"])
    norm_perm = normalize_bounds(df["laneway_permeability_index"])

    # Congestion pressure balances extreme peak load (50%), sharp arrival burst (30%), and spillover tension (20%)
    df["congestion_pressure_score"] = (
        100.0 * (0.50 * norm_peak + 0.30 * norm_surge + 0.20 * (1.0 - norm_perm * 0.4))
    ).round(2)
    df["crowd_management_tier"] = df["congestion_pressure_score"].map(classify_crowd_tier)

    output_cols = [
        "sensor_id", "sensor_name", "precinct_name", "street_typology",
        "avg_hourly_footfall", "peak_single_hour", "peak_burst_ratio",
        "rush_surge_multiplier", "congestion_pressure_score", "crowd_management_tier",
    ]
    df_out = df[output_cols].sort_values(
        by="congestion_pressure_score", ascending=False
    )
    df_out.to_csv(OUTPUT_CONGESTION_CSV, index=False)
    print(f"[OK] Exported pedestrian congestion profile ({len(df_out)} sites) -> {OUTPUT_CONGESTION_CSV}")

    summary = {
        "module": "pedestrian_congestion_safety",
        "author": "Amit Prajapati (Member 3)",
        "total_corridors_audited": int(len(df_out)),
        "mean_congestion_pressure_score": round(float(df_out["congestion_pressure_score"].mean()), 2),
        "max_single_hour_spike_recorded": int(df_out["peak_single_hour"].max()),
        "crowd_tier_distribution": df_out["crowd_management_tier"].value_counts().to_dict(),
        "top_5_bottleneck_corridors": df_out.head(5)[[
            "sensor_name", "precinct_name", "peak_single_hour",
            "rush_surge_multiplier", "congestion_pressure_score", "crowd_management_tier"
        ]].to_dict(orient="records"),
    }

    with open(OUTPUT_SAFETY_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(f"[OK] Exported crowd safety summary -> {OUTPUT_SAFETY_JSON}")
    print("=" * 70)


if __name__ == "__main__":
    generate_congestion_safety_profile()
