"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Unified Dashboard Data Loader
Author: Amit Prajapati (Member 3 - Spatial Mobility & Retail Catchment Analyst)
Role: Member 3 - Infotact Batch 22.1
"""

import os
import json
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS_DIR = os.path.join(BASE_DIR, "reports")


def _read_json_safe(filename):
    path = os.path.join(REPORTS_DIR, filename)
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_dashboard_bundle():
    """Load and merge all GeoPulse Member 3 analytical outputs for dashboards."""
    df_svi = pd.read_csv(os.path.join(REPORTS_DIR, "store_viability_rankings.csv"))
    df_score = pd.read_csv(os.path.join(REPORTS_DIR, "master_retail_site_scorecard.csv"))[[
        "sensor_id", "lisa_cluster", "effective_capture_potential",
        "primary_recommended_tenant", "estimated_annual_turnover_aud",
        "rent_per_sqm_annual_aud", "catchment_resilience_score",
        "max_cannibalization_risk", "cannibalization_alert", "executive_decision",
    ]]
    df_sim = pd.read_csv(os.path.join(REPORTS_DIR, "catchment_scenario_simulation.csv"))[[
        "sensor_id", "baseline_monthly_turnover_aud",
        "weather_shock_turnover_aud", "weather_shock_delta_pct",
        "holiday_surge_turnover_aud", "holiday_surge_delta_pct",
        "transit_strike_turnover_aud", "transit_strike_delta_pct",
        "resilience_tier",
    ]]
    df_staff = pd.read_csv(os.path.join(REPORTS_DIR, "shift_staffing_recommendations.csv"))[[
        "sensor_id", "morning_shift_fte", "midday_shift_fte",
        "evening_shift_fte", "late_night_shift_fte",
        "peak_shift_fte", "total_daily_staff_hours", "staffing_deployment_model",
    ]]
    df_sat = pd.read_csv(os.path.join(REPORTS_DIR, "catchment_saturation_index.csv"))[[
        "sensor_id", "proximate_competitors_350m",
        "white_space_opportunity_index", "market_saturation_tier",
    ]]
    df_rent = pd.read_csv(os.path.join(REPORTS_DIR, "rent_sensitivity_simulation.csv"))[[
        "sensor_id", "break_even_hourly_footfall",
        "ocr_at_minus_30pct_footfall", "recommended_lease_structure",
    ]]

    sites_df = (
        df_svi
        .merge(df_score, on="sensor_id", how="left")
        .merge(df_sim, on="sensor_id", how="left")
        .merge(df_staff, on="sensor_id", how="left")
        .merge(df_sat, on="sensor_id", how="left")
        .merge(df_rent, on="sensor_id", how="left")
        .sort_values(by="rank")
        .reset_index(drop=True)
    )

    return {
        "sites_df": sites_df,
        "hourly_df": pd.read_csv(os.path.join(REPORTS_DIR, "hourly_diurnal_curves.csv")),
        "precinct_df": pd.read_csv(os.path.join(REPORTS_DIR, "precinct_comparative_benchmark.csv")),
        "cannibalization_df": pd.read_csv(os.path.join(REPORTS_DIR, "store_cannibalization_risk.csv")),
        "portfolios_df": pd.read_csv(os.path.join(REPORTS_DIR, "store_expansion_portfolios.csv")),
        "affinity_df": pd.read_csv(os.path.join(REPORTS_DIR, "cross_shopping_affinity_matrix.csv")),
        "summaries": {
            "ingestion": _read_json_safe("data_ingestion_summary.json"),
            "temporal": _read_json_safe("temporal_patterns_summary.json"),
            "viability": _read_json_safe("store_viability_summary.json"),
            "scorecard": _read_json_safe("scorecard_summary.json"),
            "morans": _read_json_safe("morans_i_summary.json"),
            "scenario": _read_json_safe("scenario_stress_test_summary.json"),
            "precinct": _read_json_safe("precinct_benchmark_summary.json"),
            "staffing": _read_json_safe("staffing_optimization_summary.json"),
            "whitespace": _read_json_safe("white_space_opportunity_summary.json"),
            "huff": _read_json_safe("huff_model_summary.json"),
        },
    }
