"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Interactive MID Review Executive Presentation Dashboard Generator
Author: Amit Prajapati (Member 3 - Spatial Mobility & Retail Catchment Analyst)
Role: Member 3 - Infotact Batch 22.1
"""

import os
import json
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.dashboard_data_loader import load_dashboard_bundle, REPORTS_DIR

OUTPUT_HTML = os.path.join(REPORTS_DIR, "geopulse_mid_review_dashboard.html")


def build_mid_review_dashboard():
    print("=" * 70)
    print("GeoPulse: Building Standalone Interactive MID Review Presentation Dashboard")
    print("=" * 70)

    bundle = load_dashboard_bundle()
    sites_df = bundle["sites_df"].fillna(0)
    hourly_df = bundle["hourly_df"].fillna(0)
    precinct_df = bundle["precinct_df"].fillna(0)
    cannibal_df = bundle["cannibalization_df"].fillna(0)
    portfolios_df = bundle["portfolios_df"].fillna(0)
    affinity_df = bundle["affinity_df"].fillna(0)
    summaries = bundle["summaries"]

    payload = {
        "sites": sites_df.to_dict(orient="records"),
        "hourly": hourly_df.to_dict(orient="records"),
        "precincts": precinct_df.to_dict(orient="records"),
        "conflicts": cannibal_df.sort_values(
            by="cannibalization_risk_index", ascending=False
        ).head(20).to_dict(orient="records"),
        "portfolios": portfolios_df.to_dict(orient="records"),
        "affinity": affinity_df.sort_values(
            by="bidirectional_synergy_score", ascending=False
        ).head(10).to_dict(orient="records"),
        "whitespaceTop": summaries.get("whitespace", {}).get("top_white_space_opportunities", []),
        "moransI": summaries.get("morans", {}).get("global_morans_i", 0.4661),
        "totalFootfallVolume": summaries.get("temporal", {}).get("overall_footfall_volume", 151851314),
        "totalDailyStaffHours": summaries.get("staffing", {}).get("total_cbd_daily_labor_hours", 1656),
    }

    payload_json = json.dumps(payload).replace("</", "<\\/")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>GeoPulse | Retail Mobility & Site Selection Command Center</title>
<style>
  :root {{
    --bg: #0b1120;
    --surface: #111827;
    --card: #1e293b;
    --card-2: #162032;
    --border: #334155;
    --text: #f8fafc;
    --muted: #94a3b8;
    --sky: #38bdf8;
    --emerald: #10b981;
    --gold: #f59e0b;
    --rose: #f43f5e;
    --indigo: #818cf8;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif; }}
  body {{ background: var(--bg); color: var(--text); min-height: 100vh; line-height: 1.45; }}

  /* Top Executive Header */
  .topbar {{
    position: sticky; top: 0; z-index: 50;
    background: rgba(15, 23, 42, 0.96); backdrop-filter: blur(10px);
    border-bottom: 1px solid var(--border); padding: 14px 28px;
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 14px;
  }}
  .brand {{ display: flex; align-items: center; gap: 14px; }}
  .logo-badge {{
    width: 42px; height: 42px; border-radius: 10px;
    background: linear-gradient(135deg, #0284c7, #10b981);
    display: grid; place-items: center; font-weight: 800; font-size: 1.1rem; color: #fff;
    box-shadow: 0 4px 16px rgba(56, 189, 248, 0.25);
  }}
  .brand h1 {{ font-size: 1.15rem; font-weight: 700; letter-spacing: -0.01em; }}
  .brand p {{ font-size: 0.78rem; color: var(--muted); }}
  .top-controls {{ display: flex; flex-wrap: wrap; align-items: center; gap: 10px; }}
  select, input[type="text"] {{
    background: var(--bg); border: 1px solid var(--border); color: var(--text);
    padding: 8px 12px; border-radius: 8px; font-size: 0.84rem; outline: none;
  }}
  select:focus, input[type="text"]:focus {{ border-color: var(--sky); }}
  .btn {{
    border: 1px solid var(--border); background: var(--card); color: var(--text);
    padding: 8px 14px; border-radius: 8px; font-size: 0.82rem; font-weight: 600; cursor: pointer;
    transition: all 0.15s ease;
  }}
  .btn:hover {{ border-color: var(--sky); color: var(--sky); }}
  .btn.active {{ background: #0369a1; border-color: var(--sky); color: #fff; }}

  /* Navigation Tabs */
  .nav-tabs {{
    display: flex; gap: 8px; padding: 12px 28px 0; border-bottom: 1px solid var(--border);
    background: var(--surface); overflow-x: auto;
  }}
  .tab-btn {{
    background: transparent; border: none; color: var(--muted); font-size: 0.88rem; font-weight: 600;
    padding: 10px 16px; border-bottom: 3px solid transparent; cursor: pointer; white-space: nowrap;
    transition: color 0.15s, border-color 0.15s;
  }}
  .tab-btn:hover {{ color: var(--text); }}
  .tab-btn.active {{ color: var(--sky); border-bottom-color: var(--sky); }}

  /* Main Container */
  .container {{ max-width: 1440px; margin: 0 auto; padding: 22px 28px 48px; }}
  .tab-panel {{ display: none; }}
  .tab-panel.active {{ display: block; animation: fadeIn 0.2s ease; }}
  @keyframes fadeIn {{ from {{ opacity: 0; transform: translateY(4px); }} to {{ opacity: 1; transform: translateY(0); }} }}

  /* Optional Presenter Cue Banner */
  .cue-banner {{
    display: none; margin-bottom: 18px; padding: 14px 18px; border-radius: 10px;
    background: linear-gradient(90deg, rgba(16, 185, 129, 0.14), rgba(56, 189, 248, 0.12));
    border: 1px solid rgba(16, 185, 129, 0.45); color: #d1fae5; font-size: 0.9rem;
  }}
  .cue-banner.visible {{ display: block; }}
  .cue-banner strong {{ color: #34d399; }}

  /* Grids & Cards */
  .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 14px; margin-bottom: 22px; }}
  .kpi-card {{
    background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 16px 18px;
    position: relative; overflow: hidden;
  }}
  .kpi-card::after {{
    content: ""; position: absolute; top: 0; left: 0; right: 0; height: 3px; background: var(--sky);
  }}
  .kpi-card.emerald::after {{ background: var(--emerald); }}
  .kpi-card.gold::after {{ background: var(--gold); }}
  .kpi-card.rose::after {{ background: var(--rose); }}
  .kpi-card.indigo::after {{ background: var(--indigo); }}
  .kpi-label {{ font-size: 0.74rem; text-transform: uppercase; letter-spacing: 0.06em; color: var(--muted); font-weight: 600; }}
  .kpi-val {{ font-size: 1.65rem; font-weight: 800; margin-top: 6px; color: var(--text); }}
  .kpi-sub {{ font-size: 0.76rem; color: var(--muted); margin-top: 4px; }}

  .grid-2 {{ display: grid; grid-template-columns: 1.25fr 1fr; gap: 18px; margin-bottom: 18px; }}
  .grid-equal {{ display: grid; grid-template-columns: 1fr 1fr; gap: 18px; margin-bottom: 18px; }}
  @media (max-width: 1024px) {{ .grid-2, .grid-equal {{ grid-template-columns: 1fr; }} }}

  .panel-card {{
    background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 18px 20px;
  }}
  .panel-header {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 14px; gap: 10px; }}
  .panel-title {{ font-size: 1rem; font-weight: 700; color: var(--text); }}
  .panel-hint {{ font-size: 0.78rem; color: var(--muted); }}

  /* Horizontal Progress / Benchmark Bars */
  .bar-row {{ margin-bottom: 12px; }}
  .bar-meta {{ display: flex; justify-content: space-between; font-size: 0.82rem; margin-bottom: 4px; }}
  .bar-track {{ width: 100%; height: 10px; background: var(--bg); border-radius: 99px; overflow: hidden; border: 1px solid #1f2937; }}
  .bar-fill {{ height: 100%; border-radius: 99px; transition: width 0.35s ease; }}

  /* Map & Inspector */
  .map-layout {{ display: grid; grid-template-columns: 1.45fr 1fr; gap: 18px; margin-bottom: 18px; }}
  @media (max-width: 1024px) {{ .map-layout {{ grid-template-columns: 1fr; }} }}
  .map-wrap {{
    background: radial-gradient(circle at 55% 45%, #16233b 0%, #090f1d 100%);
    border: 1px solid var(--border); border-radius: 12px; padding: 14px; position: relative;
  }}
  .map-controls {{ display: flex; flex-wrap: wrap; gap: 14px; margin-bottom: 10px; font-size: 0.8rem; color: var(--muted); }}
  .map-controls label {{ display: flex; align-items: center; gap: 6px; cursor: pointer; }}
  .map-controls input {{ accent-color: var(--sky); }}
  svg.cbd-map {{ width: 100%; height: 430px; display: block; }}
  .map-tooltip {{
    position: absolute; pointer-events: none; background: rgba(15, 23, 42, 0.96);
    border: 1px solid var(--sky); border-radius: 8px; padding: 8px 10px; font-size: 0.78rem;
    color: var(--text); display: none; z-index: 20; box-shadow: 0 8px 20px rgba(0,0,0,0.45);
  }}

  .inspector-row {{ display: flex; justify-content: space-between; padding: 7px 0; border-bottom: 1px solid rgba(51,65,85,0.5); font-size: 0.84rem; }}
  .inspector-row:last-child {{ border-bottom: none; }}
  .inspector-key {{ color: var(--muted); }}
  .inspector-val {{ font-weight: 600; text-align: right; max-width: 62%; }}

  .badge {{
    display: inline-block; padding: 3px 9px; border-radius: 99px; font-size: 0.72rem; font-weight: 700;
  }}
  .badge-gold {{ background: rgba(245, 158, 11, 0.18); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.4); }}
  .badge-emerald {{ background: rgba(16, 185, 129, 0.18); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.4); }}
  .badge-sky {{ background: rgba(56, 189, 248, 0.18); color: #38bdf8; border: 1px solid rgba(56, 189, 248, 0.4); }}
  .badge-slate {{ background: rgba(148, 163, 184, 0.15); color: #cbd5e1; border: 1px solid rgba(148, 163, 184, 0.3); }}
  .badge-rose {{ background: rgba(244, 63, 94, 0.18); color: #fb7185; border: 1px solid rgba(244, 63, 94, 0.4); }}

  /* Tables */
  .filter-bar {{ display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 12px; }}
  .table-wrap {{ overflow-x: auto; max-height: 410px; border: 1px solid var(--border); border-radius: 10px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.82rem; }}
  th {{
    position: sticky; top: 0; background: #0f172a; color: var(--muted); text-align: left;
    padding: 10px 12px; font-weight: 600; border-bottom: 1px solid var(--border); white-space: nowrap;
  }}
  td {{ padding: 9px 12px; border-bottom: 1px solid rgba(51, 65, 85, 0.45); }}
  tbody tr {{ cursor: pointer; transition: background 0.12s; }}
  tbody tr:hover {{ background: rgba(56, 189, 248, 0.08); }}

  /* Scenario Cards */
  .scenario-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 12px; margin-bottom: 18px; }}
  .scenario-card {{
    background: var(--card-2); border: 2px solid var(--border); border-radius: 12px; padding: 14px;
    cursor: pointer; transition: all 0.15s;
  }}
  .scenario-card:hover {{ border-color: var(--sky); }}
  .scenario-card.active {{ border-color: var(--emerald); background: rgba(16, 185, 129, 0.1); }}
  .scenario-card h4 {{ font-size: 0.92rem; margin-bottom: 4px; }}
  .scenario-card p {{ font-size: 0.78rem; color: var(--muted); }}

  /* Q&A Cards */
  .qa-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 16px; }}
  .qa-card {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 16px 18px; }}
  .qa-card h4 {{ color: var(--sky); font-size: 0.95rem; margin-bottom: 8px; }}
  .qa-card p {{ font-size: 0.86rem; color: #e2e8f0; }}
</style>
</head>
<body>

<header class="topbar">
  <div class="brand">
    <div class="logo-badge">GP</div>
    <div>
      <h1>GeoPulse: Hyper-Local Retail Mobility Analytics</h1>
      <p>Melbourne CBD Catchment Intelligence &bull; Amit Prajapati (Member 3 &bull; Infotact Batch-22.1)</p>
    </div>
  </div>
  <div class="top-controls">
    <select id="globalPrecinctFilter" title="Filter entire dashboard by precinct">
      <option value="ALL">All 6 Melbourne CBD Precincts (58 Sites)</option>
    </select>
    <button class="btn" id="toggleCuesBtn" onclick="toggleCueCards()">Presenter Cue Notes: OFF</button>
    <a href="geopulse_interactive_catchment_map.html" target="_blank" class="btn" style="text-decoration:none;">Open Street Map (Online)</a>
  </div>
</header>

<nav class="nav-tabs">
  <button class="tab-btn active" onclick="switchTab('overview', this)">1. Executive Overview</button>
  <button class="tab-btn" onclick="switchTab('mapfinder', this)">2. CBD Map &amp; Site Finder</button>
  <button class="tab-btn" onclick="switchTab('risk', this)">3. Risk &amp; Shock Simulator</button>
  <button class="tab-btn" onclick="switchTab('growth', this)">4. Expansion, Staffing &amp; White-Space</button>
  <button class="tab-btn" onclick="switchTab('glossary', this)">5. Panel Q&amp;A Cheat-Sheet</button>
</nav>

<main class="container">

  <!-- TAB 1: OVERVIEW -->
  <section id="tab-overview" class="tab-panel active">
    <div class="cue-banner">
      <strong>Say to the Panel:</strong> "My role focuses on helping retail businesses pick the most profitable store locations in Melbourne CBD. We analyzed over 151 million pedestrian movements across 58 active street sensors to score every spot from 0 to 100, avoid store overlap, and forecast annual sales."
    </div>

    <div class="kpi-grid" id="overviewKpis"></div>

    <div class="grid-2">
      <div class="panel-card">
        <div class="panel-header">
          <div class="panel-title">24-Hour Citywide Footfall Rhythm</div>
          <div class="panel-hint" id="hourlyHoverText">Hover over any hour bar to inspect average pedestrian count</div>
        </div>
        <svg id="hourlyChart" viewBox="0 0 760 270" style="width:100%; height:260px;"></svg>
      </div>

      <div class="panel-card">
        <div class="panel-header">
          <div class="panel-title">Precinct Leaderboard (SVI &amp; Pricing Power)</div>
          <div class="panel-hint">Average store quality score out of 100</div>
        </div>
        <div id="precinctBars"></div>
      </div>
    </div>

    <div class="grid-equal">
      <div class="panel-card">
        <div class="panel-header">
          <div class="panel-title">Executive Site Recommendation Mix</div>
          <div class="panel-hint">Filtered by selected precinct</div>
        </div>
        <div id="decisionBars"></div>
      </div>
      <div class="panel-card">
        <div class="panel-header">
          <div class="panel-title">Top Ranked Locations in Current View</div>
          <div class="panel-hint">Click any site to inspect it on the Map</div>
        </div>
        <div class="table-wrap" style="max-height:240px;">
          <table>
            <thead>
              <tr><th>Rank</th><th>Street / Sensor</th><th>SVI</th><th>Best Tenant Format</th><th>Est. Turnover</th></tr>
            </thead>
            <tbody id="topSitesMiniTable"></tbody>
          </table>
        </div>
      </div>
    </div>
  </section>

  <!-- TAB 2: MAP & SITE FINDER -->
  <section id="tab-mapfinder" class="tab-panel">
    <div class="cue-banner">
      <strong>Say to the Panel:</strong> "Here is our interactive street-level locator. Gold and green dots show high-traffic prime locations, while red dashed lines warn businesses where two stores are too close—under 150 meters—and would steal each other's customers. Clicking any dot gives a complete business report."
    </div>

    <div class="map-layout">
      <div class="map-wrap">
        <div class="panel-header" style="margin-bottom:8px;">
          <div class="panel-title">Melbourne CBD Spatial Sensor Grid (Click Any Dot)</div>
          <div class="panel-hint">Dot size = Hourly Traffic &bull; Color = Store Tier</div>
        </div>
        <div class="map-controls">
          <label><input type="checkbox" id="chkConflicts" checked onchange="renderMap()"> Show Critical Conflict Lines (&lt;150m)</label>
          <label><input type="checkbox" id="chkWhiteSpace" checked onchange="renderMap()"> Highlight Underserved White-Space Rings</label>
          <span style="margin-left:auto;">
            <span class="badge badge-gold">Tier 1 Flagship</span>
            <span class="badge badge-emerald">Tier 2 Prime</span>
            <span class="badge badge-sky">Tier 3 Moderate</span>
            <span class="badge badge-slate">Tier 4 Peripheral</span>
          </span>
        </div>
        <svg id="cbdMapSvg" class="cbd-map" viewBox="0 0 760 440"></svg>
        <div id="mapTooltip" class="map-tooltip"></div>
      </div>

      <div class="panel-card">
        <div class="panel-header">
          <div class="panel-title" id="inspectorTitle">Site Scorecard Inspector</div>
          <span id="inspectorBadge" class="badge badge-gold">Tier 1</span>
        </div>
        <div id="siteInspectorBody"></div>
      </div>
    </div>

    <div class="panel-card">
      <div class="panel-header">
        <div class="panel-title">Searchable 58-Site Master Decision Table</div>
        <div class="panel-hint" id="tableCountBadge">Showing 58 locations</div>
      </div>
      <div class="filter-bar">
        <input type="text" id="siteSearchInput" placeholder="Search street or sensor name (e.g., Bourke, Flinders, Southbank)..." style="flex:1; min-width:240px;" oninput="renderSiteTable()" />
        <select id="tierFilter" onchange="renderSiteTable()">
          <option value="ALL">All SVI Tiers</option>
          <option value="Tier 1 - Flagship Catchment">Tier 1 - Flagship Catchment</option>
          <option value="Tier 2 - High-Yield Commercial Hub">Tier 2 - High-Yield Commercial Hub</option>
          <option value="Tier 3 - Moderate Local Catchment">Tier 3 - Moderate Local Catchment</option>
          <option value="Tier 4 - Peripheral / Low-Footfall">Tier 4 - Peripheral / Low-Footfall</option>
        </select>
        <select id="tenantFilter" onchange="renderSiteTable()">
          <option value="ALL">All Tenant Formats</option>
        </select>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Rank</th><th>Location</th><th>Precinct</th><th>SVI</th>
              <th>Avg Traffic/hr</th><th>Recommended Tenant</th><th>Est. Annual Sales</th>
              <th>Cannibalization Alert</th><th>Executive Decision</th>
            </tr>
          </thead>
          <tbody id="masterSiteTableBody"></tbody>
        </table>
      </div>
    </div>
  </section>

  <!-- TAB 3: RISK & SHOCK SIMULATOR -->
  <section id="tab-risk" class="tab-panel">
    <div class="cue-banner">
      <strong>Say to the Panel:</strong> "A good site today might fail during heavy rain or a train strike. I built a stress simulator to test how much revenue each location loses in bad weather or strikes. Indoor spots like Melbourne Central actually gain +25% footfall on rainy days, while open waterfronts drop by 38%."
    </div>

    <div class="scenario-grid" id="scenarioButtons">
      <div class="scenario-card active" onclick="selectScenario('baseline', this)">
        <h4>Normal Operating Baseline</h4>
        <p>Standard daily pedestrian flow &amp; typical monthly turnover across CBD sites.</p>
      </div>
      <div class="scenario-card" onclick="selectScenario('weather', this)">
        <h4>Heavy Rain Weather Shock</h4>
        <p>Tests open streets (-38% drop) vs covered arcades &amp; malls (+25% shelter boost).</p>
      </div>
      <div class="scenario-card" onclick="selectScenario('holiday', this)">
        <h4>Peak Holiday / Event Surge</h4>
        <p>Simulates festival &amp; shopping boom (+85% core retail lift, +50% waterfront).</p>
      </div>
      <div class="scenario-card" onclick="selectScenario('strike', this)">
        <h4>Public Transit Disruption</h4>
        <p>Stress test when trains/trams halt (-30% impact on heavy commuter corridors).</p>
      </div>
    </div>

    <div class="kpi-grid" id="scenarioKpis"></div>

    <div class="grid-equal">
      <div class="panel-card">
        <div class="panel-header">
          <div class="panel-title">Scenario Monthly Sales Impact (Top Impacted Sites)</div>
          <div class="panel-hint" id="scenarioTableHint">Sorted by simulated monthly sales</div>
        </div>
        <div class="table-wrap" style="max-height:330px;">
          <table>
            <thead>
              <tr><th>Location</th><th>Baseline / Mo</th><th>Simulated / Mo</th><th>Impact %</th><th>Resilience Tier</th></tr>
            </thead>
            <tbody id="scenarioTableBody"></tbody>
          </table>
        </div>
      </div>

      <div class="panel-card">
        <div class="panel-header">
          <div class="panel-title">Cannibalization Conflict Zones (&lt;150m Overlaps)</div>
          <div class="panel-hint">Sister stores placed closer than 150m risk competing for the same shoppers</div>
        </div>
        <div class="table-wrap" style="max-height:330px;">
          <table>
            <thead>
              <tr><th>Store Location A</th><th>Store Location B</th><th>Distance</th><th>Risk (CRI)</th><th>Action</th></tr>
            </thead>
            <tbody id="conflictsTableBody"></tbody>
          </table>
        </div>
      </div>
    </div>
  </section>

  <!-- TAB 4: EXPANSION, STAFFING & WHITE-SPACE -->
  <section id="tab-growth" class="tab-panel">
    <div class="cue-banner">
      <strong>Say to the Panel:</strong> "Finally, we turn data into an expansion blueprint: if a brand wants to open 3, 5, or 8 stores, our optimizer selects spots spread far enough apart so they never steal customers from each other—plus recommends exact morning-to-night staff schedules and uncontested white-space areas."
    </div>

    <div class="panel-card" style="margin-bottom:18px;">
      <div class="panel-header">
        <div class="panel-title">Non-Cannibalizing Store Expansion Portfolio Simulator</div>
        <div style="display:flex; gap:8px; flex-wrap:wrap;" id="portfolioButtons"></div>
      </div>
      <div class="kpi-grid" id="portfolioKpis" style="margin-bottom:14px;"></div>
      <div class="table-wrap" style="max-height:280px;">
        <table>
          <thead>
            <tr><th>Priority #</th><th>Selected Store Location</th><th>Precinct</th><th>SVI</th><th>Hourly Footfall</th><th>Est. Annual Sales (AUD)</th></tr>
          </thead>
          <tbody id="portfolioTableBody"></tbody>
        </table>
      </div>
    </div>

    <div class="grid-equal">
      <div class="panel-card">
        <div class="panel-header">
          <div class="panel-title">Underserved White-Space Locations (High Traffic, Low Competition)</div>
          <div class="panel-hint">Zero or minimal overlap within 350m</div>
        </div>
        <div class="table-wrap" style="max-height:300px;">
          <table>
            <thead>
              <tr><th>Location</th><th>Precinct</th><th>White-Space Score</th><th>Nearby Sensors</th><th>Max Overlap Risk</th></tr>
            </thead>
            <tbody id="whitespaceTableBody"></tbody>
          </table>
        </div>
      </div>

      <div class="panel-card">
        <div class="panel-header">
          <div class="panel-title">Retail Shift Staffing &amp; Cross-Shopping Synergy</div>
          <div class="panel-hint" id="staffingSummaryHint">1,656 total CBD daily staff hours planned</div>
        </div>
        <div class="table-wrap" style="max-height:300px;">
          <table>
            <thead>
              <tr><th>Location</th><th>Morning / Mid / Eve / Night FTE</th><th>Peak FTE</th><th>Daily Staff Hrs</th><th>Roster Type</th></tr>
            </thead>
            <tbody id="staffingTableBody"></tbody>
          </table>
        </div>
      </div>
    </div>
  </section>

  <!-- TAB 5: PANEL Q&A -->
  <section id="tab-glossary" class="tab-panel">
    <div class="cue-banner">
      <strong>Say to the Panel:</strong> Use these plain-English definitions whenever a judge asks "How did you calculate this?"
    </div>
    <div class="qa-grid">
      <div class="qa-card">
        <h4>1. What is the Store Viability Index (SVI)?</h4>
        <p>Think of SVI as a <strong>0-to-100 report card</strong> for any street location. Instead of only looking at raw crowd size, it rewards locations that have high daily traffic (35%), steady hour-to-hour stability (25%), strong surrounding neighborhood traffic (25%), and weekend visitor boost (15%).</p>
      </div>
      <div class="qa-card">
        <h4>2. What is Store Cannibalization Risk (CRI)?</h4>
        <p>If a brand opens two coffee shops just 30 meters apart, customers simply split between both shops instead of bringing new revenue. Our model flags <strong>5 critical street pairs (&lt;50m apart)</strong> like Collins St North &amp; Australia on Collins (27.3m apart) so companies enforce a <strong>150m–350m safety buffer</strong>.</p>
      </div>
      <div class="qa-card">
        <h4>3. How does the Stress Simulator work?</h4>
        <p>Businesses don't run in ideal weather every day. We modeled <strong>Rain Shocks</strong> (open streets lose up to 38% traffic while covered malls gain +25%), <strong>Holiday Booms</strong> (+85% core lift), and <strong>Transit Strikes</strong> (-30% commuter loss) to identify weather-proof indoor winners.</p>
      </div>
      <div class="qa-card">
        <h4>4. What is White-Space Opportunity?</h4>
        <p>Busy central streets already have dozens of competing shops. White-Space highlights high-footfall areas with <strong>very low nearby competition</strong> — such as <em>Queen St (West)</em> and <em>Melbourne Convention Exhibition Centre</em> (0 nearby overlapping sensors).</p>
      </div>
      <div class="qa-card">
        <h4>5. What is Huff Gravity &amp; Moran's I (in simple words)?</h4>
        <p><strong>Huff Gravity</strong> measures how strongly major shopping hubs pull customers based on distance and shop attraction — showing Central Core captures ~35.6% gravity share. <strong>Moran's I (0.466)</strong> mathematically proves busy shops cluster together rather than appearing randomly.</p>
      </div>
      <div class="qa-card">
        <h4>6. How does this save or make money for a company?</h4>
        <p>A retail chain expanding into Melbourne gets a complete decision toolkit: <strong>where to open</strong> (3/5/8-store rollout worth $46M–$83M sales), <strong>what format to launch</strong> (Flagship vs QSR), <strong>what rent lease to sign</strong> (Fixed vs Hybrid), and <strong>how many staff to schedule per shift</strong>.</p>
      </div>
    </div>
  </section>

</main>

<script>
const DATA = {payload_json};

let currentPrecinct = "ALL";
let currentScenario = "baseline";
let selectedSensorId = DATA.sites.length ? DATA.sites[0].sensor_id : null;
let selectedPortfolio = "Portfolio A: 3-Store Flagship Rollout";
let cuesVisible = false;

const TIER_COLORS = {{
  "Tier 1 - Flagship Catchment": "#f59e0b",
  "Tier 2 - High-Yield Commercial Hub": "#10b981",
  "Tier 3 - Moderate Local Catchment": "#38bdf8",
  "Tier 4 - Peripheral / Low-Footfall": "#64748b"
}};

function fmtAUD(n) {{
  const v = Number(n || 0);
  if (v >= 1e6) return "$" + (v / 1e6).toFixed(2) + "M";
  if (v >= 1e3) return "$" + (v / 1e3).toFixed(1) + "K";
  return "$" + v.toFixed(0);
}}

function fmtNum(n) {{
  return Number(n || 0).toLocaleString("en-US");
}}

function toggleCueCards() {{
  cuesVisible = !cuesVisible;
  const btn = document.getElementById("toggleCuesBtn");
  btn.textContent = cuesVisible ? "Presenter Cue Notes: ON" : "Presenter Cue Notes: OFF";
  btn.classList.toggle("active", cuesVisible);
  document.querySelectorAll(".cue-banner").forEach(el => el.classList.toggle("visible", cuesVisible));
}}

function switchTab(tabId, btnEl) {{
  document.querySelectorAll(".tab-panel").forEach(p => p.classList.remove("active"));
  document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
  document.getElementById("tab-" + tabId).classList.add("active");
  btnEl.classList.add("active");
  if (tabId === "mapfinder") renderMap();
}}

function getFilteredSites() {{
  if (currentPrecinct === "ALL") return DATA.sites;
  return DATA.sites.filter(s => s.precinct_name === currentPrecinct);
}}

function initDropdowns() {{
  const pSelect = document.getElementById("globalPrecinctFilter");
  const precincts = [...new Set(DATA.sites.map(s => s.precinct_name))];
  precincts.forEach(p => {{
    const opt = document.createElement("option");
    opt.value = p;
    opt.textContent = p;
    pSelect.appendChild(opt);
  }});
  pSelect.addEventListener("change", (e) => {{
    currentPrecinct = e.target.value;
    const filtered = getFilteredSites();
    if (filtered.length && !filtered.some(s => s.sensor_id === selectedSensorId)) {{
      selectedSensorId = filtered[0].sensor_id;
    }}
    renderAll();
  }});

  const tSelect = document.getElementById("tenantFilter");
  const tenants = [...new Set(DATA.sites.map(s => s.primary_recommended_tenant))].sort();
  tenants.forEach(t => {{
    const opt = document.createElement("option");
    opt.value = t;
    opt.textContent = t;
    tSelect.appendChild(opt);
  }});

  const pBtns = document.getElementById("portfolioButtons");
  const plans = [...new Set(DATA.portfolios.map(p => p.portfolio_plan))];
  plans.forEach((plan, idx) => {{
    const b = document.createElement("button");
    b.className = "btn" + (idx === 0 ? " active" : "");
    b.textContent = plan.replace("Portfolio ", "");
    b.onclick = () => {{
      selectedPortfolio = plan;
      pBtns.querySelectorAll(".btn").forEach(x => x.classList.remove("active"));
      b.classList.add("active");
      renderGrowthTab();
    }};
    pBtns.appendChild(b);
  }});
}}

function renderOverview() {{
  const sites = getFilteredSites();
  const count = sites.length;
  const meanSvi = count ? (sites.reduce((a, b) => a + b.store_viability_index, 0) / count) : 0;
  const totalTurnover = sites.reduce((a, b) => a + b.estimated_annual_turnover_aud, 0);
  const avgFootfall = count ? (sites.reduce((a, b) => a + b.avg_hourly_footfall, 0) / count) : 0;
  const criticalCount = sites.filter(s => s.max_cannibalization_risk >= 65).length;

  document.getElementById("overviewKpis").innerHTML = `
    <div class="kpi-card">
      <div class="kpi-label">Active Catchments</div>
      <div class="kpi-val">${{count}} <span style="font-size:0.9rem;color:var(--muted);">/ 58</span></div>
      <div class="kpi-sub">Total volume studied: 151.85M</div>
    </div>
    <div class="kpi-card emerald">
      <div class="kpi-label">Mean Viability (SVI)</div>
      <div class="kpi-val">${{meanSvi.toFixed(1)}}</div>
      <div class="kpi-sub">Top score: 83.72 (Flinders La-Swanston)</div>
    </div>
    <div class="kpi-card gold">
      <div class="kpi-label">Est. Annual Sales</div>
      <div class="kpi-val">${{fmtAUD(totalTurnover)}}</div>
      <div class="kpi-sub">Across selected precincts (AUD)</div>
    </div>
    <div class="kpi-card indigo">
      <div class="kpi-label">Mean Hourly Traffic</div>
      <div class="kpi-val">${{avgFootfall.toFixed(0)}}</div>
      <div class="kpi-sub">Peak CBD hour: 17:00 (1,430 pax/hr)</div>
    </div>
    <div class="kpi-card rose">
      <div class="kpi-label">High Conflict Nodes</div>
      <div class="kpi-val">${{criticalCount}}</div>
      <div class="kpi-sub">CRI &ge; 65 sister-store overlap risk</div>
    </div>
  `;

  // Hourly Chart SVG
  const svg = document.getElementById("hourlyChart");
  const W = 760, H = 260, padL = 48, padR = 16, padT = 18, padB = 34;
  const plotW = W - padL - padR, plotH = H - padT - padB;
  const maxVal = Math.max(...DATA.hourly.map(d => d.mean_footfall), 100);
  const barW = plotW / DATA.hourly.length - 6;

  let svgHtml = "";
  for (let i = 0; i <= 4; i++) {{
    const y = padT + (plotH * i / 4);
    const val = Math.round(maxVal * (1 - i / 4));
    svgHtml += `<line x1="${{padL}}" y1="${{y}}" x2="${{W - padR}}" y2="${{y}}" stroke="#334155" stroke-dasharray="3,4" stroke-width="1"/>`;
    svgHtml += `<text x="${{padL - 8}}" y="${{y + 4}}" fill="#94a3b8" font-size="11" text-anchor="end">${{val}}</text>`;
  }}

  DATA.hourly.forEach((d, idx) => {{
    const x = padL + idx * (plotW / DATA.hourly.length) + 3;
    const h = (d.mean_footfall / maxVal) * plotH;
    const y = padT + plotH - h;
    const isPeak = (d.time === 13 || d.time === 17 || d.time === 12);
    const fill = isPeak ? "#f59e0b" : (d.time >= 11 && d.time <= 18 ? "#38bdf8" : "#1e3a5f");
    svgHtml += `<rect x="${{x}}" y="${{y}}" width="${{barW}}" height="${{h}}" rx="3" fill="${{fill}}"
      style="cursor:pointer;"
      onmouseenter="document.getElementById('hourlyHoverText').innerHTML='Hour <strong>${{String(d.time).padStart(2,'0')}}:00</strong>: Avg <strong>${{d.mean_footfall.toFixed(1)}}</strong> pedestrians/hr (Total volume: ${{fmtNum(d.total_volume)}})'"
      />`;
    if (d.time % 2 === 0 || d.time === 17 || d.time === 13) {{
      svgHtml += `<text x="${{x + barW/2}}" y="${{H - 12}}" fill="#94a3b8" font-size="11" text-anchor="middle">${{String(d.time).padStart(2,'0')}}</text>`;
    }}
  }});
  svg.innerHTML = svgHtml;

  // Precinct Leaderboard Bars
  const pBars = document.getElementById("precinctBars");
  pBars.innerHTML = DATA.precincts
    .slice()
    .sort((a, b) => b.mean_store_viability_index - a.mean_store_viability_index)
    .map(p => {{
      const active = currentPrecinct === "ALL" || currentPrecinct === p.precinct_name;
      const color = p.mean_store_viability_index >= 65 ? "var(--emerald)" : (p.mean_store_viability_index >= 44 ? "var(--sky)" : "var(--gold)");
      return `
        <div class="bar-row" style="opacity:${{active ? 1 : 0.35}}">
          <div class="bar-meta">
            <span><strong>${{p.precinct_name}}</strong> (${{p.active_sensor_count}} sites)</span>
            <span>SVI <strong>${{p.mean_store_viability_index.toFixed(1)}}</strong> &bull; PPI ${{p.landlord_pricing_power_index.toFixed(1)}} &bull; ${{fmtAUD(p.total_precinct_annual_gmv_aud)}}</span>
          </div>
          <div class="bar-track"><div class="bar-fill" style="width:${{p.mean_store_viability_index}}%; background:${{color}};"></div></div>
        </div>
      `;
    }}).join("");

  // Executive Decision Counts
  const decCounts = {{}};
  sites.forEach(s => {{
    decCounts[s.executive_decision] = (decCounts[s.executive_decision] || 0) + 1;
  }});
  const dBars = document.getElementById("decisionBars");
  dBars.innerHTML = Object.entries(decCounts)
    .sort((a, b) => b[1] - a[1])
    .map(([label, cnt]) => {{
      const pct = count ? (cnt / count * 100) : 0;
      const color = label.includes("Tier 1") ? "var(--emerald)" : (label.includes("Strategic") ? "var(--sky)" : (label.includes("Hazard") ? "var(--rose)" : "var(--gold)"));
      return `
        <div class="bar-row">
          <div class="bar-meta"><span>${{label}}</span><span><strong>${{cnt}}</strong> sites (${{pct.toFixed(0)}}%)</span></div>
          <div class="bar-track"><div class="bar-fill" style="width:${{pct}}%; background:${{color}};"></div></div>
        </div>
      `;
    }}).join("");

  // Mini Top Table
  document.getElementById("topSitesMiniTable").innerHTML = sites.slice(0, 8).map(s => `
    <tr onclick="jumpToSite(${{s.sensor_id}})">
      <td>#${{s.rank}}</td>
      <td><strong>${{s.sensor_name}}</strong></td>
      <td><span class="badge ${{s.store_viability_index >= 75 ? 'badge-emerald' : 'badge-sky'}}">${{s.store_viability_index.toFixed(1)}}</span></td>
      <td>${{s.primary_recommended_tenant}}</td>
      <td>${{fmtAUD(s.estimated_annual_turnover_aud)}}</td>
    </tr>
  `).join("");
}}

function jumpToSite(sensorId) {{
  selectedSensorId = sensorId;
  const mapBtn = document.querySelectorAll(".tab-btn")[1];
  switchTab("mapfinder", mapBtn);
  renderInspector(DATA.sites.find(s => s.sensor_id === sensorId));
}}

function renderMap() {{
  const svg = document.getElementById("cbdMapSvg");
  const allSites = DATA.sites;
  const visibleIds = new Set(getFilteredSites().map(s => s.sensor_id));
  const lats = allSites.map(s => s.latitude);
  const lons = allSites.map(s => s.longitude);
  const minLat = Math.min(...lats) - 0.0018, maxLat = Math.max(...lats) + 0.0018;
  const minLon = Math.min(...lons) - 0.0025, maxLon = Math.max(...lons) + 0.0025;

  const W = 760, H = 440, pad = 28;
  const toX = lon => pad + ((lon - minLon) / (maxLon - minLon)) * (W - 2 * pad);
  const toY = lat => H - pad - ((lat - minLat) / (maxLat - minLat)) * (H - 2 * pad);

  let html = "";
  // Subtle spatial coordinate grid
  for (let i = 1; i < 6; i++) {{
    const gx = pad + (W - 2 * pad) * i / 6;
    const gy = pad + (H - 2 * pad) * i / 6;
    html += `<line x1="${{gx}}" y1="${{pad}}" x2="${{gx}}" y2="${{H-pad}}" stroke="#1e293b" stroke-width="1"/>`;
    html += `<line x1="${{pad}}" y1="${{gy}}" x2="${{W-pad}}" y2="${{gy}}" stroke="#1e293b" stroke-width="1"/>`;
  }}

  // Landmarks helper labels
  html += `<text x="${{toX(144.965)}}" y="${{pad - 8}}" fill="#64748b" font-size="11" text-anchor="middle">North: Lygon / Melbourne Central Corridor</text>`;
  html += `<text x="${{toX(144.965)}}" y="${{H - 8}}" fill="#64748b" font-size="11" text-anchor="middle">South: Flinders St &amp; Southbank Yarra Waterfront</text>`;

  // Critical cannibalization lines
  if (document.getElementById("chkConflicts").checked) {{
    const siteMap = Object.fromEntries(allSites.map(s => [s.sensor_id, s]));
    DATA.conflicts.filter(c => c.cannibalization_risk_index >= 55).forEach(c => {{
      const a = siteMap[c.sensor_a_id], b = siteMap[c.sensor_b_id];
      if (a && b && (visibleIds.has(a.sensor_id) || visibleIds.has(b.sensor_id))) {{
        html += `<line x1="${{toX(a.longitude)}}" y1="${{toY(a.latitude)}}" x2="${{toX(b.longitude)}}" y2="${{toY(b.latitude)}}" stroke="#f43f5e" stroke-width="2.2" stroke-dasharray="4,3" opacity="0.85"/>`;
      }}
    }});
  }}

  const showWS = document.getElementById("chkWhiteSpace").checked;
  allSites.forEach(s => {{
    const x = toX(s.longitude), y = toY(s.latitude);
    const active = visibleIds.has(s.sensor_id);
    const r = Math.max(5.5, Math.min(16, 4.5 + Math.sqrt(s.avg_hourly_footfall) / 4.2));
    const color = TIER_COLORS[s.viability_tier] || "#64748b";
    const isSelected = s.sensor_id === selectedSensorId;

    if (showWS && active && s.market_saturation_tier === "Underserved White-Space Opportunity") {{
      html += `<circle cx="${{x}}" cy="${{y}}" r="${{r + 6}}" fill="none" stroke="#34d399" stroke-width="2" stroke-dasharray="3,2"/>`;
    }}
    if (isSelected) {{
      html += `<circle cx="${{x}}" cy="${{y}}" r="${{r + 7}}" fill="none" stroke="#ffffff" stroke-width="2.5"/>`;
    }}

    html += `<circle cx="${{x}}" cy="${{y}}" r="${{r}}" fill="${{color}}" opacity="${{active ? 0.92 : 0.16}}"
      stroke="#0b1120" stroke-width="1.5" style="cursor:pointer;"
      onclick="selectSite(${{s.sensor_id}})"
      onmouseenter="showMapTip(event, ${{s.sensor_id}})"
      onmouseleave="hideMapTip()"/>`;
  }});

  svg.innerHTML = html;

  const activeSite = allSites.find(s => s.sensor_id === selectedSensorId) || getFilteredSites()[0];
  if (activeSite) renderInspector(activeSite);
}}

function selectSite(sensorId) {{
  selectedSensorId = sensorId;
  renderMap();
}}

function showMapTip(evt, sensorId) {{
  const s = DATA.sites.find(x => x.sensor_id === sensorId);
  if (!s) return;
  const tip = document.getElementById("mapTooltip");
  tip.innerHTML = `<strong>${{s.sensor_name}}</strong><br>SVI: <b>${{s.store_viability_index}}</b> &bull; ${{s.avg_hourly_footfall.toFixed(0)}} pax/hr<br><span style="color:#94a3b8;">${{s.precinct_name}}</span>`;
  const rect = document.querySelector(".map-wrap").getBoundingClientRect();
  tip.style.left = (evt.clientX - rect.left + 12) + "px";
  tip.style.top = (evt.clientY - rect.top - 10) + "px";
  tip.style.display = "block";
}}

function hideMapTip() {{
  document.getElementById("mapTooltip").style.display = "none";
}}

function renderInspector(s) {{
  if (!s) return;
  document.getElementById("inspectorTitle").textContent = s.sensor_name;
  const b = document.getElementById("inspectorBadge");
  b.textContent = "Rank #" + s.rank + " • SVI " + s.store_viability_index.toFixed(1);
  b.className = "badge " + (s.store_viability_index >= 80 ? "badge-gold" : (s.store_viability_index >= 60 ? "badge-emerald" : "badge-sky"));

  document.getElementById("siteInspectorBody").innerHTML = `
    <div class="inspector-row"><span class="inspector-key">Retail Precinct</span><span class="inspector-val">${{s.precinct_name}}</span></div>
    <div class="inspector-row"><span class="inspector-key">Best Tenant Match</span><span class="inspector-val" style="color:var(--sky);">${{s.primary_recommended_tenant}}</span></div>
    <div class="inspector-row"><span class="inspector-key">Mean Hourly Footfall</span><span class="inspector-val">${{s.avg_hourly_footfall.toFixed(0)}} pedestrians/hr</span></div>
    <div class="inspector-row"><span class="inspector-key">Est. Annual Turnover</span><span class="inspector-val" style="color:var(--emerald);">${{fmtAUD(s.estimated_annual_turnover_aud)}}</span></div>
    <div class="inspector-row"><span class="inspector-key">Lease Structure Advice</span><span class="inspector-val">${{s.recommended_lease_structure}}</span></div>
    <div class="inspector-row"><span class="inspector-key">Break-Even Footfall</span><span class="inspector-val">${{Number(s.break_even_hourly_footfall || 0).toFixed(0)}} pax/hr</span></div>
    <div class="inspector-row"><span class="inspector-key">Cannibalization Alert</span><span class="inspector-val">${{s.cannibalization_alert}} (${{s.max_cannibalization_risk}})</span></div>
    <div class="inspector-row"><span class="inspector-key">White-Space / Saturation</span><span class="inspector-val">${{s.market_saturation_tier}} (WSOI: ${{s.white_space_opportunity_index}})</span></div>
    <div class="inspector-row"><span class="inspector-key">Daily Staffing Need</span><span class="inspector-val">Peak ${{s.peak_shift_fte}} staff &bull; ${{s.total_daily_staff_hours}} hrs/day</span></div>
    <div class="inspector-row"><span class="inspector-key">Executive Decision</span><span class="inspector-val">${{s.executive_decision}}</span></div>
  `;
}}

function renderSiteTable() {{
  const query = document.getElementById("siteSearchInput").value.trim().toLowerCase();
  const tierVal = document.getElementById("tierFilter").value;
  const tenantVal = document.getElementById("tenantFilter").value;

  const filtered = getFilteredSites().filter(s => {{
    const matchText = !query || s.sensor_name.toLowerCase().includes(query) || s.precinct_name.toLowerCase().includes(query);
    const matchTier = tierVal === "ALL" || s.viability_tier === tierVal;
    const matchTenant = tenantVal === "ALL" || s.primary_recommended_tenant === tenantVal;
    return matchText && matchTier && matchTenant;
  }});

  document.getElementById("tableCountBadge").textContent = "Showing " + filtered.length + " locations";
  document.getElementById("masterSiteTableBody").innerHTML = filtered.map(s => {{
    const alertCls = s.cannibalization_alert.includes("High") ? "badge-rose" : (s.cannibalization_alert.includes("Moderate") ? "badge-gold" : "badge-emerald");
    return `
      <tr onclick="selectSite(${{s.sensor_id}})">
        <td>#${{s.rank}}</td>
        <td><strong>${{s.sensor_name}}</strong></td>
        <td>${{s.precinct_name}}</td>
        <td><strong>${{s.store_viability_index.toFixed(1)}}</strong></td>
        <td>${{s.avg_hourly_footfall.toFixed(0)}}</td>
        <td>${{s.primary_recommended_tenant}}</td>
        <td>${{fmtAUD(s.estimated_annual_turnover_aud)}}</td>
        <td><span class="badge ${{alertCls}}">${{s.cannibalization_alert}}</span></td>
        <td>${{s.executive_decision}}</td>
      </tr>
    `;
  }}).join("");
}}

function selectScenario(mode, cardEl) {{
  currentScenario = mode;
  document.querySelectorAll(".scenario-card").forEach(c => c.classList.remove("active"));
  cardEl.classList.add("active");
  renderRiskTab();
}}

function renderRiskTab() {{
  const sites = getFilteredSites();
  const fieldMap = {{
    baseline: {{ col: "baseline_monthly_turnover_aud", delta: null, title: "Normal Baseline" }},
    weather: {{ col: "weather_shock_turnover_aud", delta: "weather_shock_delta_pct", title: "Heavy Rain Shock" }},
    holiday: {{ col: "holiday_surge_turnover_aud", delta: "holiday_surge_delta_pct", title: "Holiday Shopping Surge" }},
    strike: {{ col: "transit_strike_turnover_aud", delta: "transit_strike_delta_pct", title: "Transit Disruption" }}
  }};
  const cfg = fieldMap[currentScenario];

  const baseSum = sites.reduce((a, b) => a + b.baseline_monthly_turnover_aud, 0);
  const simSum = sites.reduce((a, b) => a + b[cfg.col], 0);
  const netDeltaPct = baseSum ? ((simSum - baseSum) / baseSum * 100) : 0;
  const resilientCnt = sites.filter(s => s.resilience_tier.includes("High")).length;
  const vulnerableCnt = sites.filter(s => s.resilience_tier.includes("Vulnerable")).length;

  document.getElementById("scenarioKpis").innerHTML = `
    <div class="kpi-card">
      <div class="kpi-label">Scenario Mode</div>
      <div class="kpi-val" style="font-size:1.25rem;">${{cfg.title}}</div>
      <div class="kpi-sub">Testing ${{sites.length}} active sites</div>
    </div>
    <div class="kpi-card emerald">
      <div class="kpi-label">Simulated Monthly Sales</div>
      <div class="kpi-val">${{fmtAUD(simSum)}}</div>
      <div class="kpi-sub">Baseline: ${{fmtAUD(baseSum)}} / month</div>
    </div>
    <div class="kpi-card ${{netDeltaPct >= 0 ? 'emerald' : 'rose'}}">
      <div class="kpi-label">Net Revenue Impact</div>
      <div class="kpi-val">${{netDeltaPct >= 0 ? '+' : ''}}${{netDeltaPct.toFixed(1)}}%</div>
      <div class="kpi-sub">${{fmtAUD(simSum - baseSum)}} monthly shift</div>
    </div>
    <div class="kpi-card gold">
      <div class="kpi-label">Shock-Resilient / Vulnerable</div>
      <div class="kpi-val">${{resilientCnt}} <span style="font-size:0.95rem;color:var(--muted);">vs</span> ${{vulnerableCnt}}</div>
      <div class="kpi-sub">All-weather indoor vs exposed nodes</div>
    </div>
  `;

  document.getElementById("scenarioTableBody").innerHTML = sites.slice().sort((a, b) => b[cfg.col] - a[cfg.col]).slice(0, 15).map(s => {{
    const pct = cfg.delta ? s[cfg.delta] : 0;
    const badgeCls = pct > 0 ? "badge-emerald" : (pct < 0 ? "badge-rose" : "badge-slate");
    return `
      <tr>
        <td><strong>${{s.sensor_name}}</strong></td>
        <td>${{fmtAUD(s.baseline_monthly_turnover_aud)}}</td>
        <td><strong>${{fmtAUD(s[cfg.col])}}</strong></td>
        <td><span class="badge ${{badgeCls}}">${{pct > 0 ? '+' : ''}}${{pct}}%</span></td>
        <td>${{s.resilience_tier}}</td>
      </tr>
    `;
  }}).join("");

  document.getElementById("conflictsTableBody").innerHTML = DATA.conflicts.slice(0, 10).map(c => `
    <tr>
      <td><strong>${{c.sensor_a_name}}</strong></td>
      <td>${{c.sensor_b_name}}</td>
      <td>${{c.distance_meters}}m</td>
      <td><span class="badge ${{c.cannibalization_risk_index >= 65 ? 'badge-rose' : 'badge-gold'}}">${{c.cannibalization_risk_index}}</span></td>
      <td>${{c.risk_tier}}</td>
    </tr>
  `).join("");
}}

function renderGrowthTab() {{
  const stores = DATA.portfolios.filter(p => p.portfolio_plan === selectedPortfolio);
  const totalGmv = stores.reduce((a, b) => a + b.estimated_annual_turnover_aud, 0);
  const meanSvi = stores.length ? stores.reduce((a, b) => a + b.store_viability_index, 0) / stores.length : 0;
  const precincts = new Set(stores.map(s => s.precinct_name)).size;

  document.getElementById("portfolioKpis").innerHTML = `
    <div class="kpi-card emerald">
      <div class="kpi-label">Selected Stores</div>
      <div class="kpi-val">${{stores.length}}</div>
      <div class="kpi-sub">Zero overlap (&ge;350m safe distance)</div>
    </div>
    <div class="kpi-card gold">
      <div class="kpi-label">Projected Network Sales</div>
      <div class="kpi-val">${{fmtAUD(totalGmv)}}</div>
      <div class="kpi-sub">Combined annual turnover (AUD)</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Portfolio Mean SVI</div>
      <div class="kpi-val">${{meanSvi.toFixed(1)}}</div>
      <div class="kpi-sub">Covering ${{precincts}} distinct CBD precincts</div>
    </div>
  `;

  document.getElementById("portfolioTableBody").innerHTML = stores.map(st => `
    <tr>
      <td><strong>#${{st.store_sequence_rank}}</strong></td>
      <td><strong>${{st.sensor_name}}</strong></td>
      <td>${{st.precinct_name}}</td>
      <td><span class="badge badge-emerald">${{st.store_viability_index.toFixed(1)}}</span></td>
      <td>${{Number(st.avg_hourly_footfall).toFixed(0)}} pax/hr</td>
      <td><strong>${{fmtAUD(st.estimated_annual_turnover_aud)}}</strong></td>
    </tr>
  `).join("");

  document.getElementById("whitespaceTableBody").innerHTML = DATA.whitespaceTop.map(w => `
    <tr>
      <td><strong>${{w.sensor_name}}</strong></td>
      <td>${{w.precinct_name}}</td>
      <td><span class="badge badge-emerald">${{w.white_space_opportunity_index}}</span></td>
      <td>${{w.proximate_competitors_350m}} nearby</td>
      <td>${{w.max_overlap_cri}}</td>
    </tr>
  `).join("");

  const sites = getFilteredSites();
  document.getElementById("staffingTableBody").innerHTML = sites.slice().sort((a, b) => b.total_daily_staff_hours - a.total_daily_staff_hours).slice(0, 12).map(s => `
    <tr>
      <td><strong>${{s.sensor_name}}</strong></td>
      <td>${{s.morning_shift_fte}} / ${{s.midday_shift_fte}} / ${{s.evening_shift_fte}} / ${{s.late_night_shift_fte}}</td>
      <td><strong>${{s.peak_shift_fte}} FTE</strong></td>
      <td>${{s.total_daily_staff_hours}} hrs</td>
      <td>${{s.staffing_deployment_model}}</td>
    </tr>
  `).join("");
}}

function renderAll() {{
  renderOverview();
  renderMap();
  renderSiteTable();
  renderRiskTab();
  renderGrowthTab();
}}

initDropdowns();
renderAll();
</script>
</body>
</html>
"""

    with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[OK] Exported standalone interactive MID review dashboard -> {OUTPUT_HTML}")
    print("=" * 70)


if __name__ == "__main__":
    build_mid_review_dashboard()
