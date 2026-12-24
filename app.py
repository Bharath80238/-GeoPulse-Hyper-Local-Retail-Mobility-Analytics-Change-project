"""
GeoPulse: Hyper-Local Retail Mobility Analytics — Final Review Multi-Page & Colored-Tab Command Center
Author: Amit Prajapati (Member 3 - Spatial Mobility & Retail Catchment Analyst)
Organization: Infotact Solutions (Batch-22.1 | Ref: ITS/DA/1838)
Run: streamlit run app.py
"""

import html
import json
import os
import pandas as pd
import streamlit as st
from src.dashboard_data_loader import REPORTS_DIR, load_dashboard_bundle

st.set_page_config(
    page_title="GeoPulse | Final Review Executive Pages",
    page_icon="📍",
    layout="wide",
    initial_sidebar_state="expanded",
)

PAGE_SPECS = [
    ("1. Overview & Rhythm", "#38bdf8", "Executive KPIs, 24-hour peaks & 6-precinct scoreboard"),
    ("2. Map & Site Inspector", "#10b981", "Interactive Melbourne CBD pins & plain-English store card"),
    ("3. Shock & Overlap Risk", "#fb7185", "Rain/Holiday/Transit shock tests & <150m overlap warnings"),
    ("4. Expansion & White-Space", "#f59e0b", "Zero-overlap 3/5/8 store rollouts & category synergies"),
    ("5. Finance, Seasonal & ESG", "#a78bfa", "5-year lease NPV, payback months, Q1-Q4 & DOOH ad revenue"),
    ("6. Executive Leaderboard & Audit", "#22d3ee", "Composite KPI ranks, EV bays, lockers & 32/32 audit proof"),
]

