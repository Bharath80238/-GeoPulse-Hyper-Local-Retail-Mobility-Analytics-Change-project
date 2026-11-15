"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: EV & Micromobility Hub Siting Engine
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

DOCK_TIERS = [
    (70.0, "Priority Transit-Hub Charging & Dock (16+ Bays)"),
    (50.0, "Secondary Commuter E-Bike Rack (8-12 Bays)"),
    (30.0, "Compact Curbside Drop Zone (4 Bays)"),
]


def score_ev_micromobility_hubs():
    """Identify optimal e-bike and e-scooter dock hubs near high transit feeder corridors."""
    df = load_merged_sensor_frame([
        ("esg_sustainable_location_scores.csv", [
            "sensor_id", "sensor_name", "precinct_name", "transit_role", "public_transit_feeder_pct",
        ]),
        ("rush_hour_arrival_velocity.csv", [
            "sensor_id", "morning_peak_volume", "evening_peak_volume", "rush_surge_multiplier",
        ]),
        ("store_viability_rankings.csv", [
            "sensor_id", "avg_hourly_footfall",
        ]),
    ])

    rows = []
    for _, r in df.iterrows():
        feeder = float(r["public_transit_feeder_pct"])
        rush_mult = float(r["rush_surge_multiplier"])
        avg_flow = float(r["avg_hourly_footfall"])
        peak_sum = float(r["morning_peak_volume"]) + float(r["evening_peak_volume"])

        hub_score = clamp_score((feeder * 0.52) + min(rush_mult * 14.0, 28.0) + min(avg_flow / 45.0, 25.0))
        recommended_bays = max(4, min(20, int(round(hub_score / 5.0))))
        rows.append({
            "sensor_id": int(r["sensor_id"]),
            "sensor_name": r["sensor_name"],
            "precinct_name": r["precinct_name"],
            "transit_role": r["transit_role"],
            "public_transit_feeder_pct": round(feeder, 2),
            "combined_peak_flow": round(peak_sum, 2),
            "ev_micromobility_hub_score": hub_score,
            "recommended_dock_bays": recommended_bays,
            "hub_siting_tier": classify_tier(hub_score, DOCK_TIERS, "Minimal Demand Zone"),
        })

    out = pd.DataFrame(rows).sort_values("ev_micromobility_hub_score", ascending=False)
    summary = {
        "nodes_evaluated": int(len(out)),
        "total_recommended_dock_bays": int(out["recommended_dock_bays"].sum()),
        "mean_hub_score": round(float(out["ev_micromobility_hub_score"].mean()), 2),
        "top_micromobility_node": str(out.iloc[0]["sensor_name"]),
    }
    return export_report_and_summary(
        out,
        "ev_micromobility_hub_scores.csv",
        summary,
        "ev_micromobility_summary.json",
        "EV & Micromobility Hub Siting",
    )


if __name__ == "__main__":
    score_ev_micromobility_hubs()
