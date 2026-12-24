"""
GeoPulse Mobility Analytics - Comprehensive Unit Test Suite
Author: Amit Prajapati (Member 3 - Spatial Mobility & Retail Catchment Analyst)
Role: Member 3 - Infotact Batch 22.1
"""

import os
import sys
import unittest
import sqlite3
import pandas as pd
import json

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
DB_PATH = os.path.join(BASE_DIR, "data", "processed", "geopulse.db")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")

class TestGeoPulseMobilityAnalytics(unittest.TestCase):

    def test_01_database_and_warehouse_integrity(self):
        """Verify SQLite analytical database contains valid sensor and mobility tables."""
        self.assertTrue(os.path.exists(DB_PATH), f"Database not found at {DB_PATH}")
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [row[0] for row in cursor.fetchall()]
        self.assertIn("sensor_locations", tables)
        self.assertIn("hourly_pedestrian_counts", tables)

        cursor.execute("SELECT COUNT(*) FROM sensor_locations;")
        sensor_count = cursor.fetchone()[0]
        self.assertGreaterEqual(sensor_count, 50, "Sensor table should have at least 50 sensors")

        cursor.execute("SELECT COUNT(*) FROM hourly_pedestrian_counts;")
        records_count = cursor.fetchone()[0]
        self.assertGreaterEqual(records_count, 100000, "Hourly counts table should have ingested records")

        conn.close()

    def test_02_spatial_clustering_profile(self):
        """Verify retail precinct clustering generates valid clusters and density tiers."""
        spatial_csv = os.path.join(REPORTS_DIR, "sensor_spatial_profile.csv")
        self.assertTrue(os.path.exists(spatial_csv), "sensor_spatial_profile.csv must exist")

        df = pd.read_csv(spatial_csv)
        self.assertIn("sensor_id", df.columns)
        self.assertIn("retail_precinct", df.columns)
        self.assertIn("density_tier", df.columns)
        self.assertIn("distance_to_cbd_center_m", df.columns)

        self.assertEqual(df['retail_precinct'].isnull().sum(), 0)
        self.assertGreaterEqual(df['retail_precinct'].nunique(), 4)

    def test_03_temporal_mobility_curves(self):
        """Verify 24-hour diurnal curves and weekend elasticity metrics."""
        diurnal_csv = os.path.join(REPORTS_DIR, "hourly_diurnal_curves.csv")
        elasticity_csv = os.path.join(REPORTS_DIR, "sensor_weekend_elasticity.csv")

        self.assertTrue(os.path.exists(diurnal_csv), "hourly_diurnal_curves.csv must exist")
        self.assertTrue(os.path.exists(elasticity_csv), "sensor_weekend_elasticity.csv must exist")

        df_diurnal = pd.read_csv(diurnal_csv)
        self.assertEqual(len(df_diurnal), 24)
        self.assertIn("mean_footfall", df_diurnal.columns)
        self.assertIn("total_volume", df_diurnal.columns)

        df_elasticity = pd.read_csv(elasticity_csv)
        self.assertIn("weekend_ratio", df_elasticity.columns)
        self.assertIn("retail_mobility_classification", df_elasticity.columns)
        self.assertTrue((df_elasticity['weekend_ratio'] > 0).all())

    def test_04_store_viability_index_metrics(self):
        """Verify SVI algorithm produces valid 0-100 scores and consistent ranking."""
        svi_csv = os.path.join(REPORTS_DIR, "store_viability_rankings.csv")
        summary_json = os.path.join(REPORTS_DIR, "store_viability_summary.json")

        self.assertTrue(os.path.exists(svi_csv), "store_viability_rankings.csv must exist")
        self.assertTrue(os.path.exists(summary_json), "store_viability_summary.json must exist")

        df_svi = pd.read_csv(svi_csv)
        self.assertIn("store_viability_index", df_svi.columns)
        self.assertIn("viability_tier", df_svi.columns)
        self.assertIn("rank", df_svi.columns)

        self.assertTrue((df_svi['store_viability_index'] >= 0).all())
        self.assertTrue((df_svi['store_viability_index'] <= 100).all())

        for sub_col in ['score_volume', 'score_stability', 'score_weekend_surge', 'score_precinct_synergy']:
            self.assertTrue((df_svi[sub_col] >= 0).all(), f"{sub_col} has negative values")
            self.assertTrue((df_svi[sub_col] <= 100).all(), f"{sub_col} exceeds 100")

        self.assertEqual(df_svi['rank'].min(), 1)

    def test_05_pedestrian_catchment_isochrones(self):
        """Verify pedestrian isochrone radii and spatial gravity calculation."""
        catchment_csv = os.path.join(REPORTS_DIR, "pedestrian_catchment_radii.csv")
        gravity_json = os.path.join(REPORTS_DIR, "catchment_gravity_metrics.json")

        self.assertTrue(os.path.exists(catchment_csv), "pedestrian_catchment_radii.csv must exist")
        self.assertTrue(os.path.exists(gravity_json), "catchment_gravity_metrics.json must exist")

        df_catchment = pd.read_csv(catchment_csv)
        self.assertIn("effective_capture_potential", df_catchment.columns)
        self.assertIn("spatial_gravity_accessibility", df_catchment.columns)
        self.assertTrue((df_catchment['effective_capture_potential'] >= 0).all())

    def test_06_store_cannibalization_risk(self):
        """Verify store cannibalization indices and pairwise separation distance."""
        cannibal_csv = os.path.join(REPORTS_DIR, "store_cannibalization_risk.csv")
        summary_json = os.path.join(REPORTS_DIR, "cannibalization_summary.json")

        self.assertTrue(os.path.exists(cannibal_csv), "store_cannibalization_risk.csv must exist")
        self.assertTrue(os.path.exists(summary_json), "cannibalization_summary.json must exist")

        df_cannibal = pd.read_csv(cannibal_csv)
        self.assertIn("cannibalization_risk_index", df_cannibal.columns)
        self.assertIn("distance_meters", df_cannibal.columns)
        self.assertTrue((df_cannibal['cannibalization_risk_index'] >= 0).all())
        self.assertTrue((df_cannibal['cannibalization_risk_index'] <= 100).all())

    def test_07_interactive_map_and_tenant_recommendations(self):
        """Verify HTML map existence and tenant recommendation allocations."""
        map_html = os.path.join(REPORTS_DIR, "geopulse_interactive_catchment_map.html")
        rec_csv = os.path.join(REPORTS_DIR, "tenant_site_recommendations.csv")

        self.assertTrue(os.path.exists(map_html), "geopulse_interactive_catchment_map.html must exist")
        self.assertGreater(os.path.getsize(map_html), 10000, "Map HTML must be populated")

        self.assertTrue(os.path.exists(rec_csv), "tenant_site_recommendations.csv must exist")
        df_rec = pd.read_csv(rec_csv)
        self.assertIn("primary_recommended_tenant", df_rec.columns)
        self.assertIn("strategic_rationale", df_rec.columns)
        self.assertEqual(df_rec['primary_recommended_tenant'].isnull().sum(), 0)

    def test_08_catchment_monetization_metrics(self):
        """Verify turnover revenue estimates and sustainable rent metrics."""
        mon_csv = os.path.join(REPORTS_DIR, "catchment_monetization_estimates.csv")
        mon_json = os.path.join(REPORTS_DIR, "monetization_summary.json")

        self.assertTrue(os.path.exists(mon_csv), "catchment_monetization_estimates.csv must exist")
        self.assertTrue(os.path.exists(mon_json), "monetization_summary.json must exist")

        df_mon = pd.read_csv(mon_csv)
        self.assertIn("estimated_annual_turnover_aud", df_mon.columns)
        self.assertIn("sustainable_annual_rent_aud", df_mon.columns)
        self.assertIn("rent_per_sqm_annual_aud", df_mon.columns)
        self.assertTrue((df_mon['estimated_annual_turnover_aud'] > 0).all())

    def test_09_scenario_simulation_integrity(self):
        """Verify urban stress test scenarios and catchment resilience scores."""
        sim_csv = os.path.join(REPORTS_DIR, "catchment_scenario_simulation.csv")
        sim_json = os.path.join(REPORTS_DIR, "scenario_stress_test_summary.json")

        self.assertTrue(os.path.exists(sim_csv), "catchment_scenario_simulation.csv must exist")
        self.assertTrue(os.path.exists(sim_json), "scenario_stress_test_summary.json must exist")

        df_sim = pd.read_csv(sim_csv)
        self.assertIn("catchment_resilience_score", df_sim.columns)
        self.assertIn("resilience_tier", df_sim.columns)
        self.assertTrue((df_sim['catchment_resilience_score'] >= 0).all())
        self.assertTrue((df_sim['catchment_resilience_score'] <= 100).all())

    def test_10_executive_report_manifest(self):
        """Verify executive markdown report and json manifest file."""
        report_md = os.path.join(REPORTS_DIR, "MEMBER3_EXECUTIVE_CATCHMENT_REPORT.md")
        manifest_json = os.path.join(REPORTS_DIR, "executive_metrics_manifest.json")

        self.assertTrue(os.path.exists(report_md), "Executive markdown report must exist")
        self.assertTrue(os.path.exists(manifest_json), "Executive manifest JSON must exist")
        self.assertGreater(os.path.getsize(report_md), 1000, "Executive report must contain substantial content")

        with open(manifest_json, "r", encoding="utf-8") as f:
            manifest = json.load(f)
        self.assertIn("total_sensors", manifest)
        self.assertIn("total_network_turnover_aud", manifest)
        self.assertIn("pipeline_artifacts", manifest)

    def test_11_spatial_autocorrelation_lisa(self):
        """Verify Moran's I and LISA spatial cluster distribution."""
        lisa_csv = os.path.join(REPORTS_DIR, "spatial_autocorrelation_lisa.csv")
        moran_json = os.path.join(REPORTS_DIR, "morans_i_summary.json")

        self.assertTrue(os.path.exists(lisa_csv), "spatial_autocorrelation_lisa.csv must exist")
        self.assertTrue(os.path.exists(moran_json), "morans_i_summary.json must exist")

        df_lisa = pd.read_csv(lisa_csv)
        self.assertIn("local_morans_i", df_lisa.columns)
        self.assertIn("lisa_cluster", df_lisa.columns)
        self.assertEqual(df_lisa['lisa_cluster'].isnull().sum(), 0)

        with open(moran_json, "r", encoding="utf-8") as f:
            summary = json.load(f)
        self.assertIn("global_morans_i", summary)
        self.assertGreater(summary['global_morans_i'], 0.0, "Global Moran's I should indicate positive spatial clustering")

    def test_12_anomaly_detection_metrics(self):
        """Verify footfall anomaly mining and z-score calculations."""
        anom_csv = os.path.join(REPORTS_DIR, "footfall_anomalies_detected.csv")
        anom_json = os.path.join(REPORTS_DIR, "anomaly_detection_summary.json")

        self.assertTrue(os.path.exists(anom_csv), "footfall_anomalies_detected.csv must exist")
        self.assertTrue(os.path.exists(anom_json), "anomaly_detection_summary.json must exist")

        df_anom = pd.read_csv(anom_csv)
        self.assertIn("z_score", df_anom.columns)
        self.assertIn("anomaly_type", df_anom.columns)
        self.assertGreaterEqual(len(df_anom), 50, "Should detect substantial anomalies across historical series")

    def test_13_master_retail_site_scorecard(self):
        """Verify unified master retail site selection scorecard."""
        scorecard_csv = os.path.join(REPORTS_DIR, "master_retail_site_scorecard.csv")
        scorecard_json = os.path.join(REPORTS_DIR, "scorecard_summary.json")

        self.assertTrue(os.path.exists(scorecard_csv), "master_retail_site_scorecard.csv must exist")
        self.assertTrue(os.path.exists(scorecard_json), "scorecard_summary.json must exist")

        df_sc = pd.read_csv(scorecard_csv)
        self.assertIn("executive_decision", df_sc.columns)
        self.assertIn("max_cannibalization_risk", df_sc.columns)
        self.assertIn("estimated_annual_turnover_aud", df_sc.columns)
        self.assertEqual(df_sc['executive_decision'].isnull().sum(), 0)

    def test_14_huff_gravity_model(self):
        """Verify Huff gravity market share probabilities."""
        huff_csv = os.path.join(REPORTS_DIR, "huff_market_share_probabilities.csv")
        huff_json = os.path.join(REPORTS_DIR, "huff_model_summary.json")

        self.assertTrue(os.path.exists(huff_csv), "huff_market_share_probabilities.csv must exist")
        self.assertTrue(os.path.exists(huff_json), "huff_model_summary.json must exist")

        df_huff = pd.read_csv(huff_csv)
        self.assertIn("dominant_capture_probability", df_huff.columns)
        self.assertTrue((df_huff['dominant_capture_probability'] >= 0.0).all())
        self.assertTrue((df_huff['dominant_capture_probability'] <= 1.0).all())

    def test_15_day_night_activation_profiler(self):
        """Verify 24/7 activation archetypes and day-to-night ratios."""
        day_night_csv = os.path.join(REPORTS_DIR, "day_night_mobility_profiles.csv")
        day_night_json = os.path.join(REPORTS_DIR, "day_night_summary.json")

        self.assertTrue(os.path.exists(day_night_csv), "day_night_mobility_profiles.csv must exist")
        self.assertTrue(os.path.exists(day_night_json), "day_night_summary.json must exist")

        df_dn = pd.read_csv(day_night_csv)
        self.assertIn("day_to_night_ratio", df_dn.columns)
        self.assertIn("late_night_vitality_index", df_dn.columns)
        self.assertIn("activation_archetype", df_dn.columns)
        self.assertTrue((df_dn['day_to_night_ratio'] > 0).all())

    def test_16_corridor_velocity_analysis(self):
        """Verify corridor velocity classification and dwell potential indices."""
        corridor_csv = os.path.join(REPORTS_DIR, "corridor_pedestrian_velocity.csv")
        corridor_json = os.path.join(REPORTS_DIR, "corridor_flow_summary.json")

        self.assertTrue(os.path.exists(corridor_csv), "corridor_pedestrian_velocity.csv must exist")
        self.assertTrue(os.path.exists(corridor_json), "corridor_flow_summary.json must exist")

        df_corr = pd.read_csv(corridor_csv)
        self.assertIn("primary_corridor", df_corr.columns)
        self.assertIn("dwell_potential_index", df_corr.columns)
        self.assertIn("corridor_velocity_classification", df_corr.columns)
        self.assertTrue((df_corr['dwell_potential_index'] >= 0.0).all())

    def test_17_store_expansion_optimizer(self):
        """Verify greedy store expansion portfolio solver with spatial exclusion."""
        expansion_csv = os.path.join(REPORTS_DIR, "store_expansion_portfolios.csv")
        expansion_json = os.path.join(REPORTS_DIR, "expansion_optimizer_summary.json")

        self.assertTrue(os.path.exists(expansion_csv), "store_expansion_portfolios.csv must exist")
        self.assertTrue(os.path.exists(expansion_json), "expansion_optimizer_summary.json must exist")

        df_exp = pd.read_csv(expansion_csv)
        self.assertIn("portfolio_plan", df_exp.columns)
        self.assertIn("sensor_name", df_exp.columns)
        self.assertIn("store_sequence_rank", df_exp.columns)
        self.assertEqual(len(df_exp['portfolio_plan'].unique()), 3, "Must solve 3 distinct portfolio rollout plans")

    def test_18_rent_sensitivity_model(self):
        """Verify rent sensitivity simulation, OCR stress ratios, and break-even footfall."""
        rent_csv = os.path.join(REPORTS_DIR, "rent_sensitivity_simulation.csv")
        rent_json = os.path.join(REPORTS_DIR, "rent_elasticity_summary.json")

        self.assertTrue(os.path.exists(rent_csv), "rent_sensitivity_simulation.csv must exist")
        self.assertTrue(os.path.exists(rent_json), "rent_elasticity_summary.json must exist")

        df_rent = pd.read_csv(rent_csv)
        self.assertIn("break_even_hourly_footfall", df_rent.columns)
        self.assertIn("ocr_at_minus_30pct_footfall", df_rent.columns)
        self.assertIn("recommended_lease_structure", df_rent.columns)
        self.assertTrue((df_rent['break_even_hourly_footfall'] >= 0.0).all())

    def test_19_precinct_benchmark_engine(self):
        """Verify cross-precinct comparative benchmarks and landlord pricing power index."""
        bench_csv = os.path.join(REPORTS_DIR, "precinct_comparative_benchmark.csv")
        bench_json = os.path.join(REPORTS_DIR, "precinct_benchmark_summary.json")

        self.assertTrue(os.path.exists(bench_csv), "precinct_comparative_benchmark.csv must exist")
        self.assertTrue(os.path.exists(bench_json), "precinct_benchmark_summary.json must exist")

        df_bench = pd.read_csv(bench_csv)
        self.assertIn("landlord_pricing_power_index", df_bench.columns)
        self.assertIn("pricing_power_tier", df_bench.columns)
        self.assertIn("commercial_role", df_bench.columns)
        self.assertEqual(len(df_bench), 6, "Must benchmark all 6 commercial precincts")
        self.assertTrue((df_bench['landlord_pricing_power_index'] >= 0.0).all())
        self.assertTrue((df_bench['landlord_pricing_power_index'] <= 100.0).all())

    def test_20_cross_shopping_affinity(self):
        """Verify retail category cross-shopping matrix and tenant diversity entropy."""
        affinity_csv = os.path.join(REPORTS_DIR, "cross_shopping_affinity_matrix.csv")
        synergy_json = os.path.join(REPORTS_DIR, "tenant_synergy_summary.json")

        self.assertTrue(os.path.exists(affinity_csv), "cross_shopping_affinity_matrix.csv must exist")
        self.assertTrue(os.path.exists(synergy_json), "tenant_synergy_summary.json must exist")

        df_aff = pd.read_csv(affinity_csv)
        self.assertIn("origin_category", df_aff.columns)
        self.assertIn("destination_category", df_aff.columns)
        self.assertIn("bidirectional_synergy_score", df_aff.columns)
        self.assertIn("chaining_lift_factor", df_aff.columns)
        self.assertEqual(len(df_aff), 25, "Must compute 5x5 pairwise retail category matrix")
        self.assertTrue((df_aff['bidirectional_synergy_score'] >= 0.0).all())
        self.assertTrue((df_aff['chaining_lift_factor'] >= 1.0).all())

        with open(synergy_json, 'r') as f:
            data = json.load(f)
        self.assertIn("highest_synergy_pair", data)
        self.assertIn("precinct_tenant_diversity_profiles", data)

    def test_21_shift_staffing_optimizer(self):
        """Verify shift staffing FTE scheduling and deployment model classifications."""
        staffing_csv = os.path.join(REPORTS_DIR, "shift_staffing_recommendations.csv")
        staffing_json = os.path.join(REPORTS_DIR, "staffing_optimization_summary.json")

        self.assertTrue(os.path.exists(staffing_csv), "shift_staffing_recommendations.csv must exist")
        self.assertTrue(os.path.exists(staffing_json), "staffing_optimization_summary.json must exist")

        df_staff = pd.read_csv(staffing_csv)
        self.assertIn("morning_shift_fte", df_staff.columns)
        self.assertIn("peak_shift_fte", df_staff.columns)
        self.assertIn("total_daily_staff_hours", df_staff.columns)
        self.assertIn("staffing_deployment_model", df_staff.columns)
        self.assertEqual(len(df_staff), 58, "Must schedule all 58 active catchment sensors")
        self.assertTrue((df_staff['peak_shift_fte'] >= 1).all())
        self.assertTrue((df_staff['total_daily_staff_hours'] > 0).all())
        self.assertTrue((df_staff['labor_efficiency_score'] >= 0.0).all())
        self.assertTrue((df_staff['labor_efficiency_score'] <= 100.0).all())

        with open(staffing_json, 'r') as f:
            summary = json.load(f)
        self.assertEqual(summary["total_nodes_scheduled"], 58)
        self.assertIn("precinct_labor_benchmarks", summary)

    def test_22_catchment_saturation_profiler(self):
        """Verify spatial saturation index, proximate competitor count, and white-space scores."""
        sat_csv = os.path.join(REPORTS_DIR, "catchment_saturation_index.csv")
        sat_json = os.path.join(REPORTS_DIR, "white_space_opportunity_summary.json")

        self.assertTrue(os.path.exists(sat_csv), "catchment_saturation_index.csv must exist")
        self.assertTrue(os.path.exists(sat_json), "white_space_opportunity_summary.json must exist")

        df_sat = pd.read_csv(sat_csv)
        self.assertIn("proximate_competitors_350m", df_sat.columns)
        self.assertIn("white_space_opportunity_index", df_sat.columns)
        self.assertIn("market_saturation_tier", df_sat.columns)
        self.assertEqual(len(df_sat), 58, "Must profile all 58 active catchment sensors")
        self.assertTrue((df_sat['white_space_opportunity_index'] >= 0.0).all())
        self.assertTrue((df_sat['white_space_opportunity_index'] <= 100.0).all())
        self.assertTrue((df_sat['max_overlap_cri'] >= 0.0).all())

        with open(sat_json, 'r') as f:
            data = json.load(f)
        self.assertEqual(data["total_catchments_profiled"], 58)
        self.assertIn("top_white_space_opportunities", data)
        self.assertIn("most_saturated_nodes", data)

    def test_23_mid_review_dashboard_assets(self):
        """Verify unified dashboard loader, interactive HTML dashboard, Streamlit app, and review script."""
        from src.dashboard_data_loader import load_dashboard_bundle

        bundle = load_dashboard_bundle()
        sites_df = bundle["sites_df"]
        self.assertEqual(len(sites_df), 58, "Merged dashboard bundle must include all 58 sensors")
        for col in (
            "store_viability_index", "primary_recommended_tenant",
            "estimated_annual_turnover_aud", "weather_shock_turnover_aud",
            "peak_shift_fte", "white_space_opportunity_index",
        ):
            self.assertIn(col, sites_df.columns)

        dash_html = os.path.join(REPORTS_DIR, "geopulse_mid_review_dashboard.html")
        self.assertTrue(os.path.exists(dash_html), "geopulse_mid_review_dashboard.html must exist")
        with open(dash_html, "r", encoding="utf-8") as f:
            content = f.read()
        self.assertIn("Flinders La-Swanston St (West)", content)
        self.assertIn("Heavy Rain Weather Shock", content)

        self.assertTrue(os.path.exists(os.path.join(BASE_DIR, "app.py")), "Streamlit app.py must exist")
        self.assertTrue(
            os.path.exists(os.path.join(BASE_DIR, "docs", "MID_REVIEW_PRESENTATION_SCRIPT.md")),
            "MID_REVIEW_PRESENTATION_SCRIPT.md must exist",
        )

    def test_24_seasonal_retail_forecast(self):
        """Verify Q1-Q4 seasonal demand forecasts and swing amplitudes."""
        forecast_csv = os.path.join(REPORTS_DIR, "seasonal_demand_forecasts.csv")
        forecast_json = os.path.join(REPORTS_DIR, "seasonal_forecast_summary.json")

        self.assertTrue(os.path.exists(forecast_csv), "seasonal_demand_forecasts.csv must exist")
        self.assertTrue(os.path.exists(forecast_json), "seasonal_forecast_summary.json must exist")

        df_f = pd.read_csv(forecast_csv)
        self.assertEqual(len(df_f), 58)
        for col in ("q1_turnover_aud", "q2_turnover_aud", "q3_turnover_aud", "q4_turnover_aud", "peak_to_trough_swing_pct"):
            self.assertIn(col, df_f.columns)
            self.assertTrue((df_f[col] >= 0.0).all())

        with open(forecast_json, "r", encoding="utf-8") as f:
            summary = json.load(f)
        self.assertEqual(summary["total_sites_forecasted"], 58)
        self.assertIn("quarterly_citywide_gmv_aud", summary)

    def test_25_omnichannel_fulfillment_router(self):
        """Verify omnichannel BOPIS lockers and dark-store micro-fulfillment scoring."""
        omni_csv = os.path.join(REPORTS_DIR, "omnichannel_fulfillment_nodes.csv")
        omni_json = os.path.join(REPORTS_DIR, "omnichannel_network_summary.json")

        self.assertTrue(os.path.exists(omni_csv), "omnichannel_fulfillment_nodes.csv must exist")
        self.assertTrue(os.path.exists(omni_json), "omnichannel_network_summary.json must exist")

        df_o = pd.read_csv(omni_csv)
        self.assertEqual(len(df_o), 58)
        for col in ("bopis_suitability_score", "dark_store_suitability_score", "omnichannel_fulfillment_role"):
            self.assertIn(col, df_o.columns)
        self.assertTrue((df_o["bopis_suitability_score"].between(0.0, 100.0)).all())
        self.assertTrue((df_o["dark_store_suitability_score"].between(0.0, 100.0)).all())

        with open(omni_json, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(data["total_nodes_classified"], 58)
        self.assertIn("top_5_bopis_commuter_hubs", data)

    def test_26_lease_roi_payback_calculator(self):
        """Verify CapEx fit-out modeling, EBITDA margins, and 5-year lease payback."""
        roi_csv = os.path.join(REPORTS_DIR, "store_roi_payback_analysis.csv")
        roi_json = os.path.join(REPORTS_DIR, "investment_payback_summary.json")

        self.assertTrue(os.path.exists(roi_csv), "store_roi_payback_analysis.csv must exist")
        self.assertTrue(os.path.exists(roi_json), "investment_payback_summary.json must exist")

        df_r = pd.read_csv(roi_csv)
        self.assertEqual(len(df_r), 58)
        for col in ("fitout_capex_aud", "estimated_annual_ebitda_aud", "payback_period_months", "five_year_lease_npv_aud", "investment_rating"):
            self.assertIn(col, df_r.columns)
        self.assertTrue((df_r["fitout_capex_aud"] > 0).all())
        self.assertTrue((df_r["payback_period_months"] > 0).all())

        with open(roi_json, "r", encoding="utf-8") as f:
            summary = json.load(f)
        self.assertEqual(summary["total_sites_evaluated"], 58)
        self.assertGreater(summary["profitable_sites_count"], 0)

    def test_27_pipeline_audit_validator(self):
        """Verify end-to-end pipeline deliverables inventory and cross-report reconciliation."""
        inv_csv = os.path.join(REPORTS_DIR, "analytical_deliverables_inventory.csv")
        audit_json = os.path.join(REPORTS_DIR, "pipeline_integrity_audit.json")

        self.assertTrue(os.path.exists(inv_csv), "analytical_deliverables_inventory.csv must exist")
        self.assertTrue(os.path.exists(audit_json), "pipeline_integrity_audit.json must exist")

        df_inv = pd.read_csv(inv_csv)
        self.assertGreaterEqual(len(df_inv), 13)
        self.assertTrue((df_inv["audit_status"] == "PASS").all(), "All audited analytical tables must PASS")

        with open(audit_json, "r", encoding="utf-8") as f:
            audit = json.load(f)
        self.assertEqual(audit["overall_pipeline_status"], "PASS")
        self.assertTrue(audit["cross_report_gmv_reconciliation_aud"]["reconciled"])

    def test_28_final_documentation_completeness(self):
        """Verify final Week 4 executive summary, analytics guide, and dossier artifacts."""
        final_doc = os.path.join(BASE_DIR, "docs", "WEEK4_FINAL_EXECUTIVE_SUMMARY.md")
        guide_doc = os.path.join(BASE_DIR, "docs", "MEMBER3_RETAIL_MOBILITY_ANALYTICS_GUIDE.md")
        dossier_doc = os.path.join(BASE_DIR, "docs", "WEEK2_MID_TERM_EXECUTIVE_DOSSIER.md")

        for doc_path in (final_doc, guide_doc, dossier_doc):
            self.assertTrue(os.path.exists(doc_path), f"Missing required documentation: {doc_path}")

        with open(final_doc, "r", encoding="utf-8") as f:
            final_txt = f.read()
        self.assertIn("151,851,314", final_txt)
        self.assertIn("28/28", final_txt)

    def test_29_digital_signage_ooh_pricing(self):
        """Verify DOOH billboard impressions, effective CPM, and annual media valuation."""
        dooh_csv = os.path.join(REPORTS_DIR, "dooh_signage_valuation.csv")
        dooh_json = os.path.join(REPORTS_DIR, "dooh_advertising_summary.json")

        self.assertTrue(os.path.exists(dooh_csv), "dooh_signage_valuation.csv must exist")
        self.assertTrue(os.path.exists(dooh_json), "dooh_advertising_summary.json must exist")

        df_d = pd.read_csv(dooh_csv)
        self.assertEqual(len(df_d), 58)
        for col in ("daily_viewable_impressions", "effective_cpm_aud", "estimated_annual_media_value_aud"):
            self.assertIn(col, df_d.columns)
            self.assertTrue((df_d[col] > 0).all())

        with open(dooh_json, "r", encoding="utf-8") as f:
            summary = json.load(f)
        self.assertEqual(summary["total_media_locations"], 58)
        self.assertIn("top_5_media_billboard_sites", summary)

    def test_30_pedestrian_congestion_safety(self):
        """Verify congestion pressure index, burst ratio, and crowd tiers."""
        cong_csv = os.path.join(REPORTS_DIR, "pedestrian_congestion_risk.csv")
        safe_json = os.path.join(REPORTS_DIR, "crowd_safety_summary.json")

        self.assertTrue(os.path.exists(cong_csv), "pedestrian_congestion_risk.csv must exist")
        self.assertTrue(os.path.exists(safe_json), "crowd_safety_summary.json must exist")

        df_c = pd.read_csv(cong_csv)
        self.assertEqual(len(df_c), 58)
        for col in ("peak_burst_ratio", "congestion_pressure_score", "crowd_management_tier"):
            self.assertIn(col, df_c.columns)
        self.assertTrue(df_c["congestion_pressure_score"].between(0.0, 100.0).all())
        self.assertTrue((df_c["peak_burst_ratio"] >= 1.0).all())

        with open(safe_json, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(data["total_corridors_audited"], 58)
        self.assertIn("top_5_bottleneck_corridors", data)

    def test_31_sustainability_esg_retail_index(self):
        """Verify ESG sustainable location scoring and public transit feeder ratios."""
        esg_csv = os.path.join(REPORTS_DIR, "esg_sustainable_location_scores.csv")
        esg_json = os.path.join(REPORTS_DIR, "sustainability_esg_summary.json")

        self.assertTrue(os.path.exists(esg_csv), "esg_sustainable_location_scores.csv must exist")
        self.assertTrue(os.path.exists(esg_json), "sustainability_esg_summary.json must exist")

        df_e = pd.read_csv(esg_csv)
        self.assertEqual(len(df_e), 58)
        for col in ("public_transit_feeder_pct", "esg_retail_location_score", "esg_certification_tier"):
            self.assertIn(col, df_e.columns)
        self.assertTrue(df_e["esg_retail_location_score"].between(0.0, 100.0).all())

        with open(esg_json, "r", encoding="utf-8") as f:
            summary = json.load(f)
        self.assertEqual(summary["total_locations_scored"], 58)
        self.assertIn("top_5_esg_sustainable_hubs", summary)

    def test_32_integrated_analytics_and_app(self):
        """Verify unified bundle includes seasonal, omnichannel, ROI, DOOH, safety, and ESG columns."""
        from src.dashboard_data_loader import load_dashboard_bundle

        bundle = load_dashboard_bundle()
        sites_df = bundle["sites_df"]
        self.assertEqual(len(sites_df), 58)
        for col in (
            "seasonal_projected_annual_aud",
            "omnichannel_fulfillment_role",
            "five_year_lease_npv_aud",
            "estimated_annual_media_value_aud",
            "congestion_pressure_score",
            "esg_retail_location_score",
        ):
            self.assertIn(col, sites_df.columns)
        for key in ("seasonal", "omnichannel", "roi", "dooh", "safety", "esg"):
            self.assertIn(key, bundle["summaries"])

    def test_33_extended_suite_integrity(self):
        """Verify refreshed pipeline audit validates all 16 site-level tables cleanly."""
        inv_csv = os.path.join(REPORTS_DIR, "analytical_deliverables_inventory.csv")
        audit_json = os.path.join(REPORTS_DIR, "pipeline_integrity_audit.json")
        df_inv = pd.read_csv(inv_csv)
        self.assertGreaterEqual(len(df_inv), 16)
        self.assertTrue((df_inv["audit_status"] == "PASS").all())
        with open(audit_json, "r", encoding="utf-8") as f:
            audit = json.load(f)
        self.assertGreaterEqual(audit["site_level_tables_passed"], 16)
        self.assertEqual(audit["overall_pipeline_status"], "PASS")

    def _assert_site_report(self, csv_name, json_name, score_col, min_val=0.0, max_val=100.0, json_key=None):
        """Assert standard 58-sensor CSV/JSON deliverable invariants and score bounds."""
        csv_path = os.path.join(REPORTS_DIR, csv_name)
        json_path = os.path.join(REPORTS_DIR, json_name)
        self.assertTrue(os.path.exists(csv_path), f"Missing {csv_name}")
        self.assertTrue(os.path.exists(json_path), f"Missing {json_name}")

        df = pd.read_csv(csv_path)
        self.assertEqual(len(df), 58)
        self.assertEqual(df["sensor_id"].nunique(), 58)
        self.assertIn(score_col, df.columns)
        self.assertEqual(int(df[[score_col, "sensor_id"]].isna().sum().sum()), 0)
        self.assertTrue(df[score_col].between(min_val, max_val).all())

        with open(json_path, "r", encoding="utf-8") as f:
            summary = json.load(f)
        if json_key:
            self.assertIn(json_key, summary)
        return df, summary

    def test_34_shared_mobility_report_helpers(self):
        """Verify shared clamping, safe division, normalization, and threshold tiering helpers."""
        from src.mobility_report_helpers import (
            classify_tier,
            clamp_score,
            load_merged_sensor_frame,
            normalize_min_max,
            safe_ratio,
        )

        self.assertEqual(clamp_score(120.4), 100.0)
        self.assertEqual(clamp_score(-5.2), 0.0)
        self.assertEqual(safe_ratio(10, 0, default=1.5), 1.5)
        self.assertEqual(classify_tier(75.0, [(70.0, "High"), (40.0, "Mid")], "Low"), "High")
        self.assertEqual(classify_tier(20.0, [(70.0, "High"), (40.0, "Mid")], "Low"), "Low")
        scaled = normalize_min_max(pd.Series([10.0, 20.0, 30.0]))
        self.assertEqual(list(scaled), [0.0, 50.0, 100.0])
        merged = load_merged_sensor_frame([
            ("store_viability_rankings.csv", ["sensor_id", "store_viability_index"]),
            ("esg_sustainable_location_scores.csv", ["sensor_id", "esg_retail_location_score"]),
        ])
        self.assertEqual(len(merged), 58)

    def test_35_tourist_vs_local_cohorts(self):
        """Verify tourist vs local commuter segmentation and share bounds."""
        df, _ = self._assert_site_report(
            "tourist_local_cohort_profiles.csv",
            "tourist_local_cohort_summary.json",
            "tourist_leisure_index",
            json_key="cohort_distribution",
        )
        self.assertTrue(df["local_commuter_share_pct"].between(12.0, 88.0).all())

    def test_36_popup_kiosk_suitability(self):
        """Verify pop-up kiosk suitability ranking across 58 corridors."""
        df, _ = self._assert_site_report(
            "popup_kiosk_suitability.csv",
            "popup_kiosk_summary.json",
            "popup_kiosk_suitability_score",
            json_key="top_kiosk_site",
        )
        self.assertTrue((df["avg_hourly_footfall"] > 0).all())

    def test_37_night_economy_hospitality(self):
        """Verify night economy hospitality index and evening revenue yields."""
        df, summary = self._assert_site_report(
            "night_economy_hospitality_scores.csv",
            "night_economy_summary.json",
            "night_economy_hospitality_index",
            json_key="total_projected_evening_revenue_aud",
        )
        self.assertGreater(summary["total_projected_evening_revenue_aud"], 0.0)
        self.assertTrue((df["projected_evening_revenue_aud"] > 0).all())

    def test_38_ev_micromobility_hub_siting(self):
        """Verify EV/e-bike micromobility hub scores and dock bay sizing."""
        df, summary = self._assert_site_report(
            "ev_micromobility_hub_scores.csv",
            "ev_micromobility_summary.json",
            "ev_micromobility_hub_score",
            json_key="total_recommended_dock_bays",
        )
        self.assertTrue(df["recommended_dock_bays"].between(4, 20).all())
        self.assertGreater(summary["total_recommended_dock_bays"], 232)

    def test_39_click_collect_locker_optimizer(self):
        """Verify smart parcel locker scoring and daily parcel handover volumes."""
        df, _ = self._assert_site_report(
            "click_collect_locker_plan.csv",
            "click_collect_locker_summary.json",
            "locker_deployment_score",
            json_key="total_projected_daily_parcels",
        )
        self.assertTrue((df["projected_daily_parcel_handovers"] >= 25).all())

    def test_40_rent_negotiation_leverage(self):
        """Verify lease rent negotiation leverage index and rent ratios."""
        df, _ = self._assert_site_report(
            "rent_negotiation_leverage.csv",
            "rent_negotiation_summary.json",
            "tenant_negotiation_leverage_index",
            json_key="highest_tenant_leverage_site",
        )
        self.assertTrue((df["sustainable_rent_to_gmv_ratio"] > 0).all())

    def test_41_dwell_monetization_matrix(self):
        """Verify corridor dwell capture efficiency and revenue per 1k pedestrians."""
        df, _ = self._assert_site_report(
            "dwell_monetization_matrix.csv",
            "dwell_monetization_summary.json",
            "dwell_capture_efficiency_score",
            json_key="mean_revenue_per_1k_pedestrians_aud",
        )
        self.assertTrue((df["revenue_per_1k_pedestrians_aud"] > 0).all())

    def test_42_weather_contingency_retail_plan(self):
        """Verify wet-weather footfall retention ratios and contingency playbooks."""
        df, _ = self._assert_site_report(
            "weather_contingency_retail_plan.csv",
            "weather_contingency_summary.json",
            "weather_contingency_resilience_score",
            json_key="mean_wet_day_retention_pct",
        )
        self.assertTrue((df["wet_day_footfall_retention_pct"] > 0).all())

    def test_43_anchor_tenant_spillover(self):
        """Verify LISA halo spillover indices and projected daily halo pedestrians."""
        df, _ = self._assert_site_report(
            "anchor_spillover_estimates.csv",
            "anchor_spillover_summary.json",
            "anchor_halo_spillover_index",
            json_key="total_projected_daily_halo_pedestrians",
        )
        self.assertTrue((df["projected_daily_halo_pedestrians"] >= 0).all())

    def test_44_crowd_security_patrol_roster(self):
        """Verify patrol urgency scoring and allocated concierge hours."""
        df, summary = self._assert_site_report(
            "crowd_security_patrol_roster.csv",
            "crowd_security_summary.json",
            "patrol_urgency_index",
            json_key="total_daily_patrol_hours",
        )
        self.assertTrue(df["recommended_daily_patrol_hours"].between(4.0, 28.0).all())
        self.assertGreater(summary["total_daily_patrol_hours"], 230.0)

    def test_45_retail_lease_renewal_risk(self):
        """Verify multi-year lease renewal downside risk scores across 58 locations."""
        self._assert_site_report(
            "lease_renewal_risk_scores.csv",
            "lease_renewal_risk_summary.json",
            "lease_renewal_risk_score",
            json_key="highest_risk_site",
        )

    def test_46_franchise_territory_bundles(self):
        """Verify multi-unit franchise bundle fit scores and annual turnover inclusion."""
        df, _ = self._assert_site_report(
            "franchise_territory_bundles.csv",
            "franchise_territory_summary.json",
            "franchise_bundle_fit_score",
            json_key="bundle_counts",
        )
        self.assertTrue((df["estimated_annual_turnover_aud"] > 0).all())

    def test_47_smart_lighting_energy_schedule(self):
        """Verify storefront smart lighting dimming schedules and energy reduction bounds."""
        df, _ = self._assert_site_report(
            "smart_lighting_energy_schedule.csv",
            "smart_lighting_summary.json",
            "projected_energy_reduction_pct",
            min_val=8.0,
            max_val=48.0,
            json_key="mean_energy_reduction_pct",
        )
        self.assertTrue(df["illumination_roi_score"].between(0.0, 100.0).all())

    def test_48_retail_category_gap_detector(self):
        """Verify underserved retail category detection across 58 CBD precincts."""
        df, _ = self._assert_site_report(
            "retail_category_gaps.csv",
            "retail_category_gap_summary.json",
            "category_gap_opportunity_score",
            json_key="category_gap_breakdown",
        )
        self.assertGreaterEqual(df["priority_unmet_category"].nunique(), 2)

    def test_49_store_accessibility_inclusion(self):
        """Verify step-free walkway inclusion scores and accessibility grades."""
        self._assert_site_report(
            "accessibility_inclusion_audit.csv",
            "accessibility_inclusion_summary.json",
            "accessibility_inclusion_score",
            json_key="grade_distribution",
        )

    def test_50_executive_kpi_and_32_table_audit(self):
        """Verify executive composite KPI ranking, 32-table audit PASS, and 32 loader summaries."""
        from src.dashboard_data_loader import load_dashboard_bundle

        df, summary = self._assert_site_report(
            "executive_kpi_leaderboard.csv",
            "executive_kpi_summary.json",
            "executive_composite_kpi",
            json_key="top_1_location",
        )
        self.assertEqual(list(df["leaderboard_rank"]), list(range(1, 59)))
        self.assertGreater(summary["top_1_composite_kpi"], 50.0)

        df_inv = pd.read_csv(os.path.join(REPORTS_DIR, "analytical_deliverables_inventory.csv"))
        self.assertEqual(len(df_inv), 32)
        self.assertTrue((df_inv["audit_status"] == "PASS").all())

        bundle = load_dashboard_bundle()
        self.assertEqual(len(bundle["sites_df"]), 58)
        self.assertEqual(len(bundle["summaries"]), 32)

    def test_51_final_review_dashboard_artifact(self):
        """Verify standalone Final Review HTML dashboard builds cleanly with all 58 sites."""
        from src.generate_final_review_dashboard import build_final_review_dashboard

        html_path = build_final_review_dashboard()
        self.assertTrue(os.path.exists(html_path), "geopulse_final_review_dashboard.html must exist")
        with open(html_path, "r", encoding="utf-8") as f:
            content = f.read()
        self.assertGreater(len(content), 40000)
        self.assertNotIn("__PAYLOAD__", content)
        for marker in ("1. Overview", "2. Map &amp; Site Finder", "6. ESG, Future &amp; Proof", "Flinders La-Swanston St"):
            self.assertIn(marker, content)

if __name__ == '__main__':
    unittest.main()
