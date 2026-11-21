"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Crowd Security & Concierge Patrol Burst Scheduler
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

PATROL_TIERS = [
    (72.0, "Continuous Dual-Marshal Peak & Late Patrol"),
    (50.0, "Targeted Surge Concierge (Peak Commute & Night)"),
    (30.0, "Standard Periodic Concierge Walkthrough"),
]


def build_crowd_patrol_roster():
    """Schedule crowd safety concierge staffing tiers from congestion burst risk and late-night share."""
    df = load_merged_sensor_frame([
        ("pedestrian_congestion_risk.csv", [
            "sensor_id", "sensor_name", "precinct_name", "avg_hourly_footfall",
            "peak_burst_ratio", "congestion_pressure_score",
        ]),
        ("day_night_mobility_profiles.csv", [
            "sensor_id", "late_night_share_pct", "recommended_trading_window",
        ]),
    ])

    rows = []
    for _, r in df.iterrows():
        pressure = float(r["congestion_pressure_score"])
        burst = float(r["peak_burst_ratio"])
        late_pct = float(r["late_night_share_pct"])

        patrol_urgency = clamp_score((pressure * 0.62) + min(burst * 4.2, 24.0) + (late_pct * 0.75))
        daily_marshal_hours = max(4.0, round((patrol_urgency / 100.0) * 28.0, 1))
        rows.append({
            "sensor_id": int(r["sensor_id"]),
            "sensor_name": r["sensor_name"],
            "precinct_name": r["precinct_name"],
            "recommended_trading_window": r["recommended_trading_window"],
            "congestion_pressure_score": round(pressure, 2),
            "late_night_share_pct": round(late_pct, 2),
            "patrol_urgency_index": patrol_urgency,
            "recommended_daily_patrol_hours": daily_marshal_hours,
            "patrol_deployment_tier": classify_tier(patrol_urgency, PATROL_TIERS, "Baseline Passive CCTV Coverage"),
        })

    out = pd.DataFrame(rows).sort_values("patrol_urgency_index", ascending=False)
    summary = {
        "corridors_scheduled": int(len(out)),
        "total_daily_patrol_hours": round(float(out["recommended_daily_patrol_hours"].sum()), 1),
        "tier_breakdown": out["patrol_deployment_tier"].value_counts().to_dict(),
        "highest_urgency_corridor": str(out.iloc[0]["sensor_name"]),
    }
    return export_report_and_summary(
        out,
        "crowd_security_patrol_roster.csv",
        summary,
        "crowd_security_summary.json",
        "Crowd Security & Concierge Patrol Roster",
    )


if __name__ == "__main__":
    build_crowd_patrol_roster()