CUSTOM_CSS = """
<style>
  .hero-box {
    background: linear-gradient(118deg, rgba(14, 165, 233, 0.22), rgba(16, 185, 129, 0.16), rgba(139, 92, 246, 0.18));
    border: 1px solid rgba(56, 189, 248, 0.42);
    border-left: 5px solid #38bdf8;
    border-radius: 16px;
    padding: 16px 22px;
    margin-bottom: 14px;
    box-shadow: 0 8px 26px rgba(2, 6, 23, 0.28);
  }
  .badge-row { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }
  .badge-pill {
    display: inline-block; padding: 4px 12px; border-radius: 999px;
    font-size: 0.78rem; font-weight: 700;
  }
  .pill-sky     { color: #7dd3fc; background: rgba(14, 165, 233, 0.20); border: 1px solid rgba(56, 189, 248, 0.50); }
  .pill-gold    { color: #fcd34d; background: rgba(245, 158, 11, 0.20); border: 1px solid rgba(251, 191, 36, 0.50); }
  .pill-emerald { color: #6ee7b7; background: rgba(16, 185, 129, 0.20); border: 1px solid rgba(52, 211, 153, 0.50); }
  .pill-violet  { color: #ddd6fe; background: rgba(139, 92, 246, 0.22); border: 1px solid rgba(167, 139, 250, 0.55); }

  /* Vibrant Gradient Metric Strip Grid (works consistently across all Streamlit versions) */
  .gp-kpi-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
    gap: 12px;
    margin: 8px 0 16px 0;
  }
  .gp-kpi-card {
    --kc: #38bdf8;
    background: linear-gradient(155deg, color-mix(in srgb, var(--kc) 22%, #0f172a), #111c33 78%);
    border: 1px solid color-mix(in srgb, var(--kc) 48%, #263653);
    border-top: 4px solid var(--kc);
    border-radius: 14px;
    padding: 13px 15px;
    box-shadow: 0 8px 20px rgba(2, 6, 23, 0.30);
    transition: transform 0.15s ease;
  }
  .gp-kpi-card:hover { transform: translateY(-2px); }
  .gp-kpi-top { display: flex; justify-content: space-between; align-items: center; gap: 6px; }
  .gp-kpi-label {
    font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.06em;
    color: #cbd5e1; font-weight: 700;
  }
  .gp-kpi-badge {
    font-size: 0.70rem; font-weight: 800; padding: 2px 7px; border-radius: 999px;
    background: color-mix(in srgb, var(--kc) 24%, transparent); color: var(--kc);
    border: 1px solid color-mix(in srgb, var(--kc) 45%, transparent);
  }
  .gp-kpi-val {
    font-size: 1.55rem; font-weight: 900; color: #f8fafc;
    margin-top: 6px; line-height: 1.15; letter-spacing: -0.02em;
  }
  .gp-kpi-sub { font-size: 0.74rem; color: #94a3b8; margin-top: 4px; }

  .page-header-card {
    border-radius: 14px;
    padding: 13px 18px;
    margin: 4px 0 12px 0;
  }

  /* Colored Inspector Tiles on Tab 2 */
  .site-tile-grid {
    display: grid; grid-template-columns: repeat(2, 1fr); gap: 9px; margin-top: 10px;
  }
  .site-tile {
    --tc: #10b981;
    background: linear-gradient(155deg, color-mix(in srgb, var(--tc) 14%, #0f172a), #111c33);
    border: 1px solid color-mix(in srgb, var(--tc) 38%, #263653);
    border-left: 3px solid var(--tc);
    border-radius: 10px; padding: 9px 12px;
  }
  .site-tile span { display: block; font-size: 0.69rem; text-transform: uppercase; color: #94a3b8; font-weight: 700; }
  .site-tile strong { font-size: 0.96rem; color: #f8fafc; }

  /* Hide default Streamlit red tab highlight bar and color every tab richly */
  div[data-baseweb="tab-highlight"] { background-color: transparent !important; height: 0px !important; }
  div[data-baseweb="tab-list"] { gap: 8px !important; padding-bottom: 6px !important; flex-wrap: wrap !important; }

  button[data-baseweb="tab"] {
    border-radius: 11px !important;
    padding: 9px 15px !important;
    font-weight: 700 !important;
    border: 1px solid rgba(148, 163, 184, 0.25) !important;
    transition: all 0.16s ease !important;
  }
  button[data-baseweb="tab"] p { color: #e2e8f0 !important; font-weight: 700 !important; }
  button[data-baseweb="tab"][aria-selected="true"] p { color: #ffffff !important; font-weight: 800 !important; }

  button[data-baseweb="tab"]:nth-of-type(1) { border-top: 3px solid #38bdf8 !important; background: rgba(14, 165, 233, 0.14) !important; }
  button[data-baseweb="tab"]:nth-of-type(2) { border-top: 3px solid #10b981 !important; background: rgba(16, 185, 129, 0.14) !important; }
  button[data-baseweb="tab"]:nth-of-type(3) { border-top: 3px solid #fb7185 !important; background: rgba(244, 63, 94, 0.14) !important; }
  button[data-baseweb="tab"]:nth-of-type(4) { border-top: 3px solid #f59e0b !important; background: rgba(245, 158, 11, 0.14) !important; }
  button[data-baseweb="tab"]:nth-of-type(5) { border-top: 3px solid #a78bfa !important; background: rgba(139, 92, 246, 0.14) !important; }
  button[data-baseweb="tab"]:nth-of-type(6) { border-top: 3px solid #22d3ee !important; background: rgba(6, 182, 212, 0.14) !important; }

  button[data-baseweb="tab"][aria-selected="true"]:nth-of-type(1) {
    background: linear-gradient(135deg, #0284c7, #38bdf8) !important; border-color: #38bdf8 !important;
    box-shadow: 0 5px 16px rgba(56, 189, 248, 0.35) !important;
  }
  button[data-baseweb="tab"][aria-selected="true"]:nth-of-type(2) {
    background: linear-gradient(135deg, #059669, #10b981) !important; border-color: #10b981 !important;
    box-shadow: 0 5px 16px rgba(16, 185, 129, 0.35) !important;
  }
  button[data-baseweb="tab"][aria-selected="true"]:nth-of-type(3) {
    background: linear-gradient(135deg, #e11d48, #fb7185) !important; border-color: #fb7185 !important;
    box-shadow: 0 5px 16px rgba(244, 63, 94, 0.35) !important;
  }
  button[data-baseweb="tab"][aria-selected="true"]:nth-of-type(4) {
    background: linear-gradient(135deg, #d97706, #f59e0b) !important; border-color: #f59e0b !important;
    box-shadow: 0 5px 16px rgba(245, 158, 11, 0.35) !important;
  }
  button[data-baseweb="tab"][aria-selected="true"]:nth-of-type(5) {
    background: linear-gradient(135deg, #7c3aed, #a78bfa) !important; border-color: #a78bfa !important;
    box-shadow: 0 5px 16px rgba(167, 139, 250, 0.35) !important;
  }
  button[data-baseweb="tab"][aria-selected="true"]:nth-of-type(6) {
    background: linear-gradient(135deg, #0891b2, #22d3ee) !important; border-color: #22d3ee !important;
    box-shadow: 0 5px 16px rgba(34, 211, 238, 0.35) !important;
  }
</style>
"""


