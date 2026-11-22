"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Multi-Year Lease Renewal & Downside Risk Scorer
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

RENEWAL_ACTIONS = [
    (68.0, "High Risk: Renegotiate Rent Down or Exit Corridor"),
    (46.0, "Watchlist: Cap Annual Escalation & Add Break Clause"),
    (25.0, "Stable Lease: Standard 5-Year Renewal Terms"),
]


def evaluate_lease_renewal_risk():
    """Score lease renewal risk combining payback length, saturation CRI overlap, and seasonality."""
    df = load_merged_sensor_frame([
        ("store_roi_payback_analysis.csv", [
            "sensor_id", "sensor_name", "precinct_name", "payback_period_months",
            "five_year_roi_pct", "estimated_annual_ebitda_aud",
        ]),
        ("catchment_saturation_index.csv", [
            "sensor_id", "mean_overlap_cri", "max_overlap_cri",
        ]),
        ("seasonal_demand_forecasts.csv", [
            "sensor_id", "peak_to_trough_swing_pct",
        ]),
    ])

    rows = []
    for _, r in df.iterrows():
        payback = float(r["payback_period_months"])
        roi = float(r["five_year_roi_pct"])
        cri = float(r["mean_overlap_cri"])
        swing = float(r["peak_to_trough_swing_pct"])

        risk_score = clamp_score(
            min(payback * 0.85, 45.0) + (cri * 0.35) + (swing * 0.45) - max(0.0, roi * 0.08)
        )
        rows.append({
            "sensor_id": int(r["sensor_id"]),
            "sensor_name": r["sensor_name"],
            "precinct_name": r["precinct_name"],
            "payback_period_months": round(payback, 1),
            "five_year_roi_pct": round(roi, 2),
            "mean_overlap_cri": round(cri, 2),
            "lease_renewal_risk_score": risk_score,
            "renewal_recommendation": classify_tier(risk_score, RENEWAL_ACTIONS, "Prime Anchor: Lock Long-Term Extension"),
        })

    out = pd.DataFrame(rows).sort_values("lease_renewal_risk_score", ascending=False)
    summary = {
        "leases_audited": int(len(out)),
        "mean_renewal_risk_score": round(float(out["lease_renewal_risk_score"].mean()), 2),
        "recommendation_counts": out["renewal_recommendation"].value_counts().to_dict(),
        "highest_risk_site": str(out.iloc[0]["sensor_name"]),
    }
    return export_report_and_summary(
        out,
        "lease_renewal_risk_scores.csv",
        summary,
        "lease_renewal_risk_summary.json",
        "Lease Renewal Downside Risk Scoring",
    )


if __name__ == "__main__":
    evaluate_lease_renewal_risk()
