"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Tourist vs. Local Commuter Cohort Profiler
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

COHORT_TIERS = [
    (68.0, "Destination Tourist & Leisure Hub"),
    (45.0, "Balanced Dual-Cohort Flagship"),
    (25.0, "CBD Commuter-Anchored Precinct"),
]


def build_tourist_local_cohorts():
    """Classify each sensor corridor by visitor composition using weekend leisure vs transit intensity."""
    df = load_merged_sensor_frame([
        ("store_viability_rankings.csv", [
            "sensor_id", "sensor_name", "precinct_name", "store_viability_index", "weekend_surge_ratio",
        ]),
        ("leisure_gravity_rankings.csv", [
            "sensor_id", "leisure_gravity_index", "weekend_elasticity",
        ]),
        ("omnichannel_fulfillment_nodes.csv", [
            "sensor_id", "commute_intensity_ratio", "transit_role",
        ]),
    ])

    rows = []
    for _, r in df.iterrows():
        leisure_idx = float(r["leisure_gravity_index"])
        commute_ratio = float(r["commute_intensity_ratio"])
        weekend_surge = float(r["weekend_surge_ratio"])
        visitor_tilt = clamp_score(
            (leisure_idx * 0.65) + (weekend_surge * 22.0) - (commute_ratio * 18.0)
        )
        commuter_share = clamp_score(100.0 - visitor_tilt, 12.0, 88.0)
        cohort = classify_tier(visitor_tilt, COHORT_TIERS, "Neighborhood Daily-Needs Node")
        rows.append({
            "sensor_id": int(r["sensor_id"]),
            "sensor_name": r["sensor_name"],
            "precinct_name": r["precinct_name"],
            "transit_role": r["transit_role"],
            "store_viability_index": round(float(r["store_viability_index"]), 2),
            "leisure_gravity_index": round(leisure_idx, 2),
            "commute_intensity_ratio": round(commute_ratio, 3),
            "tourist_leisure_index": visitor_tilt,
            "local_commuter_share_pct": commuter_share,
            "cohort_classification": cohort,
        })

    out = pd.DataFrame(rows).sort_values("tourist_leisure_index", ascending=False)
    summary = {
        "sensors_profiled": int(len(out)),
        "mean_tourist_leisure_index": round(float(out["tourist_leisure_index"].mean()), 2),
        "cohort_distribution": out["cohort_classification"].value_counts().to_dict(),
        "top_tourist_precinct": str(out.iloc[0]["sensor_name"]),
    }
    return export_report_and_summary(
        out,
        "tourist_local_cohort_profiles.csv",
        summary,
        "tourist_local_cohort_summary.json",
        "Tourist vs. Local Cohort Profiling",
    )


if __name__ == "__main__":
    build_tourist_local_cohorts()
