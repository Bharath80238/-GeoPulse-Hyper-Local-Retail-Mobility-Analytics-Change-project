"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Click-and-Collect Smart Parcel Locker Optimizer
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

LOCKER_TIERS = [
    (72.0, "High-Density 96-Compartment Smart Locker Bank"),
    (52.0, "Standard 48-Compartment Transit Wall"),
    (34.0, "Compact 24-Compartment Storefront Kiosk"),
]


def optimize_click_collect_lockers():
    """Size automated parcel locker capacity using BOPIS readiness, evening pickup demand, and rent efficiency."""
    df = load_merged_sensor_frame([
        ("omnichannel_fulfillment_nodes.csv", [
            "sensor_id", "sensor_name", "precinct_name", "bopis_suitability_score", "rent_per_sqm_aud",
        ]),
        ("day_night_mobility_profiles.csv", [
            "sensor_id", "night_volume_share_pct", "total_24h_daily_equivalent",
        ]),
    ])

    rows = []
    for _, r in df.iterrows():
        bopis = float(r["bopis_suitability_score"])
        rent_sqm = float(r["rent_per_sqm_aud"])
        night_share = float(r["night_volume_share_pct"])
        daily_flow = float(r["total_24h_daily_equivalent"])

        efficiency_bonus = min(22.0, safe_ratio(bopis * 300.0, rent_sqm, 10.0))
        locker_score = clamp_score((bopis * 0.65) + (night_share * 0.42) + efficiency_bonus * 0.45)
        daily_parcels = max(25, int(round((daily_flow * (locker_score / 100.0)) * 0.014)))
        rows.append({
            "sensor_id": int(r["sensor_id"]),
            "sensor_name": r["sensor_name"],
            "precinct_name": r["precinct_name"],
            "bopis_suitability_score": round(bopis, 2),
            "rent_per_sqm_aud": round(rent_sqm, 2),
            "locker_deployment_score": locker_score,
            "projected_daily_parcel_handovers": daily_parcels,
            "recommended_locker_bank": classify_tier(locker_score, LOCKER_TIERS, "Over-the-Counter Pickup Only"),
        })

    out = pd.DataFrame(rows).sort_values("locker_deployment_score", ascending=False)
    summary = {
        "locations_modeled": int(len(out)),
        "total_projected_daily_parcels": int(out["projected_daily_parcel_handovers"].sum()),
        "bank_distribution": out["recommended_locker_bank"].value_counts().to_dict(),
        "top_locker_node": str(out.iloc[0]["sensor_name"]),
    }
    return export_report_and_summary(
        out,
        "click_collect_locker_plan.csv",
        summary,
        "click_collect_locker_summary.json",
        "Click-and-Collect Smart Locker Capacity Optimizer",
    )


if __name__ == "__main__":
    optimize_click_collect_lockers()
