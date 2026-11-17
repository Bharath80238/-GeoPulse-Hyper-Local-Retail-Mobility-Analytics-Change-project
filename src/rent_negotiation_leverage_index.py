"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Commercial Rent Negotiation Leverage Index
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

LEVERAGE_POSTURES = [
    (65.0, "Strong Tenant Leverage: Demand Fitout Rebate & Caps"),
    (45.0, "Balanced Negotiation: Target Escalation Clause Cap"),
    (25.0, "Landlord Market: Expect Competition for Leasehold"),
]


def compute_rent_negotiation_leverage():
    """Quantify tenant bargaining power from saturation overlap, rent affordability, and rain exposure."""
    df = load_merged_sensor_frame([
        ("catchment_monetization_estimates.csv", [
            "sensor_id", "sensor_name", "precinct_name", "estimated_annual_turnover_aud", "sustainable_annual_rent_aud",
        ]),
        ("catchment_saturation_index.csv", [
            "sensor_id", "mean_overlap_cri", "proximate_competitors_350m",
        ]),
        ("weather_precipitation_elasticity.csv", [
            "sensor_id", "rain_elasticity_coefficient",
        ]),
    ])

    rows = []
    for _, r in df.iterrows():
        overlap_cri = float(r["mean_overlap_cri"])
        rain_drag = abs(float(r["rain_elasticity_coefficient"])) * 100.0
        comp_count = int(r["proximate_competitors_350m"])
        rent_ratio = safe_ratio(r["sustainable_annual_rent_aud"], r["estimated_annual_turnover_aud"], 0.1)

        leverage_score = clamp_score(
            (overlap_cri * 0.45) + (rain_drag * 0.65) + min(comp_count * 1.4, 24.0) - (rent_ratio * 60.0)
        )
        rows.append({
            "sensor_id": int(r["sensor_id"]),
            "sensor_name": r["sensor_name"],
            "precinct_name": r["precinct_name"],
            "mean_overlap_cri": round(overlap_cri, 2),
            "rain_vulnerability_pct": round(rain_drag, 2),
            "sustainable_rent_to_gmv_ratio": round(rent_ratio, 4),
            "tenant_negotiation_leverage_index": leverage_score,
            "negotiation_posture": classify_tier(leverage_score, LEVERAGE_POSTURES, "Trophy Site: Landlord Premium"),
        })

    out = pd.DataFrame(rows).sort_values("tenant_negotiation_leverage_index", ascending=False)
    summary = {
        "leases_evaluated": int(len(out)),
        "mean_tenant_leverage_index": round(float(out["tenant_negotiation_leverage_index"].mean()), 2),
        "posture_counts": out["negotiation_posture"].value_counts().to_dict(),
        "highest_tenant_leverage_site": str(out.iloc[0]["sensor_name"]),
    }
    return export_report_and_summary(
        out,
        "rent_negotiation_leverage.csv",
        summary,
        "rent_negotiation_summary.json",
        "Commercial Rent Negotiation Leverage Analysis",
    )


if __name__ == "__main__":
    compute_rent_negotiation_leverage()
