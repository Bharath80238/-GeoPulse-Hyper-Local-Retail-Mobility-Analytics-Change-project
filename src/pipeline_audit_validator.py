"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: End-to-End Pipeline Integrity & Cross-Report Reconciliation Auditor
Author: Amit Prajapati (Member 3 - Spatial Mobility & Retail Catchment Analyst)
Role: Member 3 - Infotact Batch 22.1
"""

import os
import json
import sqlite3
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
DB_PATH = os.path.join(BASE_DIR, "data", "processed", "geopulse.db")
OUTPUT_INVENTORY_CSV = os.path.join(REPORTS_DIR, "analytical_deliverables_inventory.csv")
OUTPUT_AUDIT_JSON = os.path.join(REPORTS_DIR, "pipeline_integrity_audit.json")

# Datasets required to cover all 58 active Melbourne CBD retail catchments
SITE_LEVEL_REPORTS = [
    ("store_viability_rankings.csv", "Store Viability Index (SVI)", "store_viability_index", 0.0, 100.0),
    ("pedestrian_catchment_radii.csv", "Isochrone Catchment Buffers", "effective_capture_potential", 0.0, None),
    ("master_retail_site_scorecard.csv", "Master Executive Site Scorecard", "estimated_annual_turnover_aud", 0.0, None),
    ("catchment_monetization_estimates.csv", "Turnover & Rent Monetization", "estimated_annual_turnover_aud", 0.0, None),
    ("catchment_scenario_simulation.csv", "Urban Shock Stress Simulator", "catchment_resilience_score", 0.0, 100.0),
    ("day_night_mobility_profiles.csv", "Day-to-Night Activation Profiler", "late_night_vitality_index", 0.0, 100.0),
    ("corridor_pedestrian_velocity.csv", "Corridor Street Velocity Model", "dwell_potential_index", 0.0, 100.0),
    ("rent_sensitivity_simulation.csv", "Lease OCR & Rent Sensitivity", "break_even_hourly_footfall", 0.0, None),
    ("shift_staffing_recommendations.csv", "Shift Staffing FTE Scheduler", "total_daily_staff_hours", 1.0, None),
    ("catchment_saturation_index.csv", "White-Space & Saturation Index", "white_space_opportunity_index", 0.0, 100.0),
    ("seasonal_demand_forecasts.csv", "Q1-Q4 Seasonal Demand Forecaster", "seasonal_projected_annual_aud", 0.0, None),
    ("omnichannel_fulfillment_nodes.csv", "BOPIS & Dark-Store Router", "bopis_suitability_score", 0.0, 100.0),
    ("store_roi_payback_analysis.csv", "CapEx, EBITDA & 5-Yr Lease ROI", "fitout_capex_aud", 1.0, None),
    ("dooh_signage_valuation.csv", "DOOH Billboard CPM Valuation", "estimated_annual_media_value_aud", 1.0, None),
    ("pedestrian_congestion_risk.csv", "Crowd Safety & Bottleneck Risk", "congestion_pressure_score", 0.0, 100.0),
    ("esg_sustainable_location_scores.csv", "Walk-Transit ESG Retail Index", "esg_retail_location_score", 0.0, 100.0),
    ("tourist_local_cohort_profiles.csv", "Tourist vs Local Cohort Segmentation", "tourist_leisure_index", 0.0, 100.0),
    ("popup_kiosk_suitability.csv", "Pop-Up Kiosk Suitability", "popup_kiosk_suitability_score", 0.0, 100.0),
    ("night_economy_hospitality_scores.csv", "Night Economy Hospitality Yield", "night_economy_hospitality_index", 0.0, 100.0),
    ("ev_micromobility_hub_scores.csv", "EV & Micromobility Hub Siting", "ev_micromobility_hub_score", 0.0, 100.0),
    ("click_collect_locker_plan.csv", "Click-and-Collect Locker Capacity", "locker_deployment_score", 0.0, 100.0),
    ("rent_negotiation_leverage.csv", "Lease Rent Negotiation Leverage", "tenant_negotiation_leverage_index", 0.0, 100.0),
    ("dwell_monetization_matrix.csv", "Dwell Monetization & Capture Yield", "dwell_capture_efficiency_score", 0.0, 100.0),
    ("weather_contingency_retail_plan.csv", "Weather Contingency Resilience", "weather_contingency_resilience_score", 0.0, 100.0),
    ("anchor_spillover_estimates.csv", "Anchor Tenant LISA Spillover", "anchor_halo_spillover_index", 0.0, 100.0),
    ("crowd_security_patrol_roster.csv", "Crowd Security Patrol Scheduling", "patrol_urgency_index", 0.0, 100.0),
    ("lease_renewal_risk_scores.csv", "Lease Renewal Downside Risk", "lease_renewal_risk_score", 0.0, 100.0),
    ("franchise_territory_bundles.csv", "Franchise Territory Bundling", "franchise_bundle_fit_score", 0.0, 100.0),
    ("smart_lighting_energy_schedule.csv", "Smart Signage Lighting & Energy", "projected_energy_reduction_pct", 0.0, 100.0),
    ("retail_category_gaps.csv", "Retail Category Supply-Gap Detector", "category_gap_opportunity_score", 0.0, 100.0),
    ("accessibility_inclusion_audit.csv", "Step-Free Accessibility Inclusion", "accessibility_inclusion_score", 0.0, 100.0),
    ("executive_kpi_leaderboard.csv", "Multi-Pillar Executive KPI Leaderboard", "executive_composite_kpi", 0.0, 100.0),
]


def audit_csv_deliverable(filename, domain, metric_col, min_bound, max_bound):
    """Validate existence, schema row count, missing sensor IDs, and bounds for a report."""
    path = os.path.join(REPORTS_DIR, filename)
    if not os.path.exists(path):
        return {
            "artifact_file": filename, "domain": domain, "exists": False,
            "row_count": 0, "column_count": 0, "null_critical_count": -1,
            "bounds_valid": False, "file_size_kb": 0.0, "audit_status": "FAIL (Missing)"
        }

    df = pd.read_csv(path)
    nulls = int(df[["sensor_id", metric_col]].isna().sum().sum()) if metric_col in df.columns and "sensor_id" in df.columns else -1
    bounds_ok = True
    if metric_col in df.columns:
        series = df[metric_col]
        if min_bound is not None and not (series >= min_bound).all():
            bounds_ok = False
        if max_bound is not None and not (series <= max_bound).all():
            bounds_ok = False
    else:
        bounds_ok = False

    row_ok = len(df) == 58
    passed = row_ok and nulls == 0 and bounds_ok
    return {
        "artifact_file": filename,
        "domain": domain,
        "exists": True,
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "null_critical_count": nulls,
        "bounds_valid": bool(bounds_ok),
        "file_size_kb": round(os.path.getsize(path) / 1024.0, 2),
        "audit_status": "PASS" if passed else "FAIL",
    }


def verify_sqlite_warehouse():
    """Confirm SQLite warehouse tables and record counts."""
    if not os.path.exists(DB_PATH):
        return {"database_present": False, "sensor_locations_rows": 0, "hourly_counts_rows": 0}
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM sensor_locations;")
    sensors_cnt = int(cur.fetchone()[0])
    cur.execute("SELECT COUNT(*) FROM hourly_pedestrian_counts;")
    counts_cnt = int(cur.fetchone()[0])
    conn.close()
    return {
        "database_present": True,
        "sensor_locations_rows": sensors_cnt,
        "hourly_counts_rows": counts_cnt,
    }


def run_pipeline_integrity_audit():
    print("=" * 70)
    print("GeoPulse: Executing End-to-End Analytical Pipeline Integrity Audit")
    print("=" * 70)

    inventory = [audit_csv_deliverable(*spec) for spec in SITE_LEVEL_REPORTS]
    df_inv = pd.DataFrame(inventory)
    df_inv.to_csv(OUTPUT_INVENTORY_CSV, index=False)
    print(f"[OK] Exported deliverables inventory ({len(df_inv)} tables) -> {OUTPUT_INVENTORY_CSV}")

    # Cross-report annual GMV reconciliation
    gmv_mon = float(pd.read_csv(os.path.join(REPORTS_DIR, "catchment_monetization_estimates.csv"))["estimated_annual_turnover_aud"].sum())
    gmv_score = float(pd.read_csv(os.path.join(REPORTS_DIR, "master_retail_site_scorecard.csv"))["estimated_annual_turnover_aud"].sum())
    gmv_prec = float(pd.read_csv(os.path.join(REPORTS_DIR, "precinct_comparative_benchmark.csv"))["total_precinct_annual_gmv_aud"].sum())
    max_gmv_drift = round(max(abs(gmv_mon - gmv_score), abs(gmv_mon - gmv_prec)), 4)

    db_status = verify_sqlite_warehouse()
    passed_tables = int((df_inv["audit_status"] == "PASS").sum())
    all_passed = (passed_tables == len(SITE_LEVEL_REPORTS)) and (max_gmv_drift < 1.0) and db_status["database_present"]

    audit_summary = {
        "module": "pipeline_audit_validator",
        "author": "Amit Prajapati (Member 3)",
        "overall_pipeline_status": "PASS" if all_passed else "WARN",
        "site_level_tables_audited": int(len(df_inv)),
        "site_level_tables_passed": passed_tables,
        "sqlite_warehouse_status": db_status,
        "cross_report_gmv_reconciliation_aud": {
            "monetization_total_aud": round(gmv_mon, 2),
            "scorecard_total_aud": round(gmv_score, 2),
            "precinct_benchmark_total_aud": round(gmv_prec, 2),
            "max_discrepancy_aud": max_gmv_drift,
            "reconciled": max_gmv_drift < 1.0,
        },
        "total_analytical_csv_json_files": len([
            f for f in os.listdir(REPORTS_DIR) if f.endswith((".csv", ".json", ".html", ".md"))
        ]),
    }

    with open(OUTPUT_AUDIT_JSON, "w", encoding="utf-8") as f:
        json.dump(audit_summary, f, indent=2)
    print(f"[OK] Exported pipeline integrity audit ({audit_summary['overall_pipeline_status']}) -> {OUTPUT_AUDIT_JSON}")
    print("=" * 70)


if __name__ == "__main__":
    run_pipeline_integrity_audit()
