"""
GeoPulse: Hyper-Local Retail Mobility Analytics — Interactive Executive Command Center
Author: Amit Prajapati (Member 3 - Spatial Mobility & Retail Catchment Analyst)
Organization: Infotact Solutions (Batch-22.1 | Ref: ITS/DA/1838)
Run: streamlit run app.py
"""

import streamlit as st
import pandas as pd
from src.dashboard_data_loader import load_dashboard_bundle

st.set_page_config(
    page_title="GeoPulse | Retail Catchment Command Center",
    page_icon="📍",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data
def get_bundle():
    return load_dashboard_bundle()


def format_aud(val):
    val = float(val or 0.0)
    if val >= 1_000_000:
        return f"${val / 1_000_000:.2f}M"
    if val >= 1_000:
        return f"${val / 1_000:.1f}K"
    return f"${val:,.0f}"


def main():
    bundle = get_bundle()
    sites_df = bundle["sites_df"]
    hourly_df = bundle["hourly_df"]
    precinct_df = bundle["precinct_df"]
    cannibal_df = bundle["cannibalization_df"]
    portfolios_df = bundle["portfolios_df"]
    summaries = bundle["summaries"]

    # Sidebar Global Controls
    st.sidebar.title("📍 GeoPulse Filters")
    st.sidebar.caption("Member 3: Spatial Mobility & Retail Catchment Analytics")

    all_precincts = ["All 6 Precincts"] + sorted(sites_df["precinct_name"].unique().tolist())
    selected_precinct = st.sidebar.selectbox("Select Commercial Precinct", all_precincts)

    all_tiers = ["All Viability Tiers"] + sorted(sites_df["viability_tier"].unique().tolist())
    selected_tier = st.sidebar.selectbox("Filter by Store Tier", all_tiers)

    all_tenants = ["All Tenant Formats"] + sorted(sites_df["primary_recommended_tenant"].dropna().unique().tolist())
    selected_tenant = st.sidebar.selectbox("Filter by Best Tenant Match", all_tenants)

    search_query = st.sidebar.text_input("Search Street / Sensor Name", placeholder="e.g. Bourke, Flinders, Southbank")

    filtered_df = sites_df.copy()
    if selected_precinct != "All 6 Precincts":
        filtered_df = filtered_df[filtered_df["precinct_name"] == selected_precinct]
    if selected_tier != "All Viability Tiers":
        filtered_df = filtered_df[filtered_df["viability_tier"] == selected_tier]
    if selected_tenant != "All Tenant Formats":
        filtered_df = filtered_df[filtered_df["primary_recommended_tenant"] == selected_tenant]
    if search_query.strip():
        q = search_query.strip().lower()
        filtered_df = filtered_df[filtered_df["sensor_name"].str.lower().str.contains(q)]

    # Header
    st.title("GeoPulse: Hyper-Local Retail Mobility & Site Selection Dashboard")
    st.markdown(
        "**Analyst:** Amit Prajapati (Member 3) &nbsp;|&nbsp; "
        "**Dataset:** 151.85M Pedestrian Movements across Melbourne CBD &nbsp;|&nbsp; "
        "**Purpose:** Identify profitable store sites, avoid store overlap, and forecast sales risk"
    )

    # Top KPI Strip
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Active Locations", f"{len(filtered_df)} / 58")
    mean_svi = filtered_df["store_viability_index"].mean() if not filtered_df.empty else 0.0
    k2.metric("Average SVI Score", f"{mean_svi:.1f} / 100")
    total_turnover = filtered_df["estimated_annual_turnover_aud"].sum() if not filtered_df.empty else 0.0
    k3.metric("Est. Annual Turnover", format_aud(total_turnover))
    avg_traffic = filtered_df["avg_hourly_footfall"].mean() if not filtered_df.empty else 0.0
    k4.metric("Avg Hourly Traffic", f"{avg_traffic:,.0f} pax/hr")
    conflict_nodes = int((filtered_df["max_cannibalization_risk"] >= 65).sum()) if not filtered_df.empty else 0
    k5.metric("High Overlap Risk Sites", f"{conflict_nodes}")

    tab_overview, tab_map, tab_risk, tab_growth, tab_finance = st.tabs([
        "1. Overview & Footfall Rhythm",
        "2. Map & Store Inspector",
        "3. Shock Simulator & Cannibalization",
        "4. Store Expansion, Staffing & White-Space",
        "5. Finance, Seasonal, Omnichannel & ESG",
    ])

    with tab_overview:
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("24-Hour Pedestrian Traffic Pattern")
            chart_hourly = hourly_df.rename(columns={"time": "Hour of Day", "mean_footfall": "Avg Pedestrians / Hour"}).set_index("Hour of Day")
            st.line_chart(chart_hourly["Avg Pedestrians / Hour"])
            st.caption("Notice two major daily peaks: Lunch Rush (13:00 at ~1,399/hr) and Evening Rush (17:00 at ~1,430/hr).")

        with c2:
            st.subheader("Melbourne Precinct Leaderboard (Average SVI)")
            p_chart = precinct_df[["precinct_name", "mean_store_viability_index", "landlord_pricing_power_index"]].set_index("precinct_name")
            st.bar_chart(p_chart)
            st.caption("Central Retail Core leads on SVI (71.5), while Southbank has strong Landlord Pricing Power (80.7).")

        st.subheader("Top Locations in Current Selection")
        st.dataframe(
            filtered_df[[
                "rank", "sensor_name", "precinct_name", "store_viability_index",
                "avg_hourly_footfall", "primary_recommended_tenant",
                "estimated_annual_turnover_aud", "executive_decision",
            ]].head(15),
            hide_index=True,
        )

    with tab_map:
        m_left, m_right = st.columns([1.4, 1.0])
        with m_left:
            st.subheader("Melbourne CBD Street Sensor Map")
            if not filtered_df.empty:
                st.map(filtered_df[["latitude", "longitude"]].dropna())
            else:
                st.info("No sites match the selected filters.")

        with m_right:
            st.subheader("Single Site Deep-Dive Inspector")
            if not filtered_df.empty:
                picked_name = st.selectbox(
                    "Pick any street location to inspect:",
                    filtered_df["sensor_name"].tolist(),
                )
                row = filtered_df[filtered_df["sensor_name"] == picked_name].iloc[0]
                st.markdown(f"**Rank:** #{int(row['rank'])} &nbsp;|&nbsp; **Precinct:** {row['precinct_name']}")
                st.markdown(f"**Store Viability Index (SVI):** `{row['store_viability_index']:.2f} / 100` ({row['viability_tier']})")
                st.markdown(f"**Recommended Business Type:** `{row['primary_recommended_tenant']}`")
                st.markdown(f"**Estimated Annual Sales:** `{format_aud(row['estimated_annual_turnover_aud'])} AUD`")
                st.markdown(f"**Break-Even Footfall Needed:** `{row['break_even_hourly_footfall']:.0f} people/hr`")
                st.markdown(f"**Lease Advice:** {row['recommended_lease_structure']}")
                st.markdown(f"**Cannibalization Risk:** {row['cannibalization_alert']} (Score: `{row['max_cannibalization_risk']}`)")
                st.markdown(f"**White-Space Status:** {row['market_saturation_tier']} (WSOI: `{row['white_space_opportunity_index']}`)")
                st.markdown(f"**Staffing Need:** Peak `{int(row['peak_shift_fte'])} staff` (`{int(row['total_daily_staff_hours'])} hrs/day`)")
                st.success(f"Decision: {row['executive_decision']}")

    with tab_risk:
        st.subheader("What-If Urban Shock & Stress Simulator")
        scenario_choice = st.radio(
            "Select a citywide shock condition to simulate monthly turnover impact:",
            [
                "Normal Baseline",
                "Heavy Rain Weather Shock (-38% open waterfronts / +25% covered malls)",
                "Holiday / Festival Shopping Surge (+85% core retail lift)",
                "Public Transit Strike (-30% commuter hubs)",
            ],
            horizontal=True,
        )

        col_map = {
            "Normal Baseline": ("baseline_monthly_turnover_aud", None),
            "Heavy Rain Weather Shock (-38% open waterfronts / +25% covered malls)": ("weather_shock_turnover_aud", "weather_shock_delta_pct"),
            "Holiday / Festival Shopping Surge (+85% core retail lift)": ("holiday_surge_turnover_aud", "holiday_surge_delta_pct"),
            "Public Transit Strike (-30% commuter hubs)": ("transit_strike_turnover_aud", "transit_strike_delta_pct"),
        }
        sim_col, delta_col = col_map[scenario_choice]

        if not filtered_df.empty:
            base_m = filtered_df["baseline_monthly_turnover_aud"].sum()
            sim_m = filtered_df[sim_col].sum()
            pct_chg = ((sim_m - base_m) / base_m * 100.0) if base_m else 0.0
            s1, s2, s3 = st.columns(3)
            s1.metric("Baseline Monthly Sales", format_aud(base_m))
            s2.metric("Simulated Monthly Sales", format_aud(sim_m), f"{pct_chg:+.1f}%")
            s3.metric("All-Weather Resilient Sites", int(filtered_df["resilience_tier"].str.contains("High").sum()))

            cols = ["sensor_name", "precinct_name", "baseline_monthly_turnover_aud"]
            if sim_col != "baseline_monthly_turnover_aud":
                cols.append(sim_col)
            if delta_col:
                cols.append(delta_col)
            cols.append("resilience_tier")
            st.dataframe(filtered_df[cols].sort_values(by=sim_col, ascending=False).head(15), hide_index=True)

        st.subheader("Critical Sister-Store Cannibalization Warnings (<150m Separation)")
        st.dataframe(
            cannibal_df.sort_values(by="cannibalization_risk_index", ascending=False).head(10)[[
                "sensor_a_name", "sensor_b_name", "distance_meters",
                "cannibalization_risk_index", "risk_tier", "recommendation",
            ]],
            hide_index=True,
        )

    with tab_growth:
        st.subheader("Zero-Overlap Store Rollout Portfolios (3 / 5 / 8 Stores)")
        plan_names = sorted(portfolios_df["portfolio_plan"].unique().tolist())
        chosen_plan = st.selectbox("Choose Rollout Expansion Plan", plan_names)
        plan_df = portfolios_df[portfolios_df["portfolio_plan"] == chosen_plan]

        p1, p2, p3 = st.columns(3)
        p1.metric("Stores in Plan", len(plan_df))
        p2.metric("Combined Annual Sales", format_aud(plan_df["estimated_annual_turnover_aud"].sum()))
        p3.metric("Mean Portfolio SVI", f"{plan_df['store_viability_index'].mean():.1f}")
        st.dataframe(plan_df[[
            "store_sequence_rank", "sensor_name", "precinct_name",
            "store_viability_index", "avg_hourly_footfall", "estimated_annual_turnover_aud",
        ]], hide_index=True)

        g1, g2 = st.columns(2)
        with g1:
            st.subheader("Top Uncontested White-Space Areas")
            ws_rows = summaries.get("whitespace", {}).get("top_white_space_opportunities", [])
            st.dataframe(pd.DataFrame(ws_rows), hide_index=True)
        with g2:
            st.subheader("Daily Shift Staffing Schedules")
            st.dataframe(
                filtered_df[[
                    "sensor_name", "morning_shift_fte", "midday_shift_fte",
                    "evening_shift_fte", "late_night_shift_fte",
                    "total_daily_staff_hours", "staffing_deployment_model",
                ]].sort_values(by="total_daily_staff_hours", ascending=False).head(10),
                hide_index=True,
            )

    with tab_finance:
        st.subheader("Commercial Lease Payback, Seasonal Forecasting, Omnichannel & ESG Analytics")
        if not filtered_df.empty and "five_year_lease_npv_aud" in filtered_df.columns:
            f1, f2, f3, f4 = st.columns(4)
            f1.metric("Combined 5-Yr Lease NPV", format_aud(filtered_df["five_year_lease_npv_aud"].sum()))
            f2.metric("Q4 Peak Seasonal GMV", format_aud(filtered_df["q4_turnover_aud"].sum()))
            f3.metric("Annual DOOH Media Value", format_aud(filtered_df["estimated_annual_media_value_aud"].sum()))
            f4.metric("Mean ESG Walk-Transit Score", f"{filtered_df['esg_retail_location_score'].mean():.1f} / 100")

            fc1, fc2 = st.columns(2)
            with fc1:
                st.subheader("Top 5-Year Lease NPV & Payback Sites")
                st.dataframe(
                    filtered_df[[
                        "sensor_name", "primary_recommended_tenant", "fitout_capex_aud",
                        "payback_period_months", "five_year_lease_npv_aud", "investment_rating",
                    ]].sort_values(by="five_year_lease_npv_aud", ascending=False).head(10),
                    hide_index=True,
                )
            with fc2:
                st.subheader("Quarterly Seasonal Sales Projection (Q1-Q4)")
                q_totals = pd.DataFrame({
                    "Quarter": ["Q1", "Q2", "Q3", "Q4"],
                    "Projected Turnover (AUD)": [
                        filtered_df["q1_turnover_aud"].sum(),
                        filtered_df["q2_turnover_aud"].sum(),
                        filtered_df["q3_turnover_aud"].sum(),
                        filtered_df["q4_turnover_aud"].sum(),
                    ],
                }).set_index("Quarter")
                st.bar_chart(q_totals)

            fe1, fe2 = st.columns(2)
            with fe1:
                st.subheader("Omnichannel BOPIS & DOOH Signage Leaders")
                st.dataframe(
                    filtered_df[[
                        "sensor_name", "omnichannel_fulfillment_role",
                        "bopis_suitability_score", "estimated_annual_media_value_aud",
                    ]].sort_values(by="estimated_annual_media_value_aud", ascending=False).head(10),
                    hide_index=True,
                )
            with fe2:
                st.subheader("Crowd Bottleneck Safety & ESG Certification")
                st.dataframe(
                    filtered_df[[
                        "sensor_name", "congestion_pressure_score", "crowd_management_tier",
                        "esg_retail_location_score", "esg_certification_tier",
                    ]].sort_values(by="esg_retail_location_score", ascending=False).head(10),
                    hide_index=True,
                )


if __name__ == "__main__":
    main()
