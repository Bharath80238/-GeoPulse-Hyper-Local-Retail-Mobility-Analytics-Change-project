"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Commercial Retail CapEx, Lease ROI & 5-Year Payback Calculator
Author: Amit Prajapati (Member 3 - Spatial Mobility & Retail Catchment Analyst)
Role: Member 3 - Infotact Batch 22.1
"""

import os
import json
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
MONETIZATION_CSV = os.path.join(REPORTS_DIR, "catchment_monetization_estimates.csv")
STAFFING_CSV = os.path.join(REPORTS_DIR, "shift_staffing_recommendations.csv")
SCENARIO_CSV = os.path.join(REPORTS_DIR, "catchment_scenario_simulation.csv")
OUTPUT_ROI_CSV = os.path.join(REPORTS_DIR, "store_roi_payback_analysis.csv")
OUTPUT_ROI_JSON = os.path.join(REPORTS_DIR, "investment_payback_summary.json")

AUSTRALIAN_HOURLY_WAGE_AUD = 32.0
DISCOUNT_RATE = 0.08
LEASE_TERM_YEARS = 5

TENANT_UNIT_ECONOMICS = {
    "Luxury / Flagship Brand": {"fitout_capex_aud": 850000.0, "gross_margin_pct": 0.62, "opex_pct": 0.14},
    "QSR / Grab-and-Go": {"fitout_capex_aud": 380000.0, "gross_margin_pct": 0.64, "opex_pct": 0.16},
    "Specialty Dining & Cafe": {"fitout_capex_aud": 460000.0, "gross_margin_pct": 0.66, "opex_pct": 0.18},
    "Convenience Retail / Essential Services": {"fitout_capex_aud": 290000.0, "gross_margin_pct": 0.42, "opex_pct": 0.11},
    "High-Street Apparel / Lifestyle": {"fitout_capex_aud": 520000.0, "gross_margin_pct": 0.58, "opex_pct": 0.15},
}


def compute_5yr_npv(annual_ebitda, capex, discount_rate=DISCOUNT_RATE, years=LEASE_TERM_YEARS):
    """Calculate discounted 5-year lease Net Present Value in AUD."""
    pv_inflows = sum(annual_ebitda / ((1.0 + discount_rate) ** yr) for yr in range(1, years + 1))
    return round(float(pv_inflows - capex), 2)


def classify_investment_rating(annual_ebitda, payback_months, resilience_score):
    """Assign commercial real estate investment grade based on payback speed and resilience."""
    if annual_ebitda <= 0:
        return "C Unprofitable / Do Not Lease"
    if payback_months <= 12.0 and resilience_score >= 60.0:
        return "AAA Prime Fast Payback (<12 mo)"
    if payback_months <= 24.0:
        return "A Strong Commercial Yield (12-24 mo)"
    if payback_months <= 48.0:
        return "B Moderate Return (24-48 mo)"
    return "C Caution / Extended Payback (>48 mo)"


def generate_roi_payback_analysis():
    print("=" * 70)
    print("GeoPulse: Modeling Store CapEx, EBITDA Margins & 5-Year Lease Payback")
    print("=" * 70)

    for path in (MONETIZATION_CSV, STAFFING_CSV, SCENARIO_CSV):
        if not os.path.exists(path):
            raise FileNotFoundError(f"Missing prerequisite report: {path}")

    df_mon = pd.read_csv(MONETIZATION_CSV)[[
        "sensor_id", "sensor_name", "precinct_name", "store_viability_index",
        "recommended_tenant", "estimated_annual_turnover_aud", "sustainable_annual_rent_aud",
    ]]
    df_staff = pd.read_csv(STAFFING_CSV)[["sensor_id", "total_daily_staff_hours"]]
    df_scen = pd.read_csv(SCENARIO_CSV)[["sensor_id", "catchment_resilience_score"]]

    df = df_mon.merge(df_staff, on="sensor_id", how="inner").merge(df_scen, on="sensor_id", how="inner")

    rows = []
    for _, row in df.iterrows():
        tenant = row["recommended_tenant"]
        econ = TENANT_UNIT_ECONOMICS.get(
            tenant,
            {"fitout_capex_aud": 420000.0, "gross_margin_pct": 0.52, "opex_pct": 0.14},
        )
        gmv = float(row["estimated_annual_turnover_aud"])
        rent = float(row["sustainable_annual_rent_aud"])
        labor = float(row["total_daily_staff_hours"]) * 365.0 * AUSTRALIAN_HOURLY_WAGE_AUD
        capex = econ["fitout_capex_aud"]

        contribution_profit = gmv * (econ["gross_margin_pct"] - econ["opex_pct"])
        annual_ebitda = round(float(contribution_profit - rent - labor), 2)
        payback_months = round(float((capex / annual_ebitda) * 12.0), 1) if annual_ebitda > 0 else 999.0
        npv_5yr = compute_5yr_npv(annual_ebitda, capex)
        roi_5yr_pct = round(float((npv_5yr / capex) * 100.0), 1)

        rating = classify_investment_rating(annual_ebitda, payback_months, float(row["catchment_resilience_score"]))

        rows.append({
            "sensor_id": int(row["sensor_id"]),
            "sensor_name": row["sensor_name"],
            "precinct_name": row["precinct_name"],
            "recommended_tenant": tenant,
            "estimated_annual_turnover_aud": round(gmv, 2),
            "fitout_capex_aud": capex,
            "annual_rent_aud": round(rent, 2),
            "annual_labor_cost_aud": round(labor, 2),
            "estimated_annual_ebitda_aud": annual_ebitda,
            "payback_period_months": payback_months,
            "five_year_lease_npv_aud": npv_5yr,
            "five_year_roi_pct": roi_5yr_pct,
            "investment_rating": rating,
        })

    df_out = pd.DataFrame(rows).sort_values(
        by=["five_year_lease_npv_aud", "estimated_annual_ebitda_aud"], ascending=[False, False]
    )
    df_out.to_csv(OUTPUT_ROI_CSV, index=False)
    print(f"[OK] Exported store CapEx & ROI payback analysis ({len(df_out)} sites) -> {OUTPUT_ROI_CSV}")

    profitable = df_out[df_out["estimated_annual_ebitda_aud"] > 0]
    summary = {
        "module": "lease_roi_payback_calculator",
        "author": "Amit Prajapati (Member 3)",
        "total_sites_evaluated": int(len(df_out)),
        "profitable_sites_count": int(len(profitable)),
        "median_payback_months_profitable": round(float(profitable["payback_period_months"].median()), 1) if len(profitable) else 0.0,
        "total_network_5yr_npv_aud": round(float(df_out["five_year_lease_npv_aud"].sum()), 2),
        "investment_rating_counts": df_out["investment_rating"].value_counts().to_dict(),
        "top_5_npv_locations": df_out.head(5)[[
            "sensor_name", "precinct_name", "recommended_tenant",
            "estimated_annual_ebitda_aud", "payback_period_months", "five_year_lease_npv_aud", "investment_rating"
        ]].to_dict(orient="records"),
    }

    with open(OUTPUT_ROI_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(f"[OK] Exported investment payback summary -> {OUTPUT_ROI_JSON}")
    print("=" * 70)


if __name__ == "__main__":
    generate_roi_payback_analysis()
