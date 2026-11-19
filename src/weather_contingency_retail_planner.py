"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Weather Contingency & Wet-Day Retail Protection Planner
Author: Amit Prajapati (Member 3 - Spatial Mobility & Retail Catchment Analyst)
Role: Member 3 - Infotact Batch 22.1
"""

import pandas as pd
from mobility_report_helpers import (
    classify_tier,
    clamp_score,
    export_report_and_summary,
    load_merged_sensor_frame,
    safe_ratio,
)

CONTINGENCY_TIERS = [
    (68.0, "High Resilience: Weatherproof Canopy / Underground Link"),
    (46.0, "Moderate Buffer: Deploy Rainy-Day Click-Collect Incentives"),
    (25.0, "Exposed Streetscape: Trigger Delivery & Umbrella Flash Promos"),
]


def build_weather_contingency_plan():
    """Plan wet-weather demand defense triggers from rain attenuation and seasonal swings."""
    df = load_merged_sensor_frame([
        ("weather_precipitation_elasticity.csv", [
            "sensor_id", "sensor_name", "exposure_classification",
            "dry_weather_avg_footfall", "rainy_day_projected_footfall", "weather_protection_index",
        ]),
        ("seasonal_demand_forecasts.csv", [
            "sensor_id", "precinct_name", "seasonal_projected_annual_aud", "peak_to_trough_swing_pct",
        ]),
    ])

    rows = []
    for _, r in df.iterrows():
        dry_flow = float(r["dry_weather_avg_footfall"])
        wet_flow = float(r["rainy_day_projected_footfall"])
        prot_idx = float(r["weather_protection_index"])
        swing = float(r["peak_to_trough_swing_pct"])

        retention_pct = round(safe_ratio(wet_flow, dry_flow, 1.0) * 100.0, 2)
        resilience_score = clamp_score((prot_idx * 0.65) + (retention_pct * 0.35) - (swing * 0.15))
        rows.append({
            "sensor_id": int(r["sensor_id"]),
            "sensor_name": r["sensor_name"],
            "precinct_name": r["precinct_name"],
            "exposure_classification": r["exposure_classification"],
            "wet_day_footfall_retention_pct": retention_pct,
            "weather_protection_index": round(prot_idx, 2),
            "weather_contingency_resilience_score": resilience_score,
            "contingency_playbook": classify_tier(resilience_score, CONTINGENCY_TIERS, "Critical Rain Risk: Pivot to Delivery"),
        })

    out = pd.DataFrame(rows).sort_values("weather_contingency_resilience_score", ascending=False)
    summary = {
        "sites_planned": int(len(out)),
        "mean_wet_day_retention_pct": round(float(out["wet_day_footfall_retention_pct"].mean()), 2),
        "playbook_counts": out["contingency_playbook"].value_counts().to_dict(),
        "most_weather_resilient_site": str(out.iloc[0]["sensor_name"]),
    }
    return export_report_and_summary(
        out,
        "weather_contingency_retail_plan.csv",
        summary,
        "weather_contingency_summary.json",
        "Weather Contingency & Wet-Day Retail Planner",
    )


if __name__ == "__main__":
    build_weather_contingency_plan()
