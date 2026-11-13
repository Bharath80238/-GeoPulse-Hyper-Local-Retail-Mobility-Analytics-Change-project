"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Pop-Up Kiosk & Specialty Cart Placement Scorer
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

KIOSK_TIERS = [
    (72.0, "Tier A: High-Yield Experiential Pop-Up"),
    (52.0, "Tier B: Weekday Impulse Beverage/Coffee Cart"),
    (34.0, "Tier C: Seasonal Weekend Market Stall"),
]


def score_popup_kiosks():
    """Evaluate short-term pop-up kiosk viability from dwell potential, white space, and burst peaks."""
    df = load_merged_sensor_frame([
        ("corridor_pedestrian_velocity.csv", [
            "sensor_id", "sensor_name", "primary_corridor", "dwell_potential_index", "avg_hourly_footfall",
        ]),
        ("catchment_saturation_index.csv", [
            "sensor_id", "precinct_name", "white_space_opportunity_index",
        ]),
        ("pedestrian_congestion_risk.csv", [
            "sensor_id", "peak_burst_ratio", "congestion_pressure_score",
        ]),
    ])

    rows = []
    for _, r in df.iterrows():
        dwell = float(r["dwell_potential_index"])
        white_space = float(r["white_space_opportunity_index"])
        burst = float(r["peak_burst_ratio"])
        congestion_penalty = float(r["congestion_pressure_score"]) * 0.18
        kiosk_score = clamp_score(
            (dwell * 0.48) + (white_space * 0.42) + min(burst * 4.5, 22.0) - congestion_penalty
        )
        rows.append({
            "sensor_id": int(r["sensor_id"]),
            "sensor_name": r["sensor_name"],
            "precinct_name": r["precinct_name"],
            "primary_corridor": r["primary_corridor"],
            "avg_hourly_footfall": round(float(r["avg_hourly_footfall"]), 2),
            "dwell_potential_index": round(dwell, 2),
            "white_space_opportunity_index": round(white_space, 2),
            "peak_burst_ratio": round(burst, 2),
            "popup_kiosk_suitability_score": kiosk_score,
            "recommended_popup_tier": classify_tier(kiosk_score, KIOSK_TIERS, "Defer: Insufficient Dwell Margin"),
        })

    out = pd.DataFrame(rows).sort_values("popup_kiosk_suitability_score", ascending=False)
    summary = {
        "sensors_evaluated": int(len(out)),
        "mean_kiosk_score": round(float(out["popup_kiosk_suitability_score"].mean()), 2),
        "tier_counts": out["recommended_popup_tier"].value_counts().to_dict(),
        "top_kiosk_site": str(out.iloc[0]["sensor_name"]),
    }
    return export_report_and_summary(
        out,
        "popup_kiosk_suitability.csv",
        summary,
        "popup_kiosk_summary.json",
        "Pop-Up Kiosk & Specialty Cart Placement Scoring",
    )


if __name__ == "__main__":
    score_popup_kiosks()
