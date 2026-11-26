"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Universal Pedestrian Accessibility & Inclusion Corridor Audit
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

ACCESS_GRADES = [
    (70.0, "Grade A: Step-Free Wide Transit & Plaza Corridor"),
    (50.0, "Grade B: Accessible Promenade with Peak Pinches"),
    (32.0, "Grade C: Narrow Heritage Laneway Intervention Needed"),
]


def audit_store_accessibility():
    """Evaluate step-free pedestrian comfort from weather cover, congestion pressure, and permeability."""
    df = load_merged_sensor_frame([
        ("esg_sustainable_location_scores.csv", [
            "sensor_id", "sensor_name", "precinct_name",
            "public_transit_feeder_pct", "pure_pedestrian_pct", "weather_protection_score",
        ]),
        ("pedestrian_congestion_risk.csv", [
            "sensor_id", "congestion_pressure_score",
        ]),
        ("laneway_permeability_metrics.csv", [
            "sensor_id", "laneway_permeability_index",
        ]),
    ])

    rows = []
    for _, r in df.iterrows():
        feeder = float(r["public_transit_feeder_pct"])
        ped_pct = float(r["pure_pedestrian_pct"])
        canopy = float(r["weather_protection_score"])
        pressure = float(r["congestion_pressure_score"])
        permeability = float(r["laneway_permeability_index"])

        inclusion_score = clamp_score(
            (feeder * 0.28) + (canopy * 0.28) + (ped_pct * 0.20) + (permeability * 0.24) - (pressure * 0.22)
        )
        rows.append({
            "sensor_id": int(r["sensor_id"]),
            "sensor_name": r["sensor_name"],
            "precinct_name": r["precinct_name"],
            "weather_protection_score": round(canopy, 2),
            "laneway_permeability_index": round(permeability, 2),
            "congestion_pressure_score": round(pressure, 2),
            "accessibility_inclusion_score": inclusion_score,
            "accessibility_grade": classify_tier(inclusion_score, ACCESS_GRADES, "Priority Streetscape Upgrade Zone"),
        })

    out = pd.DataFrame(rows).sort_values("accessibility_inclusion_score", ascending=False)
    summary = {
        "corridors_audited": int(len(out)),
        "mean_accessibility_score": round(float(out["accessibility_inclusion_score"].mean()), 2),
        "grade_distribution": out["accessibility_grade"].value_counts().to_dict(),
        "most_accessible_corridor": str(out.iloc[0]["sensor_name"]),
    }
    return export_report_and_summary(
        out,
        "accessibility_inclusion_audit.csv",
        summary,
        "accessibility_inclusion_summary.json",
        "Pedestrian Accessibility & Inclusion Audit",
    )


if __name__ == "__main__":
    audit_store_accessibility()
