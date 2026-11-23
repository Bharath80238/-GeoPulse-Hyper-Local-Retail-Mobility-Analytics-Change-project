"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Multi-Site Franchise Territory Bundling Engine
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

BUNDLE_TIERS = [
    (72.0, "Package A: Flagship + Transit Feeder Hub Bundle"),
    (52.0, "Package B: High-Growth Precinct Cluster Bundle"),
    (34.0, "Package C: Boutique Neighborhood Network Bundle"),
]


def generate_franchise_bundles():
    """Score locations for multi-unit franchise clustering using SVI, white-space margin, and turnover."""
    df = load_merged_sensor_frame([
        ("store_viability_rankings.csv", [
            "sensor_id", "sensor_name", "precinct_name", "store_viability_index", "viability_tier",
        ]),
        ("catchment_monetization_estimates.csv", [
            "sensor_id", "recommended_tenant", "estimated_annual_turnover_aud",
        ]),
        ("catchment_saturation_index.csv", [
            "sensor_id", "white_space_opportunity_index", "proximate_competitors_350m",
        ]),
    ])

    rows = []
    for _, r in df.iterrows():
        svi = float(r["store_viability_index"])
        ws = float(r["white_space_opportunity_index"])
        comp = int(r["proximate_competitors_350m"])
        gmv_m = float(r["estimated_annual_turnover_aud"]) / 1_000_000.0

        bundle_fit = clamp_score((svi * 0.48) + (ws * 0.34) + min(gmv_m * 6.5, 22.0) - min(comp * 0.8, 12.0))
        rows.append({
            "sensor_id": int(r["sensor_id"]),
            "sensor_name": r["sensor_name"],
            "precinct_name": r["precinct_name"],
            "recommended_tenant": r["recommended_tenant"],
            "store_viability_index": round(svi, 2),
            "white_space_opportunity_index": round(ws, 2),
            "estimated_annual_turnover_aud": round(float(r["estimated_annual_turnover_aud"]), 2),
            "franchise_bundle_fit_score": bundle_fit,
            "franchise_bundle_tier": classify_tier(bundle_fit, BUNDLE_TIERS, "Single-Unit Micro-Lease Only"),
        })

    out = pd.DataFrame(rows).sort_values("franchise_bundle_fit_score", ascending=False)
    summary = {
        "territories_ranked": int(len(out)),
        "mean_bundle_fit_score": round(float(out["franchise_bundle_fit_score"].mean()), 2),
        "bundle_counts": out["franchise_bundle_tier"].value_counts().to_dict(),
        "top_franchise_anchor": str(out.iloc[0]["sensor_name"]),
    }
    return export_report_and_summary(
        out,
        "franchise_territory_bundles.csv",
        summary,
        "franchise_territory_summary.json",
        "Multi-Site Franchise Territory Bundling",
    )


if __name__ == "__main__":
    generate_franchise_bundles()
