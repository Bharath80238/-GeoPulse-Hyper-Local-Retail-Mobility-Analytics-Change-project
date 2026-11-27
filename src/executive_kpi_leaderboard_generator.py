"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Multi-Pillar Executive KPI Composite Leaderboard
Author: Amit Prajapati (Member 3 - Spatial Mobility & Retail Catchment Analyst)
Role: Member 3 - Infotact Batch 22.1
"""

import pandas as pd
from mobility_report_helpers import (
    classify_tier,
    clamp_score,
    export_report_and_summary,
    load_merged_sensor_frame,
    normalize_min_max,
)

LEADERBOARD_TIERS = [
    (74.0, "Top Decile Executive Flagship Candidate"),
    (56.0, "Core Balanced Growth Precinct"),
    (38.0, "Tactical / Specialty Optimization Site"),
]


def generate_executive_leaderboard():
    """Synthesize SVI, 5-year ROI, ESG readiness, white-space, and crowd safety into 1 unified ranking."""
    df = load_merged_sensor_frame([
        ("store_viability_rankings.csv", [
            "sensor_id", "sensor_name", "precinct_name", "store_viability_index",
        ]),
        ("store_roi_payback_analysis.csv", [
            "sensor_id", "five_year_roi_pct", "payback_period_months",
        ]),
        ("esg_sustainable_location_scores.csv", [
            "sensor_id", "esg_retail_location_score",
        ]),
        ("catchment_saturation_index.csv", [
            "sensor_id", "white_space_opportunity_index",
        ]),
        ("pedestrian_congestion_risk.csv", [
            "sensor_id", "congestion_pressure_score",
        ]),
    ])

    df["roi_norm"] = normalize_min_max(df["five_year_roi_pct"])
    df["safety_headroom"] = 100.0 - df["congestion_pressure_score"]

    rows = []
    for _, r in df.iterrows():
        svi = float(r["store_viability_index"])
        roi_n = float(r["roi_norm"])
        esg = float(r["esg_retail_location_score"])
        ws = float(r["white_space_opportunity_index"])
        safety = float(r["safety_headroom"])

        composite = clamp_score(
            (svi * 0.30) + (roi_n * 0.25) + (esg * 0.20) + (ws * 0.15) + (safety * 0.10)
        )
        rows.append({
            "sensor_id": int(r["sensor_id"]),
            "sensor_name": r["sensor_name"],
            "precinct_name": r["precinct_name"],
            "store_viability_index": round(svi, 2),
            "five_year_roi_pct": round(float(r["five_year_roi_pct"]), 2),
            "esg_retail_location_score": round(esg, 2),
            "white_space_opportunity_index": round(ws, 2),
            "executive_composite_kpi": composite,
            "executive_leaderboard_tier": classify_tier(composite, LEADERBOARD_TIERS, "Monitor / Defer Allocation"),
        })

    out = pd.DataFrame(rows).sort_values("executive_composite_kpi", ascending=False).reset_index(drop=True)
    out.insert(0, "leaderboard_rank", range(1, len(out) + 1))

    summary = {
        "total_sites_ranked": int(len(out)),
        "top_1_location": str(out.iloc[0]["sensor_name"]),
        "top_1_composite_kpi": float(out.iloc[0]["executive_composite_kpi"]),
        "mean_composite_kpi": round(float(out["executive_composite_kpi"].mean()), 2),
        "tier_breakdown": out["executive_leaderboard_tier"].value_counts().to_dict(),
    }
    return export_report_and_summary(
        out,
        "executive_kpi_leaderboard.csv",
        summary,
        "executive_kpi_summary.json",
        "Multi-Pillar Executive KPI Composite Leaderboard",
    )


if __name__ == "__main__":
    generate_executive_leaderboard()
