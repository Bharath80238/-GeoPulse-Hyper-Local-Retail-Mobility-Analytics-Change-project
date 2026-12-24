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


def _merge_optional_report(base_df, filename, cols):
    """Merge an analytical report CSV onto sites_df cleanly when present."""
    path = os.path.join(REPORTS_DIR, filename)
    if not os.path.exists(path):
        return base_df
    df_extra = pd.read_csv(path)[cols]
    return base_df.merge(df_extra, on="sensor_id", how="left")


def load_dashboard_bundle():
    """Load and merge all GeoPulse Member 3 analytical outputs for dashboards."""
    df_svi = pd.read_csv(os.path.join(REPORTS_DIR, "store_viability_rankings.csv"))
    optional_merges = [
        ("master_retail_site_scorecard.csv", [
            "sensor_id", "lisa_cluster", "effective_capture_potential",
            "primary_recommended_tenant", "estimated_annual_turnover_aud",
            "rent_per_sqm_annual_aud", "catchment_resilience_score",
            "max_cannibalization_risk", "cannibalization_alert", "executive_decision",
        ]),
        ("catchment_scenario_simulation.csv", [
            "sensor_id", "baseline_monthly_turnover_aud",
            "weather_shock_turnover_aud", "weather_shock_delta_pct",
            "holiday_surge_turnover_aud", "holiday_surge_delta_pct",
            "transit_strike_turnover_aud", "transit_strike_delta_pct",
            "resilience_tier",
        ]),
        ("shift_staffing_recommendations.csv", [
            "sensor_id", "morning_shift_fte", "midday_shift_fte",
            "evening_shift_fte", "late_night_shift_fte",
            "peak_shift_fte", "total_daily_staff_hours", "staffing_deployment_model",
        ]),
        ("catchment_saturation_index.csv", [
            "sensor_id", "proximate_competitors_350m",
            "white_space_opportunity_index", "market_saturation_tier",
        ]),
        ("rent_sensitivity_simulation.csv", [
            "sensor_id", "break_even_hourly_footfall",
            "ocr_at_minus_30pct_footfall", "recommended_lease_structure",
        ]),
        ("seasonal_demand_forecasts.csv", [
            "sensor_id", "q1_turnover_aud", "q2_turnover_aud",
            "q3_turnover_aud", "q4_turnover_aud", "seasonal_projected_annual_aud", "peak_quarter",
        ]),
        ("omnichannel_fulfillment_nodes.csv", [
            "sensor_id", "bopis_suitability_score", "dark_store_suitability_score",
            "omnichannel_fulfillment_role",
        ]),
        ("store_roi_payback_analysis.csv", [
            "sensor_id", "fitout_capex_aud", "estimated_annual_ebitda_aud",
            "payback_period_months", "five_year_lease_npv_aud", "investment_rating",
        ]),
        ("dooh_signage_valuation.csv", [
            "sensor_id", "daily_viewable_impressions", "effective_cpm_aud",
            "estimated_annual_media_value_aud", "recommended_dooh_format",
        ]),
        ("pedestrian_congestion_risk.csv", [
            "sensor_id", "peak_burst_ratio", "congestion_pressure_score", "crowd_management_tier",
        ]),
        ("esg_sustainable_location_scores.csv", [
            "sensor_id", "public_transit_feeder_pct", "esg_retail_location_score", "esg_certification_tier",
        ]),
        ("tourist_local_cohort_profiles.csv", [
            "sensor_id", "tourist_leisure_index", "local_commuter_share_pct", "cohort_classification",
        ]),
        ("popup_kiosk_suitability.csv", [
            "sensor_id", "popup_kiosk_suitability_score", "recommended_popup_tier",
        ]),
        ("night_economy_hospitality_scores.csv", [
            "sensor_id", "night_economy_hospitality_index", "projected_evening_revenue_aud",
        ]),
        ("ev_micromobility_hub_scores.csv", [
            "sensor_id", "ev_micromobility_hub_score", "recommended_dock_bays",
        ]),
        ("click_collect_locker_plan.csv", [
            "sensor_id", "locker_deployment_score", "projected_daily_parcel_handovers",
        ]),
        ("rent_negotiation_leverage.csv", [
            "sensor_id", "tenant_negotiation_leverage_index", "negotiation_posture",
        ]),
        ("dwell_monetization_matrix.csv", [
            "sensor_id", "dwell_capture_efficiency_score", "revenue_per_1k_pedestrians_aud",
        ]),
        ("weather_contingency_retail_plan.csv", [
            "sensor_id", "weather_contingency_resilience_score", "contingency_playbook",
        ]),
        ("anchor_spillover_estimates.csv", [
            "sensor_id", "anchor_halo_spillover_index", "projected_daily_halo_pedestrians",
        ]),
        ("crowd_security_patrol_roster.csv", [
            "sensor_id", "patrol_urgency_index", "recommended_daily_patrol_hours",
        ]),
        ("lease_renewal_risk_scores.csv", [
            "sensor_id", "lease_renewal_risk_score", "renewal_recommendation",
        ]),
        ("franchise_territory_bundles.csv", [
            "sensor_id", "franchise_bundle_fit_score", "franchise_bundle_tier",
        ]),
        ("smart_lighting_energy_schedule.csv", [
            "sensor_id", "projected_energy_reduction_pct", "lighting_schedule_profile",
        ]),
        ("retail_category_gaps.csv", [
            "sensor_id", "category_gap_opportunity_score", "priority_unmet_category",
        ]),
        ("accessibility_inclusion_audit.csv", [
            "sensor_id", "accessibility_inclusion_score", "accessibility_grade",
        ]),
        ("executive_kpi_leaderboard.csv", [
            "sensor_id", "leaderboard_rank", "executive_composite_kpi",
        ]),
    ]

    sites_df = df_svi.copy()
    for fname, cols in optional_merges:
        sites_df = _merge_optional_report(sites_df, fname, cols)
    sites_df = sites_df.sort_values(by="rank").reset_index(drop=True)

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
            "seasonal": _read_json_safe("seasonal_forecast_summary.json"),
            "omnichannel": _read_json_safe("omnichannel_network_summary.json"),
            "roi": _read_json_safe("investment_payback_summary.json"),
            "dooh": _read_json_safe("dooh_advertising_summary.json"),
            "safety": _read_json_safe("crowd_safety_summary.json"),
            "esg": _read_json_safe("sustainability_esg_summary.json"),
            "cohorts": _read_json_safe("tourist_local_cohort_summary.json"),
            "kiosk": _read_json_safe("popup_kiosk_summary.json"),
            "night_economy": _read_json_safe("night_economy_summary.json"),
            "micromobility": _read_json_safe("ev_micromobility_summary.json"),
            "lockers": _read_json_safe("click_collect_locker_summary.json"),
            "rent_leverage": _read_json_safe("rent_negotiation_summary.json"),
            "dwell_yield": _read_json_safe("dwell_monetization_summary.json"),
            "weather_plan": _read_json_safe("weather_contingency_summary.json"),
            "anchor_halo": _read_json_safe("anchor_spillover_summary.json"),
            "crowd_patrol": _read_json_safe("crowd_security_summary.json"),
            "lease_risk": _read_json_safe("lease_renewal_risk_summary.json"),
            "franchise": _read_json_safe("franchise_territory_summary.json"),
            "lighting": _read_json_safe("smart_lighting_summary.json"),
            "category_gaps": _read_json_safe("retail_category_gap_summary.json"),
            "accessibility": _read_json_safe("accessibility_inclusion_summary.json"),
            "executive_kpi": _read_json_safe("executive_kpi_summary.json"),
        },
    }
