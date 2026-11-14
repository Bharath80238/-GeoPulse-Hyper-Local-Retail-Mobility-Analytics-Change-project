"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Night Economy & Hospitality Activation Index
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

NIGHT_TIERS = [
    (70.0, "24/7 Flagship Dining & Late-Night Strip"),
    (48.0, "Active Evening Hospitality Corridor"),
    (28.0, "Early-Evening After-Work Trade"),
]


def evaluate_night_economy():
    """Score post-18:00 hospitality yield using night mobility share, late vitality, and monetization."""
    df = load_merged_sensor_frame([
        ("day_night_mobility_profiles.csv", [
            "sensor_id", "sensor_name", "precinct_name", "night_volume_share_pct",
            "late_night_share_pct", "late_night_vitality_index", "total_24h_daily_equivalent",
        ]),
        ("catchment_monetization_estimates.csv", [
            "sensor_id", "estimated_annual_turnover_aud",
        ]),
        ("esg_sustainable_location_scores.csv", [
            "sensor_id", "walkable_evening_vitality_score",
        ]),
    ])

    rows = []
    for _, r in df.iterrows():
        night_pct = float(r["night_volume_share_pct"])
        late_vit = float(r["late_night_vitality_index"])
        walk_eve = float(r["walkable_evening_vitality_score"])
        annual_aud = float(r["estimated_annual_turnover_aud"])

        hospitality_idx = clamp_score((night_pct * 0.95) + (late_vit * 0.35) + (walk_eve * 0.25))
        evening_yield_aud = round(annual_aud * (night_pct / 100.0) * 1.12, 2)
        rows.append({
            "sensor_id": int(r["sensor_id"]),
            "sensor_name": r["sensor_name"],
            "precinct_name": r["precinct_name"],
            "night_volume_share_pct": round(night_pct, 2),
            "late_night_share_pct": round(float(r["late_night_share_pct"]), 2),
            "walkable_evening_vitality_score": round(walk_eve, 2),
            "night_economy_hospitality_index": hospitality_idx,
            "projected_evening_revenue_aud": evening_yield_aud,
            "hospitality_tier": classify_tier(hospitality_idx, NIGHT_TIERS, "Daytime-Only Precinct"),
        })

    out = pd.DataFrame(rows).sort_values("night_economy_hospitality_index", ascending=False)
    summary = {
        "sensors_analyzed": int(len(out)),
        "total_projected_evening_revenue_aud": round(float(out["projected_evening_revenue_aud"].sum()), 2),
        "tier_breakdown": out["hospitality_tier"].value_counts().to_dict(),
        "top_night_precinct": str(out.iloc[0]["sensor_name"]),
    }
    return export_report_and_summary(
        out,
        "night_economy_hospitality_scores.csv",
        summary,
        "night_economy_summary.json",
        "Night Economy & Hospitality Activation Analysis",
    )


if __name__ == "__main__":
    evaluate_night_economy()
