"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Retail Shift Staffing & Dynamic Trading Hours Optimizer
Author: Amit Prajapati (Member 3 - Spatial Mobility & Retail Catchment Analyst)
Role: Member 3 - Infotact Batch 22.1
"""

import os
import json
import math
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
DAY_NIGHT_CSV = os.path.join(REPORTS_DIR, "day_night_mobility_profiles.csv")
RUSH_HOUR_CSV = os.path.join(REPORTS_DIR, "rush_hour_arrival_velocity.csv")
TENANT_CSV = os.path.join(REPORTS_DIR, "tenant_site_recommendations.csv")
OUTPUT_STAFFING_CSV = os.path.join(REPORTS_DIR, "shift_staffing_recommendations.csv")
OUTPUT_STAFFING_JSON = os.path.join(REPORTS_DIR, "staffing_optimization_summary.json")

# Pedestrian throughput served per retail associate per hour by tenant archetype
CAPTURE_RATE_AND_CAPACITY = {
    "Luxury / Flagship Brand": {"capture_pct": 0.016, "customers_per_staff_hr": 8.0},
    "QSR / Grab-and-Go": {"capture_pct": 0.048, "customers_per_staff_hr": 28.0},
    "Specialty Dining & Cafe": {"capture_pct": 0.032, "customers_per_staff_hr": 14.0},
    "Convenience Retail / Essential Services": {"capture_pct": 0.055, "customers_per_staff_hr": 32.0},
    "High-Street Apparel / Lifestyle": {"capture_pct": 0.025, "customers_per_staff_hr": 12.0},
}


def compute_shift_headcount(hourly_traffic, tenant_category):
    """Compute minimum store associate FTE headcount for a given traffic level."""
    params = CAPTURE_RATE_AND_CAPACITY.get(
        tenant_category,
        {"capture_pct": 0.030, "customers_per_staff_hr": 16.0}
    )
    expected_customers_hr = max(0.0, float(hourly_traffic)) * params["capture_pct"]
    raw_headcount = expected_customers_hr / params["customers_per_staff_hr"]
    return int(max(1, math.ceil(raw_headcount)))


def classify_staffing_model(total_daily_fte_hours, weekend_surge_ratio, late_night_share_pct):
    """Classify store labor deployment model based on diurnal concentration."""
    if late_night_share_pct >= 13.0:
        return "24/7 Extended Night-Shift Rotation"
    if weekend_surge_ratio >= 1.15:
        return "Weekend-Heavy Casual Flex Roster"
    if total_daily_fte_hours >= 45:
        return "High-Throughput Multi-Shift Anchor"
    return "Lean Core Daytime Roster"


def generate_shift_staffing_plan():
    print("=" * 70)
    print("GeoPulse: Optimizing Retail Shift Staffing & Trading Windows")
    print("=" * 70)

    for path in (DAY_NIGHT_CSV, RUSH_HOUR_CSV, TENANT_CSV):
        if not os.path.exists(path):
            raise FileNotFoundError(f"Missing prerequisite report: {path}")

    df_dn = pd.read_csv(DAY_NIGHT_CSV)
    df_rush = pd.read_csv(RUSH_HOUR_CSV)[[
        "sensor_id", "morning_peak_volume", "evening_peak_volume",
        "off_peak_baseline", "rush_surge_multiplier"
    ]]
    df_ten = pd.read_csv(TENANT_CSV)[[
        "sensor_id", "primary_recommended_tenant", "avg_hourly_footfall", "weekend_surge_ratio"
    ]]

    df = df_dn.merge(df_rush, on="sensor_id", how="inner").merge(df_ten, on="sensor_id", how="inner")

    rows = []
    for _, row in df.iterrows():
        tenant = row["primary_recommended_tenant"]
        daily_equiv = float(row["total_24h_daily_equivalent"])
        late_night_pct = float(row["late_night_share_pct"])
        weekend_ratio = float(row["weekend_surge_ratio"])

        morning_fte = compute_shift_headcount(row["morning_peak_volume"], tenant)
        midday_fte = compute_shift_headcount(row["avg_hourly_footfall"], tenant)
        evening_fte = compute_shift_headcount(row["evening_peak_volume"], tenant)
        late_night_hourly = (daily_equiv * (late_night_pct / 100.0)) / 5.0
        late_night_fte = compute_shift_headcount(late_night_hourly, tenant) if late_night_pct >= 10.0 else 0

        # Shift durations (morning 4h, midday 5h, evening 4h, late night 3h when active)
        daily_staff_hours = (morning_fte * 4) + (midday_fte * 5) + (evening_fte * 4) + (late_night_fte * 3)
        weekend_flex_pct = round(max(0.0, (weekend_ratio - 1.0) * 100.0), 1)

        peak_shift_fte = max(morning_fte, midday_fte, evening_fte)
        labor_efficiency_score = round(float(min(100.0, (row["avg_hourly_footfall"] / max(1, daily_staff_hours)) * 4.5)), 2)

        staffing_model = classify_staffing_model(daily_staff_hours, weekend_ratio, late_night_pct)

        rows.append({
            "sensor_id": int(row["sensor_id"]),
            "sensor_name": row["sensor_name"],
            "precinct_name": row["precinct_name"],
            "primary_recommended_tenant": tenant,
            "recommended_trading_window": row["recommended_trading_window"],
            "morning_shift_fte": morning_fte,
            "midday_shift_fte": midday_fte,
            "evening_shift_fte": evening_fte,
            "late_night_shift_fte": late_night_fte,
            "peak_shift_fte": peak_shift_fte,
            "total_daily_staff_hours": int(daily_staff_hours),
            "weekend_flex_buffer_pct": weekend_flex_pct,
            "labor_efficiency_score": labor_efficiency_score,
            "staffing_deployment_model": staffing_model,
        })

    df_out = pd.DataFrame(rows).sort_values(
        by=["total_daily_staff_hours", "labor_efficiency_score"], ascending=[False, False]
    )
    df_out.to_csv(OUTPUT_STAFFING_CSV, index=False)
    print(f"[OK] Exported retail shift staffing schedules ({len(df_out)} nodes) -> {OUTPUT_STAFFING_CSV}")

    precinct_labor = (
        df_out.groupby("precinct_name")
        .agg(
            node_count=("sensor_id", "count"),
            avg_daily_staff_hours=("total_daily_staff_hours", "mean"),
            avg_labor_efficiency=("labor_efficiency_score", "mean"),
            late_night_staffed_nodes=("late_night_shift_fte", lambda s: int((s > 0).sum())),
        )
        .round(2)
        .to_dict(orient="index")
    )

    summary = {
        "module": "shift_staffing_optimizer",
        "author": "Amit Prajapati (Member 3)",
        "total_nodes_scheduled": int(len(df_out)),
        "total_cbd_daily_labor_hours": int(df_out["total_daily_staff_hours"].sum()),
        "avg_daily_staff_hours_per_store": round(float(df_out["total_daily_staff_hours"].mean()), 2),
        "late_night_enabled_locations": int((df_out["late_night_shift_fte"] > 0).sum()),
        "deployment_model_counts": df_out["staffing_deployment_model"].value_counts().to_dict(),
        "top_labor_demand_nodes": df_out.head(5)[[
            "sensor_name", "precinct_name", "peak_shift_fte",
            "total_daily_staff_hours", "staffing_deployment_model"
        ]].to_dict(orient="records"),
        "precinct_labor_benchmarks": precinct_labor,
    }

    with open(OUTPUT_STAFFING_JSON, "w") as f:
        json.dump(summary, f, indent=2)
    print(f"[OK] Exported staffing optimization summary -> {OUTPUT_STAFFING_JSON}")
    print("=" * 70)


if __name__ == "__main__":
    generate_shift_staffing_plan()
