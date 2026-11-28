"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Retail Category Supply-Gap Detector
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

GAP_TIERS = [
    (68.0, "High Unmet Specialty Retail & Dining Opportunity"),
    (48.0, "Moderate Omnichannel / Convenience Service Gap"),
    (28.0, "Selective Experiential Showroom Niche"),
]


def detect_retail_category_gaps():
    """Identify unmet category demand where leisure/commuter signals exceed saturated baseline stock."""
    df = load_merged_sensor_frame([
        ("store_viability_rankings.csv", [
            "sensor_id", "sensor_name", "precinct_name", "store_viability_index",
        ]),
        ("leisure_gravity_rankings.csv", [
            "sensor_id", "leisure_gravity_index",
        ]),
        ("omnichannel_fulfillment_nodes.csv", [
            "sensor_id", "commute_intensity_ratio", "bopis_suitability_score",
        ]),
        ("catchment_saturation_index.csv", [
            "sensor_id", "white_space_opportunity_index",
        ]),
    ])

    rows = []
    for _, r in df.iterrows():
        svi = float(r["store_viability_index"])
        leisure = float(r["leisure_gravity_index"])
        bopis = float(r["bopis_suitability_score"])
        ws = float(r["white_space_opportunity_index"])
        commute = float(r["commute_intensity_ratio"])

        gap_index = clamp_score((ws * 0.48) + (leisure * 0.25) + (bopis * 0.22) + (svi * 0.12))
        if commute >= 1.50:
            missing_category = "Grab-and-Go Espresso & Click-Collect Hub"
        elif leisure >= 50.0:
            missing_category = "Artisan Hospitality & Evening Concept Store"
        else:
            missing_category = "Wellness, Pharmacy & Neighborhood Essentials"

        rows.append({
            "sensor_id": int(r["sensor_id"]),
            "sensor_name": r["sensor_name"],
            "precinct_name": r["precinct_name"],
            "white_space_opportunity_index": round(ws, 2),
            "leisure_gravity_index": round(leisure, 2),
            "category_gap_opportunity_score": gap_index,
            "priority_unmet_category": missing_category,
            "gap_severity_tier": classify_tier(gap_index, GAP_TIERS, "Saturated Core: Differentiation Required"),
        })

    out = pd.DataFrame(rows).sort_values("category_gap_opportunity_score", ascending=False)
    summary = {
        "nodes_screened": int(len(out)),
        "mean_category_gap_score": round(float(out["category_gap_opportunity_score"].mean()), 2),
        "category_gap_breakdown": out["priority_unmet_category"].value_counts().to_dict(),
        "highest_gap_location": str(out.iloc[0]["sensor_name"]),
    }
    return export_report_and_summary(
        out,
        "retail_category_gaps.csv",
        summary,
        "retail_category_gap_summary.json",
        "Retail Category Supply-Gap Detection",
    )


if __name__ == "__main__":
    detect_retail_category_gaps()
