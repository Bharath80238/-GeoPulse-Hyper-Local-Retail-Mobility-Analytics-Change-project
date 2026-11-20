"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Anchor Tenant Spatial Spillover & Halo Demand Estimator
Author: Amit Prajapati (Member 3 - Spatial Mobility & Retail Catchment Analyst)
Role: Member 3 - Infotact Batch 22.1
"""

import pandas as pd
from mobility_report_helpers import (
    classify_tier,
    clamp_score,
    export_report_and_summary,
    load_merged_sensor_frame,
)

HALO_TIERS = [
    (70.0, "High-Halo Primary Anchor Node"),
    (48.0, "Positive Adjacent Corridor Spillover"),
    (28.0, "Localized Walk-In Capture Only"),
]


def estimate_anchor_spillover():
    """Quantify spatial demand propagation around anchor retail corridors via LISA and gravity access."""
    df = load_merged_sensor_frame([
        ("spatial_autocorrelation_lisa.csv", [
            "sensor_id", "sensor_name", "precinct_name", "store_viability_index", "local_morans_i", "lisa_cluster",
        ]),
        ("pedestrian_catchment_radii.csv", [
            "sensor_id", "spatial_gravity_accessibility", "primary_footfall_pool",
        ]),
        ("laneway_permeability_metrics.csv", [
            "sensor_id", "spillover_capture_ratio",
        ]),
    ])

    rows = []
    for _, r in df.iterrows():
        svi = float(r["store_viability_index"])
        moran = float(r["local_morans_i"])
        gravity = float(r["spatial_gravity_accessibility"])
        capture_ratio = float(r["spillover_capture_ratio"])
        cluster_bonus = 14.0 if "High-High" in str(r["lisa_cluster"]) else 4.0

        halo_index = clamp_score((svi * 0.40) + (gravity * 0.35) + (capture_ratio * 22.0) + (moran * 6.0) + cluster_bonus)
        spillover_pool = int(round(float(r["primary_footfall_pool"]) * (halo_index / 100.0) * 0.18))
        rows.append({
            "sensor_id": int(r["sensor_id"]),
            "sensor_name": r["sensor_name"],
            "precinct_name": r["precinct_name"],
            "lisa_cluster": r["lisa_cluster"],
            "local_morans_i": round(moran, 3),
            "spillover_capture_ratio": round(capture_ratio, 3),
            "anchor_halo_spillover_index": halo_index,
            "projected_daily_halo_pedestrians": spillover_pool,
            "spillover_classification": classify_tier(halo_index, HALO_TIERS, "Isolated / Edge Catchment"),
        })

    out = pd.DataFrame(rows).sort_values("anchor_halo_spillover_index", ascending=False)
    summary = {
        "nodes_modeled": int(len(out)),
        "mean_halo_index": round(float(out["anchor_halo_spillover_index"].mean()), 2),
        "total_projected_daily_halo_pedestrians": int(out["projected_daily_halo_pedestrians"].sum()),
        "top_anchor_halo_site": str(out.iloc[0]["sensor_name"]),
    }
    return export_report_and_summary(
        out,
        "anchor_spillover_estimates.csv",
        summary,
        "anchor_spillover_summary.json",
        "Anchor Tenant Spatial Spillover Estimation",
    )


if __name__ == "__main__":
    estimate_anchor_spillover()
