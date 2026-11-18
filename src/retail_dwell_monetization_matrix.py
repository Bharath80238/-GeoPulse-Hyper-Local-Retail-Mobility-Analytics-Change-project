"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Retail Dwell Monetization & Capture Yield Matrix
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

DWELL_YIELD_TIERS = [
    (70.0, "High-Conversion Browse & Anchor Zone"),
    (48.0, "Moderate Window-Shopping & Cafe Capture"),
    (28.0, "Quick-Serve Impulse & Convenience Strip"),
]


def build_dwell_monetization_matrix():
    """Link corridor dwell potential and storefront visibility directly to monthly customer capture."""
    df = load_merged_sensor_frame([
        ("corridor_pedestrian_velocity.csv", [
            "sensor_id", "sensor_name", "dwell_potential_index", "corridor_velocity_classification",
        ]),
        ("storefront_visibility_ratings.csv", [
            "sensor_id", "storefront_visibility_index",
        ]),
        ("catchment_monetization_estimates.csv", [
            "sensor_id", "precinct_name", "monthly_pedestrian_traffic",
            "monthly_paying_customers", "estimated_monthly_turnover_aud",
        ]),
    ])

    rows = []
    for _, r in df.iterrows():
        dwell = float(r["dwell_potential_index"])
        vis = float(r["storefront_visibility_index"])
        monthly_gmv = float(r["estimated_monthly_turnover_aud"])
        paying = float(r["monthly_paying_customers"])
        capture_efficiency = clamp_score((dwell * 0.55) + (vis * 0.45))
        yield_per_1k_passers = round(
            safe_ratio(monthly_gmv, r["monthly_pedestrian_traffic"], 0.0) * 1000.0, 2
        )
        rows.append({
            "sensor_id": int(r["sensor_id"]),
            "sensor_name": r["sensor_name"],
            "precinct_name": r["precinct_name"],
            "corridor_velocity_classification": r["corridor_velocity_classification"],
            "dwell_potential_index": round(dwell, 2),
            "storefront_visibility_index": round(vis, 2),
            "dwell_capture_efficiency_score": capture_efficiency,
            "monthly_paying_customers": int(paying),
            "revenue_per_1k_pedestrians_aud": yield_per_1k_passers,
            "dwell_monetization_tier": classify_tier(capture_efficiency, DWELL_YIELD_TIERS, "High-Velocity Pass-Through"),
        })

    out = pd.DataFrame(rows).sort_values("dwell_capture_efficiency_score", ascending=False)
    summary = {
        "corridors_analyzed": int(len(out)),
        "mean_revenue_per_1k_pedestrians_aud": round(float(out["revenue_per_1k_pedestrians_aud"].mean()), 2),
        "tier_breakdown": out["dwell_monetization_tier"].value_counts().to_dict(),
        "top_dwell_yield_site": str(out.iloc[0]["sensor_name"]),
    }
    return export_report_and_summary(
        out,
        "dwell_monetization_matrix.csv",
        summary,
        "dwell_monetization_summary.json",
        "Retail Dwell Monetization & Capture Yield Matrix",
    )


if __name__ == "__main__":
    build_dwell_monetization_matrix()
