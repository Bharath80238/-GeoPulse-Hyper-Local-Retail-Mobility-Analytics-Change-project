"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Smart Signage & Storefront Lighting Energy Optimizer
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

DIMMING_PROFILES = [
    (68.0, "High Late-Night Yield: Keep Full Brightness to 01:00"),
    (45.0, "Evening Taper: Full Power 17:00-22:00, 45% Dim Post-22:00"),
    (25.0, "Daylight Commuter: Auto-Dim 65% Post-20:00"),
]


def optimize_smart_lighting_energy():
    """Match storefront and DOOH lighting schedules to evening pedestrian share to trim energy waste."""
    df = load_merged_sensor_frame([
        ("day_night_mobility_profiles.csv", [
            "sensor_id", "sensor_name", "precinct_name",
            "day_volume_share_pct", "night_volume_share_pct", "late_night_share_pct",
        ]),
        ("dooh_signage_valuation.csv", [
            "sensor_id", "daily_viewable_impressions", "estimated_annual_media_value_aud",
        ]),
    ])

    rows = []
    for _, r in df.iterrows():
        night_pct = float(r["night_volume_share_pct"])
        late_pct = float(r["late_night_share_pct"])
        impressions = float(r["daily_viewable_impressions"])

        illumination_roi = clamp_score((night_pct * 1.15) + (late_pct * 0.9) + min(impressions / 1200.0, 22.0))
        estimated_kwh_saving_pct = round(max(8.0, min(48.0, 52.0 - (night_pct * 0.85))), 2)
        rows.append({
            "sensor_id": int(r["sensor_id"]),
            "sensor_name": r["sensor_name"],
            "precinct_name": r["precinct_name"],
            "night_volume_share_pct": round(night_pct, 2),
            "late_night_share_pct": round(late_pct, 2),
            "illumination_roi_score": illumination_roi,
            "projected_energy_reduction_pct": estimated_kwh_saving_pct,
            "lighting_schedule_profile": classify_tier(illumination_roi, DIMMING_PROFILES, "Aggressive Off-Peak Eco-Shutdown"),
        })

    out = pd.DataFrame(rows).sort_values("projected_energy_reduction_pct", ascending=False)
    summary = {
        "corridors_optimized": int(len(out)),
        "mean_energy_reduction_pct": round(float(out["projected_energy_reduction_pct"].mean()), 2),
        "schedule_distribution": out["lighting_schedule_profile"].value_counts().to_dict(),
        "top_energy_saving_site": str(out.iloc[0]["sensor_name"]),
    }
    return export_report_and_summary(
        out,
        "smart_lighting_energy_schedule.csv",
        summary,
        "smart_lighting_summary.json",
        "Smart Signage Lighting & Energy Optimizer",
    )


if __name__ == "__main__":
    optimize_smart_lighting_energy()