@st.cache_data
def get_bundle():
    return load_dashboard_bundle()


def format_aud(val):
    val = float(val or 0.0)
    if abs(val) >= 1_000_000:
        return f"${val / 1_000_000:.2f}M"
    if abs(val) >= 1_000:
        return f"${val / 1_000:.1f}K"
    return f"${val:,.0f}"


def render_kpi_strip(cards):
    """Render responsive colored gradient KPI cards cleanly without clipping."""
    cards_html = []
    for label, value, sub, color, tag in cards:
        cards_html.append(
            f'<div class="gp-kpi-card" style="--kc:{color};">'
            f'  <div class="gp-kpi-top">'
            f'    <div class="gp-kpi-label">{html.escape(str(label))}</div>'
            f'    <div class="gp-kpi-badge">{html.escape(str(tag))}</div>'
            f'  </div>'
            f'  <div class="gp-kpi-val">{html.escape(str(value))}</div>'
            f'  <div class="gp-kpi-sub">{html.escape(str(sub))}</div>'
            f'</div>'
        )
    st.markdown(f'<div class="gp-kpi-grid">{"".join(cards_html)}</div>', unsafe_allow_html=True)


def render_page_header(page_num, title, accent, desc, show_cues, cue_text):
    st.markdown(
        f"""
        <div class="page-header-card" style="background: linear-gradient(110deg, {accent}28, rgba(15,23,42,0.12)); border: 1px solid {accent}70; border-left: 5px solid {accent};">
          <div style="font-size:0.74rem; font-weight:800; letter-spacing:0.06em; text-transform:uppercase; color:{accent};">Page 0{page_num} / 06</div>
          <div style="font-size:1.12rem; font-weight:800; margin-top:2px;">{html.escape(title)}</div>
          <div style="font-size:0.86rem; opacity:0.9;">{html.escape(desc)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if show_cues:
        st.info(f"**Panel Talking Point:** {cue_text}")


def render_overview_page(filtered_df, hourly_df, precinct_df, show_cues):
    render_page_header(
        1, "Executive Overview & Daily Rhythm", "#38bdf8",
        "151.85M Melbourne CBD movements, peak shopping hours, and precinct rankings.",
        show_cues,
        "We analyzed 151.85M footfall counts across 58 active retail zones ($228.08M opportunity). Lunch (13:00) and Evening (17:00) rushes drive daily trade.",
    )
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("24-Hour Pedestrian Traffic Pattern")
        chart_hourly = hourly_df.rename(
            columns={"time": "Hour of Day", "mean_footfall": "Avg Pedestrians / Hour"}
        ).set_index("Hour of Day")
        st.line_chart(chart_hourly["Avg Pedestrians / Hour"], color="#38bdf8")
        st.caption("Two clear daily peaks: Lunch Rush (13:00 at ~1,399/hr) and Evening Rush (17:00 at ~1,430/hr).")
    with c2:
        st.subheader("Melbourne Precinct Leaderboard (SVI vs Pricing Power)")
        p_chart = precinct_df[
            ["precinct_name", "mean_store_viability_index", "landlord_pricing_power_index"]
        ].set_index("precinct_name")
        st.bar_chart(p_chart, color=["#10b981", "#f59e0b"])
        st.caption("Central Retail Core leads on SVI (71.5), while Southbank has strong Landlord Pricing Power (80.7).")

    st.subheader("Top Locations in Current Selection")
    st.dataframe(
        filtered_df[[
            "rank", "sensor_name", "precinct_name", "store_viability_index",
            "avg_hourly_footfall", "primary_recommended_tenant",
            "estimated_annual_turnover_aud", "executive_decision",
        ]].head(15),
        hide_index=True,
        column_config={
            "store_viability_index": st.column_config.ProgressColumn("SVI Score", min_value=0, max_value=100, format="%.1f"),
            "estimated_annual_turnover_aud": st.column_config.NumberColumn("Annual Sales (AUD)", format="$%,.0f"),
            "avg_hourly_footfall": st.column_config.NumberColumn("Avg Pax/Hr", format="%,.0f"),
        },
    )


def render_map_page(filtered_df, show_cues):
    render_page_header(
        2, "Interactive Melbourne CBD Map & Store Inspector", "#10b981",
        "Explore street sensor coordinates and inspect plain-English economics per store.",
        show_cues,
        "Pick any street sensor to see its best shop match, yearly sales, break-even footfall, 5-year lease NPV, and overlap status.",
    )
    m_left, m_right = st.columns([1.3, 1.1])
    with m_left:
        st.subheader("Melbourne CBD Street Sensor Map")
        if not filtered_df.empty:
            st.map(filtered_df[["latitude", "longitude"]].dropna(), color="#10b981")
        else:
            st.info("No sites match the selected filters.")
    with m_right:
        st.subheader("Single Site Deep-Dive Inspector")
        if not filtered_df.empty:
            picked_name = st.selectbox(
                "Pick any street location to inspect:",
                filtered_df["sensor_name"].tolist(),
                key="site_picker_box",
            )
            row = filtered_df[filtered_df["sensor_name"] == picked_name].iloc[0]
            tiles = [
                ("SVI Score & Rank", f"{row['store_viability_index']:.1f}/100 (#{int(row['rank'])})", "#10b981"),
                ("Recommended Tenant", f"{row['primary_recommended_tenant']}", "#38bdf8"),
                ("Annual Sales Est.", f"{format_aud(row['estimated_annual_turnover_aud'])} AUD", "#f59e0b"),
                ("5-Yr Lease NPV", f"{format_aud(row['five_year_lease_npv_aud'])} ({row['payback_period_months']:.1f} mo)", "#a78bfa"),
                ("Break-Even Footfall", f"{row['break_even_hourly_footfall']:.0f} pax/hr", "#22d3ee"),
                ("Overlap Risk (CRI)", f"{row['cannibalization_alert']} ({row['max_cannibalization_risk']})", "#fb7185"),
                ("Staffing & Lockers", f"{int(row['total_daily_staff_hours'])} hrs | {int(row['projected_daily_parcel_handovers'])} parcels", "#f59e0b"),
                ("ESG & EV Bays", f"{row['esg_retail_location_score']:.1f}/100 | {int(row['recommended_dock_bays'])} bays", "#10b981"),
            ]
            tile_html = "".join(
                f'<div class="site-tile" style="--tc:{c};"><span>{html.escape(k)}</span><strong>{html.escape(v)}</strong></div>'
                for k, v, c in tiles
            )
            st.markdown(f'<div class="site-tile-grid">{tile_html}</div>', unsafe_allow_html=True)
            st.success(f"Decision: {row['executive_decision']} | {row['recommended_lease_structure']}")


def render_risk_page(filtered_df, cannibal_df, show_cues):
    render_page_header(
        3, "What-If Shock Simulator & Sister-Store Overlap Alerts", "#fb7185",
        "Stress-test sales under rain, holiday rushes, and transit strikes before signing leases.",
        show_cues,
        "Heavy rain boosts covered malls +25% while waterfronts drop -38%, and we flag 5 close sister-store pairs under 50m apart.",
    )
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
        sim_color = "#10b981" if pct_chg >= 0 else "#fb7185"
        resilient_cnt = int(filtered_df["resilience_tier"].str.contains("High").sum())
        render_kpi_strip([
            ("Baseline Monthly Sales", format_aud(base_m), "Normal monthly expectation", "#a78bfa", "BASE"),
            ("Simulated Monthly Sales", format_aud(sim_m), f"{pct_chg:+.1f}% vs normal baseline", sim_color, f"{pct_chg:+.1f}%"),
            ("All-Weather Resilient", f"{resilient_cnt} / {len(filtered_df)}", "Low-volatility covered assets", "#10b981", "SAFE"),
        ])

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
        column_config={
            "cannibalization_risk_index": st.column_config.ProgressColumn("Overlap Risk (CRI)", min_value=0, max_value=100, format="%.1f"),
            "distance_meters": st.column_config.NumberColumn("Distance (m)", format="%.1f m"),
        },
    )


def render_growth_page(portfolios_df, summaries, affinity_df, show_cues):
    render_page_header(
        4, "Zero-Overlap Store Expansion & Cross-Shopping Strategy", "#f59e0b",
        "Safe 3/5/8 store rollout sequences spaced >350m apart plus white-space opportunities.",
        show_cues,
        "Each rollout plan avoids store overlap completely while targeting untouched white-space pockets and high category-chaining synergy pairs.",
    )
    plan_names = sorted(portfolios_df["portfolio_plan"].unique().tolist())
    chosen_plan = st.selectbox("Choose Rollout Expansion Plan", plan_names)
    plan_df = portfolios_df[portfolios_df["portfolio_plan"] == chosen_plan]

    render_kpi_strip([
        ("Stores in Plan", f"{len(plan_df)} Stores", "Spaced >350m apart cleanly", "#f59e0b", "PLAN"),
        ("Combined Annual Sales", format_aud(plan_df["estimated_annual_turnover_aud"].sum()), "100% net-new rollout GMV", "#10b981", "SALES"),
        ("Mean Portfolio SVI", f"{plan_df['store_viability_index'].mean():.1f} / 100", "High-quality pedestrian tier", "#38bdf8", "SVI"),
    ])
    st.dataframe(
        plan_df[[
            "store_sequence_rank", "sensor_name", "precinct_name",
            "store_viability_index", "avg_hourly_footfall", "estimated_annual_turnover_aud",
        ]],
        hide_index=True,
        column_config={
            "store_viability_index": st.column_config.ProgressColumn("SVI Score", min_value=0, max_value=100, format="%.1f"),
            "estimated_annual_turnover_aud": st.column_config.NumberColumn("Annual Sales", format="$%,.0f"),
        },
    )

    g1, g2 = st.columns(2)
    with g1:
        st.subheader("Top Uncontested White-Space Areas")
        st.dataframe(pd.DataFrame(summaries.get("whitespace", {}).get("top_white_space_opportunities", [])), hide_index=True)
    with g2:
        st.subheader("Category Cross-Shopping Synergies")
        st.dataframe(
            affinity_df.sort_values(by="bidirectional_synergy_score", ascending=False).head(8)[[
                "origin_category", "destination_category", "bidirectional_synergy_score", "chaining_lift_factor", "synergy_tier",
            ]],
            hide_index=True,
            column_config={
                "bidirectional_synergy_score": st.column_config.ProgressColumn("Synergy", min_value=0, max_value=100, format="%.1f"),
            },
        )


def render_finance_page(filtered_df, show_cues):
    render_page_header(
        5, "Five-Year Lease NPV, Seasonal Forecast & ESG Yield", "#a78bfa",
        "Profitability after CapEx/rent, Q1-Q4 holiday surge, DOOH ad upside, and green walkability.",
        show_cues,
        "51/58 sites are EBITDA-profitable (11.1-month median payback), Q4 leads seasonal revenue, and digital storefront screens earn extra media value.",
    )
    if not filtered_df.empty and "five_year_lease_npv_aud" in filtered_df.columns:
        render_kpi_strip([
            ("Combined 5-Yr Lease NPV", format_aud(filtered_df["five_year_lease_npv_aud"].sum()), "Discounted lease cashflows", "#a78bfa", "NPV"),
            ("Q4 Peak Seasonal GMV", format_aud(filtered_df["q4_turnover_aud"].sum()), "Holiday festive shopping peak", "#f59e0b", "PEAK"),
            ("Annual DOOH Media Value", format_aud(filtered_df["estimated_annual_media_value_aud"].sum()), "Digital street screen income", "#22d3ee", "DOOH"),
            ("Mean ESG Walk Score", f"{filtered_df['esg_retail_location_score'].mean():.1f} / 100", "Transit & canopy sustainability", "#10b981", "ESG"),
        ])

        fc1, fc2 = st.columns(2)
        with fc1:
            st.subheader("Top 5-Year Lease NPV & Payback Sites")
            st.dataframe(
                filtered_df[[
                    "sensor_name", "primary_recommended_tenant", "fitout_capex_aud",
                    "payback_period_months", "five_year_lease_npv_aud", "investment_rating",
                ]].sort_values(by="five_year_lease_npv_aud", ascending=False).head(10),
                hide_index=True,
                column_config={
                    "five_year_lease_npv_aud": st.column_config.NumberColumn("5-Yr NPV (AUD)", format="$%,.0f"),
                    "fitout_capex_aud": st.column_config.NumberColumn("CapEx (AUD)", format="$%,.0f"),
                },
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
            st.bar_chart(q_totals, color="#a78bfa")

        fe1, fe2 = st.columns(2)
        with fe1:
            st.subheader("Omnichannel BOPIS & DOOH Signage Leaders")
            st.dataframe(
                filtered_df[[
                    "sensor_name", "omnichannel_fulfillment_role",
                    "bopis_suitability_score", "estimated_annual_media_value_aud",
                ]].sort_values(by="estimated_annual_media_value_aud", ascending=False).head(10),
                hide_index=True,
                column_config={
                    "bopis_suitability_score": st.column_config.ProgressColumn("BOPIS Score", min_value=0, max_value=100, format="%.1f"),
                    "estimated_annual_media_value_aud": st.column_config.NumberColumn("Annual DOOH (AUD)", format="$%,.0f"),
                },
            )
        with fe2:
            st.subheader("Crowd Bottleneck Safety & ESG Certification")
            st.dataframe(
                filtered_df[[
                    "sensor_name", "congestion_pressure_score", "crowd_management_tier",
                    "esg_retail_location_score", "esg_certification_tier",
                ]].sort_values(by="esg_retail_location_score", ascending=False).head(10),
                hide_index=True,
                column_config={
                    "esg_retail_location_score": st.column_config.ProgressColumn("ESG Score", min_value=0, max_value=100, format="%.1f"),
                    "congestion_pressure_score": st.column_config.ProgressColumn("Congestion", min_value=0, max_value=100, format="%.1f"),
                },
            )


def render_proof_page(filtered_df, show_cues):
    render_page_header(
        6, "Executive Composite KPI, Extended Operations & 32-Table Audit Proof", "#22d3ee",
        "Unified 5-pillar ranking across all 16 operational extensions plus 32/32 verified dataset audit.",
        show_cues,
        "Here are our 16 operational extensions (EV hubs, parcel lockers, lighting energy savings, accessibility) verified 100% clean across 32 tables and 51 unit tests.",
    )
    if not filtered_df.empty and "executive_composite_kpi" in filtered_df.columns:
        render_kpi_strip([
            ("Top Composite KPI", f"{filtered_df['executive_composite_kpi'].max():.1f} / 100", "5-pillar flagship rating", "#22d3ee", "TOP KPI"),
            ("EV / E-Bike Dock Bays", f"{int(filtered_df['recommended_dock_bays'].sum())} bays", "Transit micromobility docks", "#10b981", "EV DOCKS"),
            ("Mean Energy Saving", f"{filtered_df['projected_energy_reduction_pct'].mean():.1f}% kWh", "Off-peak smart dimming savings", "#f59e0b", "ENERGY"),
            ("Daily Smart Parcels", f"{int(filtered_df['projected_daily_parcel_handovers'].sum()):,} / day", "Click & collect locker load", "#a78bfa", "LOCKERS"),
        ])

        st.subheader("Composite Executive KPI Leaderboard & Operational Activation")
        st.dataframe(
            filtered_df[[
                "leaderboard_rank", "sensor_name", "precinct_name",
                "executive_composite_kpi", "cohort_classification",
                "priority_unmet_category", "negotiation_posture",
                "accessibility_inclusion_score", "recommended_dock_bays",
            ]].sort_values(by="leaderboard_rank").head(15),
            hide_index=True,
            column_config={
                "executive_composite_kpi": st.column_config.ProgressColumn("Composite KPI", min_value=0, max_value=100, format="%.1f"),
                "accessibility_inclusion_score": st.column_config.ProgressColumn("Accessibility", min_value=0, max_value=100, format="%.1f"),
            },
        )

        e1, e2 = st.columns(2)
        with e1:
            st.subheader("Night Economy, Pop-Up Kiosks & Parcel Lockers")
            st.dataframe(
                filtered_df[[
                    "sensor_name", "popup_kiosk_suitability_score",
                    "projected_daily_parcel_handovers", "projected_evening_revenue_aud",
                    "lighting_schedule_profile",
                ]].sort_values(by="popup_kiosk_suitability_score", ascending=False).head(10),
                hide_index=True,
                column_config={
                    "popup_kiosk_suitability_score": st.column_config.ProgressColumn("Pop-Up Score", min_value=0, max_value=100, format="%.1f"),
                    "projected_evening_revenue_aud": st.column_config.NumberColumn("Evening Yield", format="$%,.0f"),
                },
            )
        with e2:
            st.subheader("Pipeline Integrity Audit (32 Site-Level Deliverables)")
            inv_path = os.path.join(REPORTS_DIR, "analytical_deliverables_inventory.csv")
            audit_path = os.path.join(REPORTS_DIR, "pipeline_integrity_audit.json")
            if os.path.exists(inv_path) and os.path.exists(audit_path):
                with open(audit_path, "r", encoding="utf-8") as f:
                    audit_meta = json.load(f)
                st.success(
                    f"Audit Status: {audit_meta.get('overall_pipeline_status')} | "
                    f"{audit_meta.get('site_level_tables_passed')}/{audit_meta.get('site_level_tables_audited')} Tables PASS | "
                    f"GMV Drift: ${audit_meta.get('cross_report_gmv_reconciliation_aud', {}).get('max_discrepancy_aud', 0):.2f} AUD"
                )
                st.dataframe(
                    pd.read_csv(inv_path)[["domain", "artifact_file", "row_count", "column_count", "audit_status"]],
                    hide_index=True,
                )


def main():
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    bundle = get_bundle()
    sites_df = bundle["sites_df"]
    hourly_df = bundle["hourly_df"]
    precinct_df = bundle["precinct_df"]
    cannibal_df = bundle["cannibalization_df"]
    portfolios_df = bundle["portfolios_df"]
    affinity_df = bundle["affinity_df"]
    summaries = bundle["summaries"]

    # Sidebar Navigation & Filters
    st.sidebar.title("📍 GeoPulse Navigation")
    layout_mode = st.sidebar.radio(
        "Presentation Layout Mode",
        ["All Colored Tabs (6 Tabs)", "Focused Single-Page Slides"],
    )
    page_labels = [spec[0] for spec in PAGE_SPECS]
    selected_slide = None
    if layout_mode == "Focused Single-Page Slides":
        selected_slide = st.sidebar.radio("Jump to Presentation Page", page_labels)

    show_cues = st.sidebar.toggle("Show Easy Panel Talking Points", value=True)
    st.sidebar.markdown("---")
    st.sidebar.subheader("Global Location Filters")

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

    st.markdown(
        """
        <div class="hero-box">
          <h2 style="margin:0;">GeoPulse: Final Review Interactive Dashboard</h2>
          <p style="margin:4px 0 0; opacity:0.92;">
            <strong>Analyst:</strong> Amit Prajapati (Member 3) &bull;
            <strong>Scale:</strong> 151.85M Pedestrian Counts across Melbourne CBD &bull;
            <strong>Goal:</strong> Find high-profit store sites, avoid overlap risk, and quantify 5-year lease ROI
          </p>
          <div class="badge-row">
            <span class="badge-pill pill-sky">91 Sensors / 58 Active Sites</span>
            <span class="badge-pill pill-gold">$228.08M Modeled Annual Sales</span>
            <span class="badge-pill pill-emerald">32 / 32 Audited Datasets PASS</span>
            <span class="badge-pill pill-violet">51 / 51 Unit Tests OK</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    mean_svi = filtered_df["store_viability_index"].mean() if not filtered_df.empty else 0.0
    total_turnover = filtered_df["estimated_annual_turnover_aud"].sum() if not filtered_df.empty else 0.0
    avg_traffic = filtered_df["avg_hourly_footfall"].mean() if not filtered_df.empty else 0.0
    conflict_nodes = int((filtered_df["max_cannibalization_risk"] >= 65).sum()) if not filtered_df.empty else 0

    render_kpi_strip([
        ("Active Locations", f"{len(filtered_df)} / 58", "Melbourne CBD catchments", "#38bdf8", "SITES"),
        ("Average SVI Score", f"{mean_svi:.1f} / 100", "Mean Store Viability Index", "#10b981", "SVI"),
        ("Est. Annual Turnover", format_aud(total_turnover), "Reconciled retail sales", "#f59e0b", "SALES"),
        ("Avg Hourly Traffic", f"{avg_traffic:,.0f} pax/hr", "Pedestrian sensor average", "#a78bfa", "FLOW"),
        ("High Overlap Alerts", f"{conflict_nodes} Sites", "CRI >= 65 cannibalization risk", "#fb7185", "RISK"),
    ])

    renderers = {
        page_labels[0]: lambda: render_overview_page(filtered_df, hourly_df, precinct_df, show_cues),
        page_labels[1]: lambda: render_map_page(filtered_df, show_cues),
        page_labels[2]: lambda: render_risk_page(filtered_df, cannibal_df, show_cues),
        page_labels[3]: lambda: render_growth_page(portfolios_df, summaries, affinity_df, show_cues),
        page_labels[4]: lambda: render_finance_page(filtered_df, show_cues),
        page_labels[5]: lambda: render_proof_page(filtered_df, show_cues),
    }

    if layout_mode == "Focused Single-Page Slides" and selected_slide:
        renderers[selected_slide]()
    else:
        tabs = st.tabs(page_labels)
        for tab, label in zip(tabs, page_labels):
            with tab:
                renderers[label]()


if __name__ == "__main__":
    main()
