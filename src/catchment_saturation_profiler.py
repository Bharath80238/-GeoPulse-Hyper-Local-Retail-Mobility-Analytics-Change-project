"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Spatial Catchment Saturation & White-Space Opportunity Profiler
Author: Amit Prajapati (Member 3 - Spatial Mobility & Retail Catchment Analyst)
Role: Member 3 - Infotact Batch 22.1
"""

import os
import json
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
CATCHMENT_CSV = os.path.join(REPORTS_DIR, "pedestrian_catchment_radii.csv")
CANNIBALIZATION_CSV = os.path.join(REPORTS_DIR, "store_cannibalization_risk.csv")
LISA_CSV = os.path.join(REPORTS_DIR, "spatial_autocorrelation_lisa.csv")
OUTPUT_SATURATION_CSV = os.path.join(REPORTS_DIR, "catchment_saturation_index.csv")
OUTPUT_WHITESPACE_JSON = os.path.join(REPORTS_DIR, "white_space_opportunity_summary.json")


def min_max_normalize(series):
    """Safely min-max normalize a pandas Series to [0.0, 1.0]."""
    min_val = float(series.min())
    max_val = float(series.max())
    if max_val <= min_val:
        return pd.Series(0.5, index=series.index)
    return (series - min_val) / (max_val - min_val)


def classify_saturation_tier(proximate_competitors, max_cri, white_space_score):
    """Classify spatial catchment competitive density and white-space headroom."""
    if max_cri >= 65.0 or proximate_competitors >= 8:
        return "Hyper-Saturated Cluster"
    if max_cri >= 40.0 or proximate_competitors >= 5:
        return "High-Density Contested Core"
    if white_space_score >= 62.0:
        return "Underserved White-Space Opportunity"
    return "Balanced Growth Pocket"


def build_overlap_lookup(df_cannibal):
    """Aggregate symmetric pairwise cannibalization exposure per sensor ID."""
    exposure = {}
    for _, row in df_cannibal.iterrows():
        cri = float(row["cannibalization_risk_index"])
        for sid in (int(row["sensor_a_id"]), int(row["sensor_b_id"])):
            exposure.setdefault(sid, []).append(cri)

    stats = {}
    for sid, cris in exposure.items():
        stats[sid] = {
            "proximate_competitors_350m": len(cris),
            "mean_overlap_cri": round(float(np.mean(cris)), 2),
            "max_overlap_cri": round(float(np.max(cris)), 2),
        }
    return stats


def generate_catchment_saturation_profile():
    print("=" * 70)
    print("GeoPulse: Profiling Spatial Catchment Saturation & White-Space Headroom")
    print("=" * 70)

    for path in (CATCHMENT_CSV, CANNIBALIZATION_CSV, LISA_CSV):
        if not os.path.exists(path):
            raise FileNotFoundError(f"Missing prerequisite report: {path}")

    df_catch = pd.read_csv(CATCHMENT_CSV)
    df_cannibal = pd.read_csv(CANNIBALIZATION_CSV)
    df_lisa = pd.read_csv(LISA_CSV)[["sensor_id", "local_morans_i", "lisa_cluster"]]

    df = df_catch.merge(df_lisa, on="sensor_id", how="inner")
    overlap_stats = build_overlap_lookup(df_cannibal)

    df["proximate_competitors_350m"] = df["sensor_id"].map(
        lambda sid: overlap_stats.get(int(sid), {}).get("proximate_competitors_350m", 0)
    )
    df["mean_overlap_cri"] = df["sensor_id"].map(
        lambda sid: overlap_stats.get(int(sid), {}).get("mean_overlap_cri", 0.0)
    )
    df["max_overlap_cri"] = df["sensor_id"].map(
        lambda sid: overlap_stats.get(int(sid), {}).get("max_overlap_cri", 0.0)
    )

    df["footfall_per_catchment_node"] = (
        df["primary_footfall_pool"] / df["primary_catchment_sensor_count"].clip(lower=1)
    ).round(2)

    norm_capture = min_max_normalize(df["effective_capture_potential"])
    norm_headroom = min_max_normalize(df["footfall_per_catchment_node"])
    overlap_freedom = (1.0 - (df["max_overlap_cri"] / 100.0)).clip(lower=0.0, upper=1.0)
    norm_svi = (df["store_viability_index"] / 100.0).clip(lower=0.0, upper=1.0)

    df["white_space_opportunity_index"] = (
        100.0 * (
            0.35 * norm_capture
            + 0.30 * overlap_freedom
            + 0.20 * norm_svi
            + 0.15 * norm_headroom
        )
    ).round(2)

    df["market_saturation_tier"] = [
        classify_saturation_tier(comp, mcri, wsoi)
        for comp, mcri, wsoi in zip(
            df["proximate_competitors_350m"],
            df["max_overlap_cri"],
            df["white_space_opportunity_index"],
        )
    ]

    output_cols = [
        "sensor_id", "sensor_name", "precinct_name", "lisa_cluster",
        "store_viability_index", "effective_capture_potential",
        "primary_catchment_sensor_count", "footfall_per_catchment_node",
        "proximate_competitors_350m", "mean_overlap_cri", "max_overlap_cri",
        "white_space_opportunity_index", "market_saturation_tier",
    ]
    df_out = df[output_cols].sort_values(
        by=["white_space_opportunity_index", "effective_capture_potential"], ascending=[False, False]
    )
    df_out.to_csv(OUTPUT_SATURATION_CSV, index=False)
    print(f"[OK] Exported catchment saturation profile ({len(df_out)} nodes) -> {OUTPUT_SATURATION_CSV}")

    precinct_sat = (
        df_out.groupby("precinct_name")
        .agg(
            node_count=("sensor_id", "count"),
            avg_proximate_competitors=("proximate_competitors_350m", "mean"),
            avg_max_overlap_cri=("max_overlap_cri", "mean"),
            avg_white_space_index=("white_space_opportunity_index", "mean"),
        )
        .round(2)
        .to_dict(orient="index")
    )

    df_uncontested = df_out[
        df_out["market_saturation_tier"].isin([
            "Underserved White-Space Opportunity",
            "Balanced Growth Pocket",
        ])
    ]

    summary = {
        "module": "catchment_saturation_profiler",
        "author": "Amit Prajapati (Member 3)",
        "total_catchments_profiled": int(len(df_out)),
        "mean_white_space_opportunity_index": round(float(df_out["white_space_opportunity_index"].mean()), 2),
        "mean_proximate_competitors_350m": round(float(df_out["proximate_competitors_350m"].mean()), 2),
        "saturation_tier_breakdown": df_out["market_saturation_tier"].value_counts().to_dict(),
        "top_white_space_opportunities": df_uncontested.head(5)[[
            "sensor_name", "precinct_name", "white_space_opportunity_index",
            "proximate_competitors_350m", "max_overlap_cri", "market_saturation_tier"
        ]].to_dict(orient="records"),
        "most_saturated_nodes": df_out.sort_values(
            by=["max_overlap_cri", "proximate_competitors_350m"], ascending=[False, False]
        ).head(5)[[
            "sensor_name", "precinct_name", "proximate_competitors_350m",
            "max_overlap_cri", "market_saturation_tier"
        ]].to_dict(orient="records"),
        "precinct_saturation_benchmarks": precinct_sat,
    }

    with open(OUTPUT_WHITESPACE_JSON, "w") as f:
        json.dump(summary, f, indent=2)
    print(f"[OK] Exported white-space opportunity summary -> {OUTPUT_WHITESPACE_JSON}")
    print("=" * 70)


if __name__ == "__main__":
    generate_catchment_saturation_profile()
