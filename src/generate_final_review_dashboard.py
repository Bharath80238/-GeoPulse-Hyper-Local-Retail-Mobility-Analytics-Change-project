"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Interactive Final Review Executive Presentation Dashboard Generator (Colored Multi-Page Edition)
Author: Amit Prajapati (Member 3 - Spatial Mobility & Retail Catchment Analyst)
Role: Member 3 - Infotact Batch 22.1
"""

import json
import os
import sys
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.dashboard_data_loader import REPORTS_DIR, _read_json_safe, load_dashboard_bundle

OUTPUT_HTML = os.path.join(REPORTS_DIR, "geopulse_final_review_dashboard.html")

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>GeoPulse | Final Review Executive Pages</title>
<style>
  :root {
    --bg: #070d1a;
    --surface: #0e1629;
    --sidebar: #0b1222;
    --card: #142036;
    --card-2: #192844;
    --border: #253655;
    --text: #f8fafc;
    --muted: #94a3b8;
    --sky: #38bdf8;
    --emerald: #10b981;
    --gold: #f59e0b;
    --rose: #fb7185;
    --violet: #a78bfa;
    --cyan: #22d3ee;
    --page-accent: #38bdf8;
    --page-glow: rgba(56, 189, 248, 0.22);
    --shadow: 0 12px 30px rgba(2, 6, 23, 0.48);
    --chart-grid: rgba(148, 163, 184, 0.14);
  }
  [data-theme="light"] {
    --bg: #eef4fb;
    --surface: #ffffff;
    --sidebar: #f8fbff;
    --card: #ffffff;
    --card-2: #f8fafc;
    --border: #cbd5e1;
    --text: #0f172a;
    --muted: #475569;
    --sky: #0284c7;
    --emerald: #059669;
    --gold: #d97706;
    --rose: #e11d48;
    --violet: #7c3aed;
    --cyan: #0891b2;
    --shadow: 0 10px 24px rgba(15, 23, 42, 0.08);
    --chart-grid: rgba(100, 116, 139, 0.18);
  }

  * { box-sizing: border-box; margin: 0; padding: 0; font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Roboto, Arial, sans-serif; }
  body { background: var(--bg); color: var(--text); min-height: 100vh; line-height: 1.5; transition: background 0.22s, color 0.22s; }

  /* Top Sticky Command Bar */
  .topbar {
    position: sticky; top: 0; z-index: 70;
    background: var(--surface); border-bottom: 1px solid var(--border);
    padding: 11px 22px; box-shadow: var(--shadow);
  }
  .topbar-row {
    max-width: 1580px; margin: 0 auto;
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
  }
  .brand { display: flex; align-items: center; gap: 12px; }
  .logo-badge {
    width: 42px; height: 42px; border-radius: 12px;
    background: linear-gradient(135deg, #0ea5e9, #10b981, #8b5cf6);
    display: grid; place-items: center; font-weight: 900; font-size: 1.05rem; color: #fff;
    box-shadow: 0 4px 18px rgba(14, 165, 233, 0.35); flex-shrink: 0;
  }
  .brand h1 { font-size: 1.06rem; font-weight: 800; letter-spacing: -0.01em; }
  .brand p { font-size: 0.76rem; color: var(--muted); }

  .controls { display: flex; flex-wrap: wrap; align-items: center; gap: 7px; }
  select, input[type="text"] {
    background: var(--bg); border: 1px solid var(--border); color: var(--text);
    padding: 7px 10px; border-radius: 8px; font-size: 0.81rem; outline: none;
  }
  select:focus, input[type="text"]:focus { border-color: var(--page-accent); }
  .btn {
    border: 1px solid var(--border); background: var(--card); color: var(--text);
    padding: 7px 12px; border-radius: 9px; font-size: 0.79rem; font-weight: 700;
    cursor: pointer; transition: all 0.16s ease; white-space: nowrap;
  }
  .btn:hover { border-color: var(--page-accent); color: var(--page-accent); transform: translateY(-1px); }
  .btn.active { background: var(--page-accent); border-color: var(--page-accent); color: #fff; box-shadow: 0 4px 14px var(--page-glow); }

  /* Multi-Color Pill Tabs Strip */
  .nav-wrap { background: var(--surface); border-bottom: 1px solid var(--border); padding: 9px 22px; }
  .nav-tabs {
    max-width: 1580px; margin: 0 auto; display: flex; gap: 8px; overflow-x: auto; align-items: center;
  }
  .tab-btn {
    --tc: #38bdf8;
    display: inline-flex; align-items: center; gap: 8px;
    background: var(--card); border: 1px solid var(--border); color: var(--muted);
    font-size: 0.83rem; font-weight: 700; padding: 8px 14px; border-radius: 11px;
    cursor: pointer; white-space: nowrap; transition: all 0.18s ease;
    border-top: 3px solid var(--tc);
  }
  .tab-btn[data-tab="overview"] { --tc: #38bdf8; }
  .tab-btn[data-tab="map"]      { --tc: #10b981; }
  .tab-btn[data-tab="finance"]  { --tc: #a78bfa; }
  .tab-btn[data-tab="risk"]     { --tc: #fb7185; }
  .tab-btn[data-tab="growth"]   { --tc: #f59e0b; }
  .tab-btn[data-tab="proof"]    { --tc: #22d3ee; }

  .tab-dot { width: 9px; height: 9px; border-radius: 999px; background: var(--tc); box-shadow: 0 0 8px var(--tc); }
  .tab-btn:hover { color: var(--text); border-color: var(--tc); transform: translateY(-1px); }
  .tab-btn.active {
    background: linear-gradient(135deg, var(--tc), rgba(15, 23, 42, 0.25));
    background-color: var(--tc);
    color: #ffffff; border-color: var(--tc);
    box-shadow: 0 6px 18px color-mix(in srgb, var(--tc) 38%, transparent);
  }
  .tab-btn.active .tab-dot { background: #ffffff; box-shadow: none; }

  /* App Shell: Left Sidebar Pages + Main Stage */
  .shell {
    max-width: 1580px; margin: 0 auto;
    display: grid; grid-template-columns: 260px 1fr; gap: 20px; padding: 20px 22px 54px;
    align-items: start;
  }
  @media (max-width: 1160px) {
    .shell { grid-template-columns: 1fr; }
    .sidebar { display: none; }
    .shell.show-sidebar .sidebar { display: block; }
  }

  .sidebar {
    position: sticky; top: 132px;
    background: var(--sidebar); border: 1px solid var(--border); border-radius: 16px;
    padding: 14px; box-shadow: var(--shadow);
  }
  .side-title {
    font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.08em;
    color: var(--muted); font-weight: 800; margin-bottom: 10px;
    display: flex; justify-content: space-between; align-items: center;
  }
  .page-nav-item {
    --pc: #38bdf8;
    width: 100%; text-align: left; background: var(--card); border: 1px solid var(--border);
    border-left: 4px solid var(--pc); border-radius: 11px; padding: 10px 11px; margin-bottom: 8px;
    cursor: pointer; transition: all 0.16s ease; color: var(--text); display: flex; gap: 10px; align-items: flex-start;
  }
  .page-nav-item:hover { background: var(--card-2); transform: translateX(2px); border-color: var(--pc); }
  .page-nav-item.active {
    background: linear-gradient(90deg, color-mix(in srgb, var(--pc) 22%, transparent), var(--card));
    border-color: var(--pc);
    box-shadow: 0 6px 16px color-mix(in srgb, var(--pc) 24%, transparent);
  }
  .page-num {
    width: 26px; height: 26px; border-radius: 8px; background: color-mix(in srgb, var(--pc) 22%, transparent);
    color: var(--pc); font-size: 0.76rem; font-weight: 900; display: grid; place-items: center; flex-shrink: 0;
  }
  .page-nav-item.active .page-num { background: var(--pc); color: #fff; }
  .page-meta strong { display: block; font-size: 0.83rem; line-height: 1.25; }
  .page-meta span { font-size: 0.72rem; color: var(--muted); display: block; margin-top: 2px; }

  .side-mini-box {
    margin-top: 10px; padding: 11px; border-radius: 11px; background: var(--card);
    border: 1px solid var(--border); font-size: 0.76rem;
  }

  /* Page Stage & Dynamic Colored Page Header */
  .main-stage { min-width: 0; }
  .tab-panel { display: none; }
  .tab-panel.active { display: block; animation: slideUp 0.24s ease; }
  @keyframes slideUp { from { opacity: 0; transform: translateY(7px); } to { opacity: 1; transform: translateY(0); } }

  .page-banner {
    --ba: #38bdf8;
    border-radius: 16px; padding: 18px 22px; margin-bottom: 18px;
    border: 1px solid color-mix(in srgb, var(--ba) 45%, var(--border));
    background: linear-gradient(125deg, color-mix(in srgb, var(--ba) 20%, var(--card)), var(--card) 68%);
    box-shadow: var(--shadow);
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 14px;
  }
  .page-chip {
    display: inline-flex; align-items: center; gap: 6px; padding: 3px 10px; border-radius: 999px;
    font-size: 0.71rem; font-weight: 800; letter-spacing: 0.06em; text-transform: uppercase;
    background: var(--ba); color: #ffffff; margin-bottom: 6px;
  }
  .page-banner h2 { font-size: 1.22rem; font-weight: 800; letter-spacing: -0.01em; }
  .page-banner p { font-size: 0.84rem; color: var(--muted); margin-top: 2px; max-width: 780px; }

  .pager-bar {
    margin-top: 20px; padding: 12px 16px; border-radius: 13px;
    background: var(--card); border: 1px solid var(--border);
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px;
  }
  .pager-dots { display: flex; gap: 7px; align-items: center; }
  .pager-dot {
    width: 11px; height: 11px; border-radius: 999px; border: none; cursor: pointer;
    background: var(--border); transition: all 0.16s ease;
  }
  .pager-dot.active { width: 28px; background: var(--page-accent); }

  /* Speaker Cues */
  .cue-banner {
    display: none; margin-bottom: 16px; padding: 13px 16px; border-radius: 12px;
    background: linear-gradient(90deg, rgba(16, 185, 129, 0.16), rgba(56, 189, 248, 0.14));
    border: 1px solid rgba(16, 185, 129, 0.45); color: var(--text); font-size: 0.88rem;
  }
  .cue-banner strong { color: var(--emerald); }
  .cue-banner.visible { display: flex; align-items: flex-start; gap: 10px; }

  .proof-pills { display: flex; flex-wrap: wrap; gap: 7px; }
  .pill {
    display: inline-flex; align-items: center; gap: 5px;
    padding: 4px 10px; border-radius: 999px; font-size: 0.74rem; font-weight: 700;
    border: 1px solid var(--border); background: var(--card);
  }
  .pill.sky { color: var(--sky); border-color: rgba(56, 189, 248, 0.45); background: rgba(56, 189, 248, 0.1); }
  .pill.emerald { color: var(--emerald); border-color: rgba(16, 185, 129, 0.45); background: rgba(16, 185, 129, 0.12); }
  .pill.gold { color: var(--gold); border-color: rgba(245, 158, 11, 0.45); background: rgba(245, 158, 11, 0.12); }
  .pill.rose { color: var(--rose); border-color: rgba(251, 113, 133, 0.45); background: rgba(251, 113, 133, 0.12); }
  .pill.violet { color: var(--violet); border-color: rgba(167, 139, 250, 0.45); background: rgba(167, 139, 250, 0.12); }
  .pill.cyan { color: var(--cyan); border-color: rgba(34, 211, 238, 0.45); background: rgba(34, 211, 238, 0.12); }

  /* Vibrant Colored KPI Cards */
  .kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(185px, 1fr)); gap: 13px; margin-bottom: 16px; }
  .kpi-card {
    --kc: #38bdf8;
    background: linear-gradient(155deg, color-mix(in srgb, var(--kc) 13%, var(--card)), var(--card) 72%);
    border: 1px solid color-mix(in srgb, var(--kc) 36%, var(--border));
    border-radius: 14px; padding: 14px 16px; box-shadow: var(--shadow);
    position: relative; overflow: hidden; transition: transform 0.15s ease;
  }
  .kpi-card:hover { transform: translateY(-2px); }
  .kpi-card::before { content: ""; position: absolute; top: 0; left: 0; right: 0; height: 4px; background: var(--kc); }
  .kpi-card.emerald { --kc: #10b981; }
  .kpi-card.gold { --kc: #f59e0b; }
  .kpi-card.rose { --kc: #fb7185; }
  .kpi-card.violet { --kc: #a78bfa; }
  .kpi-card.cyan { --kc: #22d3ee; }
  .kpi-top { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
  .kpi-icon {
    width: 28px; height: 28px; border-radius: 8px; display: grid; place-items: center; font-size: 0.88rem;
    background: color-mix(in srgb, var(--kc) 22%, transparent); color: var(--kc); font-weight: 800;
  }
  .kpi-label { font-size: 0.71rem; text-transform: uppercase; letter-spacing: 0.06em; color: var(--muted); font-weight: 700; }
  .kpi-val { font-size: 1.54rem; font-weight: 900; margin-top: 6px; letter-spacing: -0.02em; }
  .kpi-sub { font-size: 0.74rem; color: var(--muted); margin-top: 3px; }

  /* Grids & Cards */
  .grid-2 { display: grid; grid-template-columns: 1.24fr 1fr; gap: 16px; margin-bottom: 16px; }
  .grid-equal { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 16px; }
  .grid-4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 16px; }
  @media (max-width: 1020px) { .grid-2, .grid-equal, .grid-4 { grid-template-columns: 1fr; } }

  .card {
    background: var(--card); border: 1px solid var(--border); border-radius: 15px;
    padding: 17px 19px; box-shadow: var(--shadow);
  }
  .card-head { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; gap: 8px; margin-bottom: 12px; }
  .card-title { font-size: 0.98rem; font-weight: 800; }
  .card-note { font-size: 0.77rem; color: var(--muted); }
  .explain-box {
    margin-top: 10px; padding: 9px 12px; border-radius: 9px; font-size: 0.8rem;
    background: color-mix(in srgb, var(--page-accent) 11%, transparent);
    border-left: 3px solid var(--page-accent); color: var(--text);
  }

  /* Timeline Cards */
  .timeline-card {
    --tc: #38bdf8;
    background: var(--bg); border: 1px solid var(--border); border-top: 3px solid var(--tc);
    border-radius: 11px; padding: 12px 14px;
  }
  .timeline-tag { font-size: 0.71rem; font-weight: 800; text-transform: uppercase; color: var(--tc); }
  .timeline-card h4 { font-size: 0.9rem; margin: 3px 0 4px; }
  .timeline-card p { font-size: 0.77rem; color: var(--muted); }

  /* Progress Bars */
  .bar-row { margin-bottom: 10px; }
  .bar-top { display: flex; justify-content: space-between; font-size: 0.8rem; margin-bottom: 4px; gap: 8px; }
  .bar-track { height: 10px; border-radius: 999px; background: var(--bg); border: 1px solid var(--border); overflow: hidden; }
  .bar-fill { height: 100%; border-radius: 999px; transition: width 0.35s ease; }

  /* Tables */
  .table-wrap { overflow-x: auto; max-height: 410px; overflow-y: auto; border: 1px solid var(--border); border-radius: 11px; }
  table { width: 100%; border-collapse: collapse; font-size: 0.8rem; }
  th {
    position: sticky; top: 0; background: var(--surface); color: var(--muted); font-weight: 700;
    text-align: left; padding: 9px 10px; border-bottom: 1px solid var(--border); white-space: nowrap;
    cursor: pointer; user-select: none;
  }
  th:hover { color: var(--page-accent); }
  td { padding: 8px 10px; border-bottom: 1px solid rgba(148, 163, 184, 0.12); vertical-align: middle; }
  tr.clickable:hover { background: color-mix(in srgb, var(--page-accent) 13%, transparent); cursor: pointer; }
  tr.selected-row { background: rgba(16, 185, 129, 0.18); }

  /* Charts & Maps */
  svg.chart-svg { width: 100%; display: block; overflow: visible; }
  .map-stage {
    position: relative; background: radial-gradient(circle at 50% 45%, rgba(16, 185, 129, 0.08), var(--bg) 72%);
    border: 1px solid var(--border); border-radius: 13px; padding: 10px;
  }
  .lens-group, .scenario-group, .plan-group { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }
  .detail-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; margin-top: 10px; }
  .detail-tile {
    background: var(--bg); border: 1px solid var(--border); border-radius: 10px; padding: 8px 11px;
  }
  .detail-tile span { display: block; font-size: 0.69rem; text-transform: uppercase; color: var(--muted); font-weight: 700; }
  .detail-tile strong { font-size: 0.9rem; }
  .decision-banner {
    margin-top: 12px; padding: 11px 13px; border-radius: 10px; font-weight: 700; font-size: 0.85rem;
    background: rgba(16, 185, 129, 0.14); border: 1px solid rgba(16, 185, 129, 0.45); color: var(--emerald);
  }

  /* Donut & Gauge Helpers */
  .donut-wrap { display: flex; flex-wrap: wrap; gap: 16px; align-items: center; }
  .donut-legend { flex: 1; min-width: 210px; }
  .legend-row { display: flex; justify-content: space-between; align-items: center; font-size: 0.8rem; margin-bottom: 8px; gap: 8px; }
  .legend-swatch { width: 11px; height: 11px; border-radius: 3px; display: inline-block; margin-right: 7px; }

  .tooltip {
    position: fixed; z-index: 120; pointer-events: none; display: none;
    background: var(--surface); color: var(--text); border: 1px solid var(--page-accent);
    border-radius: 10px; padding: 8px 11px; font-size: 0.78rem; box-shadow: var(--shadow); max-width: 280px;
  }
  .audit-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 9px; }
  .audit-item {
    background: var(--bg); border: 1px solid var(--border); border-left: 3px solid var(--emerald);
    border-radius: 9px; padding: 9px 11px; display: flex; justify-content: space-between; align-items: center; gap: 8px; font-size: 0.77rem;
  }

  @media print {
    .topbar, .nav-wrap, .sidebar, .pager-bar, .lens-group, .scenario-group, .plan-group, .btn { display: none !important; }
    .shell { grid-template-columns: 1fr; padding: 0; }
    .tab-panel { display: block !important; page-break-after: always; }
    body { background: #fff; color: #000; }
  }
</style>
</head>
<body>

<div id="tooltip" class="tooltip"></div>

<header class="topbar">
  <div class="topbar-row">
    <div class="brand">
      <div class="logo-badge">GP</div>
      <div>
        <h1>GeoPulse: Final Review Interactive Pages</h1>
        <p>Amit Prajapati (Member 3) &bull; Melbourne CBD Spatial Mobility &amp; Retail Intelligence &bull; 151.85M Footfall Counts</p>
      </div>
    </div>
    <div class="controls">
      <select id="filterPrecinct" aria-label="Filter Precinct"></select>
      <select id="filterTier" aria-label="Filter Viability Tier"></select>
      <input id="filterSearch" type="text" placeholder="Search street / sensor..." />
      <button id="btnReset" class="btn">Reset</button>
      <button id="btnCue" class="btn">Speaker Cues: OFF</button>
      <button id="btnTheme" class="btn">Light Mode</button>
      <button id="btnPrint" class="btn">Print / PDF</button>
    </div>
  </div>
</header>

<nav class="nav-wrap">
  <div class="nav-tabs" id="navTabs">
    <button class="tab-btn active" data-tab="overview"><span class="tab-dot"></span>1. Overview &amp; Impact</button>
    <button class="tab-btn" data-tab="map"><span class="tab-dot"></span>2. Map &amp; Site Finder</button>
    <button class="tab-btn" data-tab="finance"><span class="tab-dot"></span>3. Finance &amp; Forecast</button>
    <button class="tab-btn" data-tab="risk"><span class="tab-dot"></span>4. Risk &amp; Scenarios</button>
    <button class="tab-btn" data-tab="growth"><span class="tab-dot"></span>5. Growth &amp; Operations</button>
    <button class="tab-btn" data-tab="proof"><span class="tab-dot"></span>6. ESG, Future &amp; Proof</button>
  </div>
</nav>

<div class="shell" id="appShell">
  <aside class="sidebar">
    <div class="side-title">
      <span>Presentation Pages (1&ndash;6)</span>
      <span id="sidePageCount">1 / 6</span>
    </div>
    <div id="sidebarPages"></div>
    <div class="side-mini-box">
      <strong style="color:var(--emerald); display:block; margin-bottom:4px;">Verified Final Status</strong>
      <div style="color:var(--muted); line-height:1.45;">
        &bull; 58 Active Retail Catchments<br/>
        &bull; $228.08M Reconciled Sales<br/>
        &bull; 32 / 32 Datasets Audited PASS<br/>
        &bull; 51 / 51 Unit Tests Passing
      </div>
      <button id="btnJumpTopSite" class="btn" style="width:100%; margin-top:8px;">Inspect #1 Flinders La &rarr;</button>
    </div>
  </aside>

  <main class="main-stage">
    <!-- PAGE 1: OVERVIEW (SKY BLUE) -->
    <section id="tab-overview" class="tab-panel active">
      <div class="page-banner" style="--ba:#38bdf8;">
        <div>
          <span class="page-chip">Page 01 / 06 &bull; Executive Overview</span>
          <h2>High-Level Impact, Daily Footfall Rhythm &amp; Precinct Leaderboard</h2>
          <p>Tell retail executives clearly where pedestrian traffic concentrates, total revenue potential ($228.08M AUD), and the top 12 sites overall.</p>
        </div>
        <div class="proof-pills">
          <span class="pill sky">91 Sensors / 58 Sites</span>
          <span class="pill emerald">32/32 PASS</span>
          <span class="pill gold">$0.00 GMV Drift</span>
        </div>
      </div>

      <div class="cue-banner">
        <strong>Speaker Tip (Page 1):</strong>
        <span>"We analyzed 151.85 million pedestrian counts across Melbourne CBD to rank 58 store locations, model $228.08M in sales, and prove zero financial mismatch across 32 datasets."</span>
      </div>

      <div id="overviewKpis" class="kpi-grid"></div>

      <div class="grid-2">
        <div class="card">
          <div class="card-head">
            <div class="card-title">24-Hour Melbourne CBD Pedestrian Footfall Rhythm</div>
            <div class="card-note">Hover markers for exact hourly traffic</div>
          </div>
          <svg id="hourlyChart" class="chart-svg" viewBox="0 0 680 245"></svg>
          <div class="explain-box">
            <strong>Plain-English Takeaway:</strong> Traffic spikes twice daily &mdash; <strong>Lunch Rush (13:00 at ~1,399 pax/hr)</strong> and <strong>Evening Rush (17:00 at ~1,430 pax/hr)</strong>.
          </div>
        </div>

        <div class="card">
          <div class="card-head">
            <div class="card-title">Commercial Precinct Scoreboard</div>
            <div class="card-note">Store Viability (SVI) &amp; Landlord Pricing Power across 6 districts</div>
          </div>
          <div id="precinctBars"></div>
          <div class="explain-box">
            <strong>Plain-English Takeaway:</strong> <strong>Central Retail Core</strong> leads on street footfall quality (SVI 71.5), while <strong>Southbank</strong> commands top landlord pricing power (80.7).
          </div>
        </div>
      </div>

      <div class="card" style="margin-bottom: 16px;">
        <div class="card-head">
          <div class="card-title">Four-Week GeoPulse Build &amp; Final Expansion</div>
          <div class="card-note">Each milestone builds cleanly onto the previous layer</div>
        </div>
        <div class="grid-4">
          <div class="timeline-card" style="--tc:#38bdf8;">
            <div class="timeline-tag">Week 1 &bull; Hygiene</div>
            <h4>Clean Spatial Foundation</h4>
            <p>Audited 91 sensors, fixed gaps, mapped CBD metric grid, and measured rain drop impact.</p>
          </div>
          <div class="timeline-card" style="--tc:#10b981;">
            <div class="timeline-tag">Week 2 &bull; Core Risk</div>
            <h4>SVI &amp; Overlap Detection</h4>
            <p>Ranked 58 stores (0&ndash;100 SVI), built walk-time zones, and caught 5 critical overlaps (&lt;50m).</p>
          </div>
          <div class="timeline-card" style="--tc:#f59e0b;">
            <div class="timeline-tag">Week 3 &bull; Strategy</div>
            <h4>Rollout &amp; Staffing Plans</h4>
            <p>Built Huff market share, zero-overlap 3/5/8 store expansion plans, and 1,656 shift hours.</p>
          </div>
          <div class="timeline-card" style="--tc:#a78bfa;">
            <div class="timeline-tag">Week 4+ &bull; Full Proof</div>
            <h4>ROI, ESG &amp; 16 Ops Modules</h4>
            <p>Added Q1&ndash;Q4 forecasts, 5-Yr Lease NPV, EV docks, smart lockers, and 51/51 tests.</p>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="card-head">
          <div class="card-title">Top 12 Composite Executive KPI Locations</div>
          <div class="card-note">Click any row to open its full Page 2 Site Scorecard</div>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>KPI Rank</th><th>Location Name</th><th>District</th><th>Composite KPI</th>
                <th>SVI</th><th>5-Yr ROI</th><th>Annual Sales (AUD)</th><th>Best Business Fit</th><th>Action</th>
              </tr>
            </thead>
            <tbody id="overviewTopBody"></tbody>
          </table>
        </div>
      </div>
      <div class="pager-bar" data-page-idx="0"></div>
    </section>

    <!-- PAGE 2: MAP & SITE FINDER (EMERALD GREEN) -->
    <section id="tab-map" class="tab-panel">
      <div class="page-banner" style="--ba:#10b981;">
        <div>
          <span class="page-chip">Page 02 / 06 &bull; Interactive Map &amp; Site Scorecard</span>
          <h2>Melbourne CBD Street Map &amp; Instant Single-Location Deep Dive</h2>
          <p>Switch color lenses to compare Viability, Executive KPI, Green ESG, and Overlap Risk. Click any sensor circle to inspect full store economics.</p>
        </div>
        <span class="pill emerald">58 Interactive Geo-Pins</span>
      </div>

      <div class="cue-banner">
        <strong>Speaker Tip (Page 2):</strong>
        <span>"Click any dot on this Melbourne map to see what shop fits best, yearly revenue, break-even traffic, visitor mix, and lease verdict in seconds."</span>
      </div>

      <div class="grid-2">
        <div class="card">
          <div class="card-head">
            <div class="card-title">Interactive Melbourne CBD Street Sensor Map</div>
            <div class="card-note">Hover or click pins</div>
          </div>
          <div class="lens-group" id="mapLensGroup">
            <button class="btn active" data-lens="svi">Color: Store Viability (SVI)</button>
            <button class="btn" data-lens="kpi">Color: Executive KPI</button>
            <button class="btn" data-lens="esg">Color: Green ESG</button>
            <button class="btn" data-lens="risk">Color: Overlap Risk</button>
          </div>
          <div class="map-stage">
            <svg id="cbdMap" class="chart-svg" viewBox="0 0 700 430"></svg>
          </div>
          <div id="mapLegend" class="card-note" style="margin-top:8px;"></div>
        </div>

        <div class="card">
          <div class="card-head">
            <div class="card-title">Single-Site Executive Scorecard</div>
            <select id="siteSelectDropdown" aria-label="Pick site to inspect"></select>
          </div>
          <div id="siteDetailBox"></div>
        </div>
      </div>

      <div class="card">
        <div class="card-head">
          <div>
            <div class="card-title">Searchable &amp; Sortable Site Directory (<span id="dirCount">58</span> locations)</div>
            <div class="card-note">Click any header to sort &bull; Click any row to load scorecard above</div>
          </div>
          <button id="btnExportCsv" class="btn">Download Filtered CSV</button>
        </div>
        <div class="table-wrap">
          <table>
            <thead id="dirHead">
              <tr>
                <th data-col="leaderboard_rank">KPI #</th>
                <th data-col="sensor_name">Street Location</th>
                <th data-col="precinct_name">Precinct</th>
                <th data-col="store_viability_index">SVI</th>
                <th data-col="executive_composite_kpi">Composite KPI</th>
                <th data-col="estimated_annual_turnover_aud">Annual Sales</th>
                <th data-col="five_year_lease_npv_aud">5-Yr NPV</th>
                <th data-col="payback_period_months">Payback (Mo)</th>
                <th data-col="break_even_hourly_footfall">Break-Even/Hr</th>
                <th data-col="primary_recommended_tenant">Best Fit</th>
                <th data-col="executive_decision">Decision</th>
              </tr>
            </thead>
            <tbody id="dirBody"></tbody>
          </table>
        </div>
      </div>
      <div class="pager-bar" data-page-idx="1"></div>
    </section>

    <!-- PAGE 3: FINANCE & FORECAST (ROYAL VIOLET) -->
    <section id="tab-finance" class="tab-panel">
      <div class="page-banner" style="--ba:#a78bfa;">
        <div>
          <span class="page-chip">Page 03 / 06 &bull; Finance, Seasonal &amp; Lease ROI</span>
          <h2>Five-Year Lease Cashflows, Q1&ndash;Q4 Seasonality &amp; Bargaining Power</h2>
          <p>Prove profitability after fitout CapEx, rent, and labor &mdash; spotlighting Q4 holiday surges, digital screen ad revenue, and rent leverage.</p>
        </div>
        <span class="pill violet">51 / 58 Profitable &bull; 11.1 Mo Median Payback</span>
      </div>

      <div class="cue-banner">
        <strong>Speaker Tip (Page 3):</strong>
        <span>"51 of 58 locations are EBITDA-profitable with an 11.1-month median payback. Q4 drives peak festive sales, while digital signage adds extra ad income."</span>
      </div>

      <div id="financeKpis" class="kpi-grid"></div>

      <div class="grid-equal">
        <div class="card">
          <div class="card-head">
            <div class="card-title">Quarterly Seasonal Sales Forecast (Q1&ndash;Q4)</div>
            <div class="card-note">Color-coded by seasonal intensity</div>
          </div>
          <svg id="quarterChart" class="chart-svg" viewBox="0 0 560 245"></svg>
          <div class="explain-box">
            <strong>Plain-English Takeaway:</strong> Cooler Q3 dips ~21% below the <strong>Q4 Festive Shopping Peak</strong>, guiding smart inventory &amp; seasonal staffing.
          </div>
        </div>

        <div class="card">
          <div class="card-head">
            <div class="card-title">5-Year Lease NPV vs. Annual Sales (Click bubble to inspect)</div>
            <div class="card-note">Green = Strong NPV (&gt;$2M) &bull; Gold = Profitable &bull; Rose = Negative</div>
          </div>
          <svg id="financeScatter" class="chart-svg" viewBox="0 0 560 245"></svg>
        </div>
      </div>

      <div class="grid-2">
        <div class="card">
          <div class="card-head">
            <div class="card-title">Top 12 Investment Leases by 5-Year Discounted NPV</div>
            <div class="card-note">Fitout CapEx, EBITDA, payback speed &amp; DOOH value</div>
          </div>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Location</th><th>Fitout CapEx</th><th>Annual EBITDA</th><th>Payback</th>
                  <th>5-Yr Lease NPV</th><th>DOOH Ad/Yr</th><th>Rating</th>
                </tr>
              </thead>
              <tbody id="financeTopBody"></tbody>
            </table>
          </div>
        </div>

        <div class="card">
          <div class="card-head">
            <div class="card-title">Tenant Rent Negotiation Leverage Mix</div>
            <div class="card-note">Where retail tenants can negotiate fitout rebates &amp; rent caps</div>
          </div>
          <div id="leverageBars"></div>
          <div class="explain-box">
            <strong>Plain-English Takeaway:</strong> High-competition strips give tenants leverage to request rent-free fitout months rather than paying landlord premiums.
          </div>
        </div>
      </div>
      <div class="pager-bar" data-page-idx="2"></div>
    </section>

    <!-- PAGE 4: RISK & SCENARIOS (CORAL ROSE) -->
    <section id="tab-risk" class="tab-panel">
      <div class="page-banner" style="--ba:#fb7185;">
        <div>
          <span class="page-chip">Page 04 / 06 &bull; Shock Testing &amp; Overlap Protection</span>
          <h2>Urban Shock Simulator &amp; Sister-Store Cannibalization Warnings</h2>
          <p>Stress-test monthly cashflow against Melbourne downpours, holiday rushes, and transit disruptions &mdash; and prevent sister stores from eating their own sales.</p>
        </div>
        <span class="pill rose">5 Critical Sub-50m Overlaps Flagged</span>
      </div>

      <div class="cue-banner">
        <strong>Speaker Tip (Page 4):</strong>
        <span>"Before signing a 5-year lease, we test heavy rain, holiday booms, and rail strikes live &mdash; and block sister stores within 50 meters of each other."</span>
      </div>

      <div class="card" style="margin-bottom: 16px;">
        <div class="card-head">
          <div class="card-title">Interactive Citywide "What-If" Shock Simulator</div>
          <div class="card-note">Switch scenario buttons below to compute instant AUD &amp; % deltas</div>
        </div>
        <div class="scenario-group" id="scenarioBtns">
          <button class="btn active" data-scen="base">Normal Baseline</button>
          <button class="btn" data-scen="rain">Heavy Rain (-38% Waterfronts / +25% Malls)</button>
          <button class="btn" data-scen="holiday">Holiday Surge (+85% Core Lift)</button>
          <button class="btn" data-scen="strike">Transit Strike (-30% Rail Hubs)</button>
        </div>
        <div id="scenarioKpis" class="kpi-grid"></div>
        <div class="grid-equal">
          <div>
            <h4 style="font-size:0.86rem; margin-bottom:8px; color:var(--emerald);">Strongest Sites / Gainers Under Active Scenario</h4>
            <div id="scenarioWinners"></div>
          </div>
          <div>
            <h4 style="font-size:0.86rem; margin-bottom:8px; color:var(--rose);">Most Vulnerable Sites / Downside Protection List</h4>
            <div id="scenarioLosers"></div>
          </div>
        </div>
      </div>

      <div class="grid-2">
        <div class="card">
          <div class="card-head">
            <div class="card-title">Sister-Store Overlap Alerts (&lt;150m Distance)</div>
            <div class="card-note">High Cannibalization Risk Index (CRI) warnings</div>
          </div>
          <div class="table-wrap">
            <table>
              <thead>
                <tr><th>Site A</th><th>Site B</th><th>Distance</th><th>Risk (CRI)</th><th>Action Advice</th></tr>
              </thead>
              <tbody id="conflictBody"></tbody>
            </table>
          </div>
        </div>

        <div class="card">
          <div class="card-head">
            <div class="card-title">Weather Defense Playbooks across Locations</div>
            <div class="card-note">Rain resilience &amp; promo triggers</div>
          </div>
          <div id="riskTierBars"></div>
          <div class="explain-box">
            <strong>Plain-English Takeaway:</strong> Enclosed malls surge +25% on rainy days, while outdoor strips rely on delivery &amp; canopy promos.
          </div>
        </div>
      </div>
      <div class="pager-bar" data-page-idx="3"></div>
    </section>

    <!-- PAGE 5: GROWTH & OPERATIONS (AMBER GOLD) -->
    <section id="tab-growth" class="tab-panel">
      <div class="page-banner" style="--ba:#f59e0b;">
        <div>
          <span class="page-chip">Page 05 / 06 &bull; Franchise Rollouts &amp; Omnichannel Ops</span>
          <h2>Zero-Overlap Store Rollout Bundles, Supply Gaps &amp; Daily Operations</h2>
          <p>Scale safely with pre-built 3-, 5-, and 8-store expansion sequences spaced &gt;350m apart, backed by category gap detection, parcel lockers, and shift staffing.</p>
        </div>
        <span class="pill gold">0 Overlap Guarantee &bull; 1,656 Staff Hrs/Day</span>
      </div>

      <div class="cue-banner">
        <strong>Speaker Tip (Page 5):</strong>
        <span>"Our 3-, 5-, and 8-store expansion plans guarantee every new branch brings fresh revenue without stealing from sister stores &mdash; paired with pop-up kiosks and smart lockers."</span>
      </div>

      <div class="card" style="margin-bottom: 16px;">
        <div class="card-head">
          <div class="card-title">Zero-Overlap Franchise Expansion Portfolios</div>
          <div class="card-note">Select a rollout size to view opening order and sales</div>
        </div>
        <div class="plan-group" id="planBtns"></div>
        <div id="planKpis" class="kpi-grid"></div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr><th>Opening #</th><th>Recommended Location</th><th>District</th><th>SVI Score</th><th>Traffic / Hr</th><th>Annual Sales (AUD)</th></tr>
            </thead>
            <tbody id="planBody"></tbody>
          </table>
        </div>
      </div>

      <div class="grid-equal">
        <div class="card">
          <div class="card-head">
            <div class="card-title">Unmet Retail Category Gaps (Visual Share Donut)</div>
            <div class="card-note">Dominant missing tenant formats &amp; cross-shopping lifts</div>
          </div>
          <div class="donut-wrap">
            <svg id="categoryDonut" width="175" height="175" viewBox="0 0 180 180"></svg>
            <div id="categoryDonutLegend" class="donut-legend"></div>
          </div>
          <h4 style="font-size:0.84rem; margin: 12px 0 8px; color:var(--gold);">Top Cross-Shopping Category Pairs (Trip Chaining Lift)</h4>
          <div id="affinityList"></div>
        </div>

        <div class="card">
          <div class="card-head">
            <div class="card-title">Pop-Up Kiosks, Parcel Lockers, Night Economy &amp; Staffing</div>
            <div class="card-note">Top operational execution nodes</div>
          </div>
          <div class="table-wrap">
            <table>
              <thead>
                <tr><th>Street Site</th><th>Pop-Up Score</th><th>Daily Lockers</th><th>Night Yield (AUD)</th><th>Daily Staff Hrs</th></tr>
              </thead>
              <tbody id="opsBody"></tbody>
            </table>
          </div>
        </div>
      </div>
      <div class="pager-bar" data-page-idx="4"></div>
    </section>

    <!-- PAGE 6: ESG, FUTURE & PROOF (CYAN TEAL) -->
    <section id="tab-proof" class="tab-panel">
      <div class="page-banner" style="--ba:#22d3ee;">
        <div>
          <span class="page-chip">Page 06 / 06 &bull; Sustainability, Mobility &amp; Engineering Proof</span>
          <h2>Green ESG Hubs, EV Micromobility, Smart Lighting &amp; 32-Table Audit Proof</h2>
          <p>Show panel reviewers sustainable retail readiness (EV bike docks, smart dimming kWh savings, wheelchair access) plus full 32/32 dataset verification.</p>
        </div>
        <span class="pill cyan">32/32 Tables Audited PASS &bull; 51/51 Tests OK</span>
      </div>

      <div class="cue-banner">
        <strong>Speaker Tip (Page 6):</strong>
        <span>"GeoPulse supports sustainable cities through EV bike hubs, smart lighting savings, and wheelchair accessibility &mdash; audited 100% clean across all 32 tables and 51 automated tests."</span>
      </div>

      <div id="proofKpis" class="kpi-grid"></div>

      <div class="grid-equal">
        <div class="card">
          <div class="card-head">
            <div class="card-title">Step-Free Accessibility Grades across Melbourne Corridors</div>
            <div class="card-note">Canopy cover, street width comfort &amp; transit access</div>
          </div>
          <div id="esgBars"></div>
        </div>

        <div class="card">
          <div class="card-head">
            <div class="card-title">Top 10 Green, EV-Ready &amp; Accessible Retail Corridors</div>
            <div class="card-note">Click any row to inspect site details</div>
          </div>
          <div class="table-wrap">
            <table>
              <thead>
                <tr><th>Location</th><th>ESG Score</th><th>EV Dock Bays</th><th>Energy Saved</th><th>Accessibility</th></tr>
              </thead>
              <tbody id="esgBody"></tbody>
            </table>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="card-head">
          <div>
            <div class="card-title">32-Table Automated Pipeline Integrity Audit Matrix</div>
            <div class="card-note" id="auditSubtitle">Verified 58-sensor schemas, zero nulls &amp; $0.00 GMV drift</div>
          </div>
          <span class="pill emerald">ALL 32 TABLES PASS &bull; 51 / 51 TESTS PASS</span>
        </div>
        <div id="auditGrid" class="audit-grid"></div>
      </div>
      <div class="pager-bar" data-page-idx="5"></div>
    </section>
  </main>
</div>

<script>
const DATA = __PAYLOAD__;

const PAGES = [
  { id: "overview", num: "01", title: "Overview & Impact", sub: "151.85M footfall, peaks & KPI ranks", color: "#38bdf8", glow: "rgba(56, 189, 248, 0.25)" },
  { id: "map",      num: "02", title: "Map & Site Finder", sub: "Interactive CBD pins & site card", color: "#10b981", glow: "rgba(16, 185, 129, 0.25)" },
  { id: "finance",  num: "03", title: "Finance & Forecast", sub: "5-Yr NPV, Q1-Q4 & rent leverage", color: "#a78bfa", glow: "rgba(167, 139, 250, 0.25)" },
  { id: "risk",     num: "04", title: "Risk & Scenarios", sub: "Rain, holiday, strike & overlap risk", color: "#fb7185", glow: "rgba(251, 113, 133, 0.25)" },
  { id: "growth",   num: "05", title: "Growth & Operations", sub: "3/5/8 store rollouts & supply gaps", color: "#f59e0b", glow: "rgba(245, 158, 11, 0.25)" },
  { id: "proof",    num: "06", title: "ESG, Future & Proof", sub: "EV hubs, energy & 32/32 audit", color: "#22d3ee", glow: "rgba(34, 211, 238, 0.25)" }
];

const state = {
  tab: "overview",
  precinct: "ALL",
  tier: "ALL",
  search: "",
  lens: "svi",
  scenario: "base",
  plan: "",
  selectedSensorId: null,
  sortCol: "leaderboard_rank",
  sortAsc: true,
  cue: false,
  theme: "dark"
};

function esc(val) {
  return String(val ?? "").replace(/[&<>"']/g, s => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[s]));
}

function fmtAUD(v) {
  const n = Number(v || 0);
  const abs = Math.abs(n);
  const sign = n < 0 ? "-" : "";
  if (abs >= 1e6) return sign + "$" + (abs / 1e6).toFixed(2) + "M";
  if (abs >= 1e3) return sign + "$" + (abs / 1e3).toFixed(1) + "K";
  return sign + "$" + abs.toFixed(0);
}

function fmtNum(v, dec = 0) {
  return Number(v || 0).toLocaleString("en-AU", { minimumFractionDigits: dec, maximumFractionDigits: dec });
}

function colorForScore(score, invert = false) {
  const v = invert ? (100 - Number(score || 0)) : Number(score || 0);
  if (v >= 72) return "#10b981";
  if (v >= 55) return "#38bdf8";
  if (v >= 38) return "#f59e0b";
  return "#fb7185";
}

function showTip(evt, html) {
  const tip = document.getElementById("tooltip");
  tip.innerHTML = html;
  tip.style.display = "block";
  tip.style.left = Math.min(window.innerWidth - 295, evt.clientX + 14) + "px";
  tip.style.top = Math.min(window.innerHeight - 130, evt.clientY + 14) + "px";
}
function hideTip() { document.getElementById("tooltip").style.display = "none"; }

function getFilteredSites() {
  const q = state.search.trim().toLowerCase();
  return DATA.sites.filter(s => {
    if (state.precinct !== "ALL" && s.precinct_name !== state.precinct) return false;
    if (state.tier !== "ALL" && s.viability_tier !== state.tier) return false;
    if (q && !(s.sensor_name.toLowerCase().includes(q) || s.precinct_name.toLowerCase().includes(q) || String(s.primary_recommended_tenant).toLowerCase().includes(q))) return false;
    return true;
  });
}

function avg(arr, key) { return arr.length ? arr.reduce((a, b) => a + Number(b[key] || 0), 0) / arr.length : 0; }
function sum(arr, key) { return arr.reduce((a, b) => a + Number(b[key] || 0), 0); }

function kpiHtml(cards) {
  return cards.map(c => `
    <div class="kpi-card ${c.cls || ""}">
      <div class="kpi-top">
        <div class="kpi-label">${esc(c.label)}</div>
        <div class="kpi-icon">${esc(c.icon || "*")}</div>
      </div>
      <div class="kpi-val">${esc(c.val)}</div>
      <div class="kpi-sub">${esc(c.sub)}</div>
    </div>
  `).join("");
}

function renderProgressList(containerId, items, maxVal) {
  const el = document.getElementById(containerId);
  if (!items.length) { el.innerHTML = "<p class='card-note'>No items match filter.</p>"; return; }
  el.innerHTML = items.map(it => {
    const pct = Math.max(3, Math.min(100, (Number(it.value) / (maxVal || 1)) * 100));
    const col = it.color || "#38bdf8";
    return `
      <div class="bar-row">
        <div class="bar-top">
          <span><strong>${esc(it.label)}</strong></span>
          <span style="color:var(--muted)">${esc(it.display)}</span>
        </div>
        <div class="bar-track"><div class="bar-fill" style="width:${pct.toFixed(1)}%; background:${col};"></div></div>
      </div>
    `;
  }).join("");
}

function switchPage(pageId) {
  const pageIdx = PAGES.findIndex(p => p.id === pageId);
  const meta = PAGES[pageIdx >= 0 ? pageIdx : 0];
  state.tab = meta.id;

  document.documentElement.style.setProperty("--page-accent", meta.color);
  document.documentElement.style.setProperty("--page-glow", meta.glow);
  document.getElementById("sidePageCount").textContent = `${pageIdx + 1} / ${PAGES.length}`;

  document.querySelectorAll(".tab-btn").forEach(b => b.classList.toggle("active", b.dataset.tab === meta.id));
  document.querySelectorAll(".page-nav-item").forEach(b => b.classList.toggle("active", b.dataset.tab === meta.id));
  document.querySelectorAll(".tab-panel").forEach(p => p.classList.toggle("active", p.id === "tab-" + meta.id));
  renderPagers(pageIdx);
}

function renderSidebarNav() {
  document.getElementById("sidebarPages").innerHTML = PAGES.map(p => `
    <button class="page-nav-item ${p.id === state.tab ? "active" : ""}" data-tab="${p.id}" style="--pc:${p.color};">
      <div class="page-num">${p.num}</div>
      <div class="page-meta">
        <strong>${esc(p.title)}</strong>
        <span>${esc(p.sub)}</span>
      </div>
    </button>
  `).join("");
  document.querySelectorAll(".page-nav-item").forEach(btn => {
    btn.addEventListener("click", () => switchPage(btn.dataset.tab));
  });
}

function renderPagers(activeIdx) {
  document.querySelectorAll(".pager-bar").forEach(bar => {
    const idx = Number(bar.dataset.pageIdx);
    const prev = idx > 0 ? PAGES[idx - 1] : null;
    const next = idx < PAGES.length - 1 ? PAGES[idx + 1] : null;
    const dots = PAGES.map((p, i) => `<button class="pager-dot ${i === activeIdx ? "active" : ""}" data-jump="${p.id}" title="Go to Page ${p.num}: ${esc(p.title)}"></button>`).join("");
    bar.innerHTML = `
      <button class="btn" ${prev ? `data-jump="${prev.id}"` : "disabled"} style="${prev ? "" : "opacity:0.4; cursor:default;"}">${prev ? `&larr; Page ${prev.num}: ${esc(prev.title)}` : "First Page"}</button>
      <div class="pager-dots">${dots}</div>
      <button class="btn active" ${next ? `data-jump="${next.id}"` : "disabled"} style="${next ? "" : "opacity:0.5; cursor:default;"}">${next ? `Next Page ${next.num}: ${esc(next.title)} &rarr;` : "Presentation Complete (6 / 6)"}</button>
    `;
    bar.querySelectorAll("[data-jump]").forEach(el => {
      el.addEventListener("click", () => { switchPage(el.dataset.jump); window.scrollTo({ top: 0, behavior: "smooth" }); });
    });
  });
}

function initControls() {
  renderSidebarNav();

  const pSel = document.getElementById("filterPrecinct");
  const precincts = Array.from(new Set(DATA.sites.map(s => s.precinct_name))).sort();
  pSel.innerHTML = `<option value="ALL">All 6 Precincts (58 Sites)</option>` + precincts.map(p => `<option value="${esc(p)}">${esc(p)}</option>`).join("");

  const tSel = document.getElementById("filterTier");
  const tiers = Array.from(new Set(DATA.sites.map(s => s.viability_tier))).sort();
  tSel.innerHTML = `<option value="ALL">All Viability Tiers</option>` + tiers.map(t => `<option value="${esc(t)}">${esc(t)}</option>`).join("");

  pSel.addEventListener("change", e => { state.precinct = e.target.value; renderAll(); });
  tSel.addEventListener("change", e => { state.tier = e.target.value; renderAll(); });
  document.getElementById("filterSearch").addEventListener("input", e => { state.search = e.target.value; renderAll(); });

  document.getElementById("btnReset").addEventListener("click", () => {
    state.precinct = "ALL"; state.tier = "ALL"; state.search = "";
    pSel.value = "ALL"; tSel.value = "ALL"; document.getElementById("filterSearch").value = "";
    renderAll();
  });

  document.getElementById("btnCue").addEventListener("click", () => {
    state.cue = !state.cue;
    const b = document.getElementById("btnCue");
    b.classList.toggle("active", state.cue);
    b.textContent = state.cue ? "Speaker Cues: ON" : "Speaker Cues: OFF";
    document.querySelectorAll(".cue-banner").forEach(el => el.classList.toggle("visible", state.cue));
  });

  document.getElementById("btnTheme").addEventListener("click", () => {
    state.theme = state.theme === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", state.theme);
    document.getElementById("btnTheme").textContent = state.theme === "dark" ? "Light Mode" : "Dark Mode";
  });

  document.getElementById("btnPrint").addEventListener("click", () => window.print());
  document.getElementById("btnJumpTopSite").addEventListener("click", () => selectSiteAndJump(41, true));

  document.querySelectorAll(".tab-btn").forEach(btn => {
    btn.addEventListener("click", () => switchPage(btn.dataset.tab));
  });

  document.querySelectorAll("#mapLensGroup .btn").forEach(btn => {
    btn.addEventListener("click", () => {
      state.lens = btn.dataset.lens;
      document.querySelectorAll("#mapLensGroup .btn").forEach(b => b.classList.toggle("active", b === btn));
      renderMap(getFilteredSites());
    });
  });

  document.querySelectorAll("#scenarioBtns .btn").forEach(btn => {
    btn.addEventListener("click", () => {
      state.scenario = btn.dataset.scen;
      document.querySelectorAll("#scenarioBtns .btn").forEach(b => b.classList.toggle("active", b === btn));
      renderRisk(getFilteredSites());
    });
  });

  document.getElementById("siteSelectDropdown").addEventListener("change", e => {
    state.selectedSensorId = Number(e.target.value);
    renderSiteDetail();
    renderMap(getFilteredSites());
  });

  document.querySelectorAll("#dirHead th").forEach(th => {
    th.addEventListener("click", () => {
      const col = th.dataset.col;
      if (state.sortCol === col) state.sortAsc = !state.sortAsc;
      else { state.sortCol = col; state.sortAsc = col === "leaderboard_rank" || col === "payback_period_months" || col === "sensor_name"; }
      renderDirectory(getFilteredSites());
    });
  });

  document.getElementById("btnExportCsv").addEventListener("click", () => exportFilteredCsv(getFilteredSites()));

  const plans = Array.from(new Set(DATA.portfolios.map(p => p.portfolio_plan))).sort();
  state.plan = plans[0] || "";
  const pGroup = document.getElementById("planBtns");
  pGroup.innerHTML = plans.map(p => `<button class="btn ${p === state.plan ? "active" : ""}" data-plan="${esc(p)}">${esc(p)}</button>`).join("");
  pGroup.querySelectorAll(".btn").forEach(btn => {
    btn.addEventListener("click", () => {
      state.plan = btn.dataset.plan;
      pGroup.querySelectorAll(".btn").forEach(b => b.classList.toggle("active", b === btn));
      renderGrowth(getFilteredSites());
    });
  });

  switchPage("overview");
}

function selectSiteAndJump(sensorId, switchToMapTab = false) {
  state.selectedSensorId = Number(sensorId);
  if (switchToMapTab) switchPage("map");
  renderSiteDetail();
  renderMap(getFilteredSites());
  renderDirectory(getFilteredSites());
}

function renderOverview(sites) {
  const profCnt = sites.filter(s => Number(s.estimated_annual_ebitda_aud) > 0).length;
  document.getElementById("overviewKpis").innerHTML = kpiHtml([
    { label: "Active Catchments", icon: "S", val: `${sites.length} / 58`, sub: "Melbourne CBD street sensors", cls: "" },
    { label: "Avg Store Viability", icon: "V", val: `${avg(sites, "store_viability_index").toFixed(1)} / 100`, sub: `Composite KPI ${avg(sites, "executive_composite_kpi").toFixed(1)}`, cls: "emerald" },
    { label: "Annual Retail Sales", icon: "$", val: fmtAUD(sum(sites, "estimated_annual_turnover_aud")), sub: "Reconciled across all tables", cls: "gold" },
    { label: "Avg Hourly Traffic", icon: "P", val: `${fmtNum(avg(sites, "avg_hourly_footfall"))} / hr`, sub: `${fmtNum(DATA.totalFootfallVolume)} total movements`, cls: "violet" },
    { label: "5-Year Lease NPV", icon: "N", val: fmtAUD(sum(sites, "five_year_lease_npv_aud")), sub: `${profCnt}/${sites.length} EBITDA-profitable sites`, cls: "cyan" },
    { label: "Overlap Alerts", icon: "!", val: `${sites.filter(s => Number(s.max_cannibalization_risk) >= 65).length} Sites`, sub: "Protected via CRI guardrails", cls: "rose" }
  ]);

  const svg = document.getElementById("hourlyChart");
  const W = 680, H = 245, PL = 48, PR = 20, PT = 22, PB = 34;
  const cw = W - PL - PR, ch = H - PT - PB;
  const rows = DATA.hourly;
  const maxY = Math.max(...rows.map(r => Number(r.mean_footfall))) * 1.12;
  const xAt = i => PL + (i / (rows.length - 1)) * cw;
  const yAt = v => PT + ch - (Number(v) / maxY) * ch;
  const pts = rows.map((r, i) => [xAt(i), yAt(r.mean_footfall), r]);
  const lineD = pts.map((p, i) => (i === 0 ? "M" : "L") + p[0].toFixed(1) + "," + p[1].toFixed(1)).join(" ");
  const areaD = lineD + ` L${xAt(rows.length - 1).toFixed(1)},${PT + ch} L${PL},${PT + ch} Z`;

  let grid = "";
  for (let g = 0; g <= 4; g++) {
    const val = (maxY / 4) * g;
    const y = yAt(val);
    grid += `<line x1="${PL}" y1="${y}" x2="${W - PR}" y2="${y}" stroke="var(--chart-grid)" stroke-dasharray="3 3" />`;
    grid += `<text x="${PL - 8}" y="${y + 4}" text-anchor="end" fill="var(--muted)" font-size="11">${fmtNum(val)}</text>`;
  }
  const labels = rows.map((r, i) => i % 3 === 0 ? `<text x="${xAt(i)}" y="${H - 10}" text-anchor="middle" fill="var(--muted)" font-size="11">${String(r.time).padStart(2, "0")}:00</text>` : "").join("");
  const dots = pts.map(p => {
    const isPeak = Number(p[2].time) === 13 || Number(p[2].time) === 17;
    return `<circle cx="${p[0]}" cy="${p[1]}" r="${isPeak ? 6 : 3.5}" fill="${isPeak ? "#f59e0b" : "#38bdf8"}" stroke="var(--card)" stroke-width="2" class="h-dot" data-hour="${p[2].time}" data-val="${p[2].mean_footfall}" style="cursor:pointer" />`;
  }).join("");

  svg.innerHTML = `
    <defs>
      <linearGradient id="areaGrad" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.45" />
        <stop offset="55%" stop-color="#10b981" stop-opacity="0.18" />
        <stop offset="100%" stop-color="#38bdf8" stop-opacity="0.02" />
      </linearGradient>
    </defs>
    ${grid}<path d="${areaD}" fill="url(#areaGrad)" />
    <path d="${lineD}" fill="none" stroke="#38bdf8" stroke-width="3.2" stroke-linecap="round" />
    ${labels}${dots}`;
  svg.querySelectorAll(".h-dot").forEach(d => {
    d.addEventListener("mousemove", evt => showTip(evt, `<strong>Hour ${String(d.dataset.hour).padStart(2, "0")}:00</strong><br/>Avg Footfall: <strong>${fmtNum(d.dataset.val, 1)} pax/hr</strong>`));
    d.addEventListener("mouseleave", hideTip);
  });

  const palette = ["#10b981", "#38bdf8", "#a78bfa", "#f59e0b", "#22d3ee", "#fb7185"];
  renderProgressList(
    "precinctBars",
    DATA.precincts.slice().sort((a, b) => Number(b.mean_store_viability_index) - Number(a.mean_store_viability_index)).map((p, idx) => ({
      label: p.precinct_name,
      value: p.mean_store_viability_index,
      display: `SVI ${Number(p.mean_store_viability_index).toFixed(1)} | PPI ${Number(p.landlord_pricing_power_index).toFixed(1)} | ${fmtAUD(p.total_precinct_annual_gmv_aud)}`,
      color: palette[idx % palette.length]
    })),
    100
  );

  const top12 = sites.slice().sort((a, b) => Number(a.leaderboard_rank) - Number(b.leaderboard_rank)).slice(0, 12);
  document.getElementById("overviewTopBody").innerHTML = top12.map(s => `
    <tr class="clickable" onclick="selectSiteAndJump(${s.sensor_id}, true)">
      <td><span class="pill sky">#${s.leaderboard_rank}</span></td>
      <td><strong>${esc(s.sensor_name)}</strong></td>
      <td>${esc(s.precinct_name)}</td>
      <td><strong style="color:${colorForScore(s.executive_composite_kpi)}">${Number(s.executive_composite_kpi).toFixed(1)}</strong></td>
      <td>${Number(s.store_viability_index).toFixed(1)}</td>
      <td>${fmtNum(s.five_year_roi_pct, 0)}%</td>
      <td>${fmtAUD(s.estimated_annual_turnover_aud)}</td>
      <td>${esc(s.primary_recommended_tenant)}</td>
      <td><span class="pill emerald">${esc(s.executive_decision)}</span></td>
    </tr>
  `).join("");
}

function renderMap(sites) {
  const drop = document.getElementById("siteSelectDropdown");
  if (!sites.length) {
    document.getElementById("cbdMap").innerHTML = ""; drop.innerHTML = "";
    document.getElementById("siteDetailBox").innerHTML = "<p class='card-note'>No sites match your filters.</p>";
    return;
  }
  if (!sites.some(s => Number(s.sensor_id) === Number(state.selectedSensorId))) state.selectedSensorId = Number(sites[0].sensor_id);
  drop.innerHTML = sites.slice().sort((a, b) => Number(a.leaderboard_rank) - Number(b.leaderboard_rank))
    .map(s => `<option value="${s.sensor_id}" ${Number(s.sensor_id) === Number(state.selectedSensorId) ? "selected" : ""}>#${s.leaderboard_rank} ${esc(s.sensor_name)}</option>`).join("");

  const allLats = DATA.sites.map(s => Number(s.latitude)), allLons = DATA.sites.map(s => Number(s.longitude));
  const minLat = Math.min(...allLats) - 0.0025, maxLat = Math.max(...allLats) + 0.0025;
  const minLon = Math.min(...allLons) - 0.0035, maxLon = Math.max(...allLons) + 0.0035;
  const W = 700, H = 430, PAD = 34;
  const px = lon => PAD + ((lon - minLon) / (maxLon - minLon)) * (W - 2 * PAD);
  const py = lat => H - PAD - ((lat - minLat) / (maxLat - minLat)) * (H - 2 * PAD);

  const metricCfg = {
    svi:  { key: "store_viability_index", inv: false, label: "Store Viability Index (SVI)", legend: "Green >= 72 | Sky 55-71 | Amber 38-54 | Rose < 38" },
    kpi:  { key: "executive_composite_kpi", inv: false, label: "Composite Executive KPI", legend: "Green >= 72 | Sky 55-71 | Amber 38-54 | Rose < 38" },
    esg:  { key: "esg_retail_location_score", inv: false, label: "Green ESG Score", legend: "Green >= 72 (Eco Flagship) | Sky >= 55 | Amber < 55" },
    risk: { key: "max_cannibalization_risk", inv: true, label: "Cannibalization Risk (CRI)", legend: "Rose = Overlap Warning (>= 62) | Green = Uncontested (< 28)" }
  }[state.lens];
  document.getElementById("mapLegend").textContent = `${metricCfg.label} — ${metricCfg.legend}`;

  let grid = "";
  for (let i = 0; i <= 5; i++) {
    const gx = PAD + (i / 5) * (W - 2 * PAD), gy = PAD + (i / 5) * (H - 2 * PAD);
    grid += `<line x1="${gx}" y1="${PAD}" x2="${gx}" y2="${H - PAD}" stroke="var(--chart-grid)" />`;
    grid += `<line x1="${PAD}" y1="${gy}" x2="${W - PAD}" y2="${gy}" stroke="var(--chart-grid)" />`;
  }
  const pins = sites.map(s => {
    const x = px(Number(s.longitude)), y = py(Number(s.latitude));
    const col = colorForScore(Number(s[metricCfg.key] || 0), metricCfg.inv);
    const sel = Number(s.sensor_id) === Number(state.selectedSensorId);
    const r = sel ? 11.5 : Math.max(5.5, Math.min(9.5, Number(s.store_viability_index) / 9.2));
    return `${sel ? `<circle cx="${x}" cy="${y}" r="19" fill="none" stroke="${col}" stroke-width="2.6" opacity="0.8" />` : ""}<circle cx="${x}" cy="${y}" r="${r.toFixed(1)}" fill="${col}" stroke="#fff" stroke-width="${sel ? 2.6 : 1.3}" class="map-pin" data-id="${s.sensor_id}" style="cursor:pointer" />`;
  }).join("");

  const svg = document.getElementById("cbdMap");
  svg.innerHTML = `${grid}
    <text x="${W / 2}" y="20" text-anchor="middle" fill="var(--muted)" font-size="11" font-weight="700">North Melbourne / Queen Vic Market Corridor</text>
    <text x="${W / 2}" y="${H - 10}" text-anchor="middle" fill="var(--muted)" font-size="11" font-weight="700">Southbank Promenade / Flinders Station Hub</text>
    ${pins}`;
  svg.querySelectorAll(".map-pin").forEach(pin => {
    const site = DATA.sites.find(s => Number(s.sensor_id) === Number(pin.dataset.id));
    pin.addEventListener("mousemove", evt => showTip(evt, `<strong>${esc(site.sensor_name)}</strong> (#${site.leaderboard_rank})<br/>${esc(site.precinct_name)}<br/>SVI: <strong>${Number(site.store_viability_index).toFixed(1)}</strong> | Sales: <strong>${fmtAUD(site.estimated_annual_turnover_aud)}</strong><br/>5-Yr NPV: <strong>${fmtAUD(site.five_year_lease_npv_aud)}</strong>`));
    pin.addEventListener("mouseleave", hideTip);
    pin.addEventListener("click", () => selectSiteAndJump(site.sensor_id, false));
  });
  renderSiteDetail();
}

function renderSiteDetail() {
  const s = DATA.sites.find(x => Number(x.sensor_id) === Number(state.selectedSensorId)) || DATA.sites[0];
  if (!s) return;
  const touristPct = Number(s.tourist_leisure_index || 0);
  const localPct = Number(s.local_commuter_share_pct || (100 - touristPct));
  document.getElementById("siteDetailBox").innerHTML = `
    <div style="display:flex; flex-wrap:wrap; gap:7px; align-items:center; margin-bottom:8px;">
      <span class="pill sky">KPI Rank #${s.leaderboard_rank}</span>
      <span class="pill emerald">SVI #${s.rank}: ${Number(s.store_viability_index).toFixed(1)}/100</span>
      <span class="pill gold">${esc(s.precinct_name)}</span>
    </div>
    <h3 style="font-size:1.08rem; margin-bottom:4px;">${esc(s.sensor_name)}</h3>
    <p class="card-note">Best Retail Fit: <strong>${esc(s.primary_recommended_tenant)}</strong> &bull; Missing Category: <strong>${esc(s.priority_unmet_category)}</strong></p>
    <div class="bar-row" style="margin-top:10px;">
      <div class="bar-top"><span>Visitor Mix: Tourist/Leisure (${touristPct.toFixed(0)} idx)</span><span>Local Commuter (${localPct.toFixed(0)}%)</span></div>
      <div class="bar-track"><div class="bar-fill" style="width:${Math.min(100, Math.max(8, touristPct))}%; background:linear-gradient(90deg, #a78bfa, #38bdf8);"></div></div>
    </div>
    <div class="detail-grid">
      <div class="detail-tile"><span>Est. Annual Sales</span><strong>${fmtAUD(s.estimated_annual_turnover_aud)} AUD</strong></div>
      <div class="detail-tile"><span>5-Yr Lease NPV / Payback</span><strong>${fmtAUD(s.five_year_lease_npv_aud)} (${Number(s.payback_period_months).toFixed(1)} mo)</strong></div>
      <div class="detail-tile"><span>Break-Even Traffic Needed</span><strong>${fmtNum(s.break_even_hourly_footfall)} pax/hr</strong></div>
      <div class="detail-tile"><span>Avg Hourly Footfall</span><strong>${fmtNum(s.avg_hourly_footfall)} pax/hr</strong></div>
      <div class="detail-tile"><span>Overlap Risk (CRI)</span><strong>${esc(s.cannibalization_alert)} (${Number(s.max_cannibalization_risk).toFixed(1)})</strong></div>
      <div class="detail-tile"><span>White-Space &amp; Pop-Up</span><strong>WSOI ${Number(s.white_space_opportunity_index).toFixed(1)} &bull; Pop-Up ${Number(s.popup_kiosk_suitability_score).toFixed(1)}</strong></div>
      <div class="detail-tile"><span>Daily Staffing &amp; Lockers</span><strong>${Number(s.total_daily_staff_hours).toFixed(0)} hrs/day &bull; ${s.projected_daily_parcel_handovers} parcels</strong></div>
      <div class="detail-tile"><span>ESG, EV &amp; Accessibility</span><strong>ESG ${Number(s.esg_retail_location_score).toFixed(1)} &bull; ${s.recommended_dock_bays} EV bays</strong></div>
    </div>
    <div class="decision-banner">Final Verdict: ${esc(s.executive_decision)} &mdash; ${esc(s.recommended_lease_structure)}</div>
  `;
}

function renderDirectory(sites) {
  document.getElementById("dirCount").textContent = sites.length;
  const sorted = sites.slice().sort((a, b) => {
    const va = a[state.sortCol], vb = b[state.sortCol];
    const cmp = (typeof va === "number" && typeof vb === "number") ? (va - vb) : String(va ?? "").localeCompare(String(vb ?? ""));
    return state.sortAsc ? cmp : -cmp;
  });
  document.getElementById("dirBody").innerHTML = sorted.map(s => `
    <tr class="clickable ${Number(s.sensor_id) === Number(state.selectedSensorId) ? "selected-row" : ""}" onclick="selectSiteAndJump(${s.sensor_id}, false)">
      <td>#${s.leaderboard_rank}</td>
      <td><strong>${esc(s.sensor_name)}</strong></td>
      <td>${esc(s.precinct_name)}</td>
      <td><strong>${Number(s.store_viability_index).toFixed(1)}</strong></td>
      <td style="color:${colorForScore(s.executive_composite_kpi)}"><strong>${Number(s.executive_composite_kpi).toFixed(1)}</strong></td>
      <td>${fmtAUD(s.estimated_annual_turnover_aud)}</td>
      <td>${fmtAUD(s.five_year_lease_npv_aud)}</td>
      <td>${Number(s.payback_period_months).toFixed(1)} mo</td>
      <td>${fmtNum(s.break_even_hourly_footfall)}/hr</td>
      <td>${esc(s.primary_recommended_tenant)}</td>
      <td><span class="pill emerald">${esc(s.executive_decision)}</span></td>
    </tr>
  `).join("");
}

function exportFilteredCsv(sites) {
  const cols = ["leaderboard_rank", "sensor_name", "precinct_name", "store_viability_index", "executive_composite_kpi", "estimated_annual_turnover_aud", "five_year_lease_npv_aud", "payback_period_months", "primary_recommended_tenant", "executive_decision"];
  const lines = [cols.join(",")].concat(sites.map(s => cols.map(c => `"${String(s[c] ?? "").replace(/"/g, '""')}"`).join(",")));
  const blob = new Blob([lines.join("\\n")], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a"); a.href = url; a.download = "geopulse_filtered_sites.csv"; a.click();
  URL.revokeObjectURL(url);
}

function renderFinance(sites) {
  const prof = sites.filter(s => Number(s.estimated_annual_ebitda_aud) > 0);
  const paybacks = prof.map(s => Number(s.payback_period_months)).sort((a, b) => a - b);
  const medPayback = paybacks.length ? paybacks[Math.floor(paybacks.length / 2)] : 0;

  document.getElementById("financeKpis").innerHTML = kpiHtml([
    { label: "EBITDA-Profitable Sites", icon: "+", val: `${prof.length} / ${sites.length}`, sub: "Positive annual operating cashflow", cls: "emerald" },
    { label: "Combined 5-Yr NPV", icon: "$", val: fmtAUD(sum(sites, "five_year_lease_npv_aud")), sub: `Median payback: ${medPayback.toFixed(1)} months`, cls: "violet" },
    { label: "Q4 Festive Peak Sales", icon: "Q4", val: fmtAUD(sum(sites, "q4_turnover_aud")), sub: `Seasonal annual total ${fmtAUD(sum(sites, "seasonal_projected_annual_aud"))}`, cls: "gold" },
    { label: "Annual DOOH Ad Value", icon: "AD", val: fmtAUD(sum(sites, "estimated_annual_media_value_aud")), sub: "Digital street screen bonus", cls: "cyan" }
  ]);

  const qData = [
    { label: "Q1 (Jan-Mar)", val: sum(sites, "q1_turnover_aud"), col: "#38bdf8" },
    { label: "Q2 (Apr-Jun)", val: sum(sites, "q2_turnover_aud"), col: "#a78bfa" },
    { label: "Q3 (Jul-Sep)", val: sum(sites, "q3_turnover_aud"), col: "#f59e0b" },
    { label: "Q4 (Oct-Dec Peak)", val: sum(sites, "q4_turnover_aud"), col: "#10b981" }
  ];
  const qSvg = document.getElementById("quarterChart");
  const W = 560, H = 245, PL = 62, PR = 20, PT = 24, PB = 34;
  const maxQ = Math.max(...qData.map(q => q.val), 1) * 1.15;
  const bw = 74, gap = (W - PL - PR - bw * 4) / 5;
  let bars = "";
  qData.forEach((q, idx) => {
    const x = PL + gap * (idx + 1) + bw * idx;
    const bh = (q.val / maxQ) * (H - PT - PB);
    const y = H - PB - bh;
    bars += `<rect x="${x}" y="${y}" width="${bw}" height="${bh}" rx="9" fill="${q.col}" opacity="0.92" />`;
    bars += `<text x="${x + bw / 2}" y="${y - 7}" text-anchor="middle" fill="var(--text)" font-size="11" font-weight="800">${fmtAUD(q.val)}</text>`;
    bars += `<text x="${x + bw / 2}" y="${H - 12}" text-anchor="middle" fill="var(--muted)" font-size="11">${q.label}</text>`;
  });
  qSvg.innerHTML = `<line x1="${PL}" y1="${H - PB}" x2="${W - PR}" y2="${H - PB}" stroke="var(--border)" />${bars}`;

  const scSvg = document.getElementById("financeScatter");
  const maxT = Math.max(...sites.map(s => Number(s.estimated_annual_turnover_aud)), 1) * 1.08;
  const minNpv = Math.min(...sites.map(s => Number(s.five_year_lease_npv_aud)), 0);
  const maxNpv = Math.max(...sites.map(s => Number(s.five_year_lease_npv_aud)), 1) * 1.08;
  const sx = v => PL + (v / maxT) * (W - PL - PR);
  const sy = v => H - PB - ((v - minNpv) / Math.max(1, maxNpv - minNpv)) * (H - PT - PB);
  const zeroY = sy(0);
  const scPts = sites.map(s => {
    const col = Number(s.five_year_lease_npv_aud) > 2e6 ? "#10b981" : (Number(s.five_year_lease_npv_aud) >= 0 ? "#f59e0b" : "#fb7185");
    return `<circle cx="${sx(Number(s.estimated_annual_turnover_aud))}" cy="${sy(Number(s.five_year_lease_npv_aud))}" r="6.2" fill="${col}" stroke="#fff" stroke-width="1.3" class="fin-dot" data-id="${s.sensor_id}" style="cursor:pointer" />`;
  }).join("");
  scSvg.innerHTML = `<line x1="${PL}" y1="${zeroY}" x2="${W - PR}" y2="${zeroY}" stroke="var(--rose)" stroke-dasharray="4 3" /><text x="${W - PR}" y="${zeroY - 5}" text-anchor="end" fill="var(--rose)" font-size="10">Break-Even NPV = $0</text><text x="${W / 2}" y="${H - 8}" text-anchor="middle" fill="var(--muted)" font-size="11">Estimated Annual Retail Sales (AUD)</text>${scPts}`;
  scSvg.querySelectorAll(".fin-dot").forEach(d => {
    const s = sites.find(x => Number(x.sensor_id) === Number(d.dataset.id));
    d.addEventListener("mousemove", evt => showTip(evt, `<strong>${esc(s.sensor_name)}</strong><br/>Sales: ${fmtAUD(s.estimated_annual_turnover_aud)}<br/>5-Yr NPV: <strong>${fmtAUD(s.five_year_lease_npv_aud)}</strong><br/>Payback: ${Number(s.payback_period_months).toFixed(1)} mo`));
    d.addEventListener("mouseleave", hideTip);
    d.addEventListener("click", () => selectSiteAndJump(s.sensor_id, true));
  });

  document.getElementById("financeTopBody").innerHTML = sites.slice().sort((a, b) => Number(b.five_year_lease_npv_aud) - Number(a.five_year_lease_npv_aud)).slice(0, 12).map(s => `
    <tr class="clickable" onclick="selectSiteAndJump(${s.sensor_id}, true)">
      <td><strong>${esc(s.sensor_name)}</strong></td>
      <td>${fmtAUD(s.fitout_capex_aud)}</td>
      <td>${fmtAUD(s.estimated_annual_ebitda_aud)}</td>
      <td>${Number(s.payback_period_months).toFixed(1)} mo</td>
      <td style="color:var(--emerald)"><strong>${fmtAUD(s.five_year_lease_npv_aud)}</strong></td>
      <td>${fmtAUD(s.estimated_annual_media_value_aud)}</td>
      <td><span class="pill violet">${esc(s.investment_rating)}</span></td>
    </tr>
  `).join("");

  const counts = {};
  sites.forEach(s => { counts[s.negotiation_posture] = (counts[s.negotiation_posture] || 0) + 1; });
  const lColors = ["#10b981", "#38bdf8", "#a78bfa", "#f59e0b"];
  renderProgressList("leverageBars", Object.entries(counts).map(([label, cnt], idx) => ({
    label, value: cnt, display: `${cnt} Sites (${((cnt / Math.max(1, sites.length)) * 100).toFixed(0)}%)`, color: lColors[idx % lColors.length]
  })), Math.max(1, sites.length));
}

function renderRisk(sites) {
  const cfg = {
    base:    { col: "baseline_monthly_turnover_aud", dcol: null, title: "Normal Baseline Month" },
    rain:    { col: "weather_shock_turnover_aud", dcol: "weather_shock_delta_pct", title: "Heavy Rain Shock (-38% Waterfronts / +25% Malls)" },
    holiday: { col: "holiday_surge_turnover_aud", dcol: "holiday_surge_delta_pct", title: "Holiday & Festival Surge (+85% Core)" },
    strike:  { col: "transit_strike_turnover_aud", dcol: "transit_strike_delta_pct", title: "Transit Strike (-30% Rail Hubs)" }
  }[state.scenario];

  const baseM = sum(sites, "baseline_monthly_turnover_aud");
  const simM = sum(sites, cfg.col);
  const deltaAud = simM - baseM;
  const deltaPct = baseM ? (deltaAud / baseM) * 100 : 0;
  const resilient = sites.filter(s => String(s.resilience_tier).includes("High")).length;

  document.getElementById("scenarioKpis").innerHTML = kpiHtml([
    { label: "Active Scenario", icon: "S", val: cfg.title.split("(")[0].trim(), sub: cfg.title, cls: "rose" },
    { label: "Baseline Monthly Sales", icon: "$", val: fmtAUD(baseM), sub: "Expected normal month", cls: "violet" },
    { label: "Simulated Monthly Sales", icon: "!", val: fmtAUD(simM), sub: `${deltaPct >= 0 ? "+" : ""}${deltaPct.toFixed(1)}% (${deltaAud >= 0 ? "+" : ""}${fmtAUD(deltaAud)} AUD)`, cls: deltaAud >= 0 ? "emerald" : "rose" },
    { label: "All-Weather Resilient", icon: "+", val: `${resilient} / ${sites.length}`, sub: "Low-volatility covered precincts", cls: "emerald" }
  ]);

  const byDelta = sites.slice().sort((a, b) => Number(b[cfg.col]) - Number(a[cfg.col]));
  renderProgressList("scenarioWinners", byDelta.slice(0, 6).map(s => ({
    label: s.sensor_name, value: s[cfg.col],
    display: `${fmtAUD(s[cfg.col])} (${cfg.dcol ? (Number(s[cfg.dcol]) >= 0 ? "+" : "") + Number(s[cfg.dcol]).toFixed(1) + "%" : "0%"})`, color: "#10b981"
  })), Math.max(...byDelta.map(s => Number(s[cfg.col])), 1));

  const worst = cfg.dcol ? sites.slice().sort((a, b) => Number(a[cfg.dcol]) - Number(b[cfg.dcol])).slice(0, 6) : byDelta.slice(-6).reverse();
  renderProgressList("scenarioLosers", worst.map(s => ({
    label: s.sensor_name, value: s.weather_contingency_resilience_score || s.store_viability_index,
    display: cfg.dcol ? `${Number(s[cfg.dcol]) >= 0 ? "+" : ""}${Number(s[cfg.dcol]).toFixed(1)}% (${fmtAUD(s[cfg.col])})` : `${fmtAUD(s[cfg.col])}`, color: "#fb7185"
  })), 100);

  document.getElementById("conflictBody").innerHTML = DATA.conflicts.slice(0, 12).map(c => `
    <tr>
      <td><strong>${esc(c.sensor_a_name)}</strong></td>
      <td>${esc(c.sensor_b_name)}</td>
      <td>${Number(c.distance_meters).toFixed(1)} m</td>
      <td><span class="pill ${Number(c.cannibalization_risk_index) >= 65 ? "rose" : "gold"}">${Number(c.cannibalization_risk_index).toFixed(1)}</span></td>
      <td>${esc(c.recommendation)}</td>
    </tr>
  `).join("");

  const pCounts = {};
  sites.forEach(s => { pCounts[s.contingency_playbook || s.crowd_management_tier] = (pCounts[s.contingency_playbook || s.crowd_management_tier] || 0) + 1; });
  const rCols = ["#10b981", "#f59e0b", "#fb7185", "#a78bfa"];
  renderProgressList("riskTierBars", Object.entries(pCounts).map(([label, cnt], idx) => ({
    label, value: cnt, display: `${cnt} Sites`, color: rCols[idx % rCols.length]
  })), Math.max(1, sites.length));
}

function renderDonut(svgId, legendId, entries, total) {
  const palette = ["#f59e0b", "#10b981", "#38bdf8", "#a78bfa", "#fb7185"];
  const svg = document.getElementById(svgId);
  const cx = 90, cy = 90, R = 64;
  const circum = 2 * Math.PI * R;
  let offset = 0;
  const arcs = entries.map(([label, val], idx) => {
    const frac = val / Math.max(1, total);
    const dash = frac * circum;
    const col = palette[idx % palette.length];
    const el = `<circle cx="${cx}" cy="${cy}" r="${R}" fill="transparent" stroke="${col}" stroke-width="24" stroke-dasharray="${dash.toFixed(2)} ${circum.toFixed(2)}" stroke-dashoffset="${(-offset).toFixed(2)}" transform="rotate(-90 ${cx} ${cy})" />`;
    offset += dash;
    return { label, val, col, el, pct: (frac * 100).toFixed(0) };
  });

  svg.innerHTML = arcs.map(a => a.el).join("") + `
    <text x="${cx}" y="${cy - 2}" text-anchor="middle" fill="var(--text)" font-size="22" font-weight="900">${total}</text>
    <text x="${cx}" y="${cy + 15}" text-anchor="middle" fill="var(--muted)" font-size="10" font-weight="700">SITES SCREENED</text>
  `;
  document.getElementById(legendId).innerHTML = arcs.map(a => `
    <div class="legend-row">
      <span><span class="legend-swatch" style="background:${a.col};"></span><strong>${esc(a.label)}</strong></span>
      <span class="pill gold">${a.val} (${a.pct}%)</span>
    </div>
  `).join("");
}

function renderGrowth(sites) {
  const pRows = DATA.portfolios.filter(p => p.portfolio_plan === state.plan);
  document.getElementById("planKpis").innerHTML = kpiHtml([
    { label: "Rollout Stores", icon: "#", val: `${pRows.length} Stores`, sub: "Guaranteed >350m spacing", cls: "gold" },
    { label: "Combined Rollout Sales", icon: "$", val: fmtAUD(sum(pRows, "estimated_annual_turnover_aud")), sub: "Zero sister-store conflict", cls: "emerald" },
    { label: "Mean Portfolio SVI", icon: "V", val: `${avg(pRows, "store_viability_index").toFixed(1)} / 100`, sub: "High-demand core cluster", cls: "" },
    { label: "Overlap Guarantee", icon: "0", val: "0 Conflicts", sub: "100% net-new footfall capture", cls: "emerald" }
  ]);
  document.getElementById("planBody").innerHTML = pRows.map(p => `
    <tr class="clickable" onclick="selectSiteAndJump(${p.sensor_id}, true)">
      <td><span class="pill gold">Step #${p.store_sequence_rank}</span></td>
      <td><strong>${esc(p.sensor_name)}</strong></td>
      <td>${esc(p.precinct_name)}</td>
      <td>${Number(p.store_viability_index).toFixed(1)}</td>
      <td>${fmtNum(p.avg_hourly_footfall)}/hr</td>
      <td style="color:var(--emerald)"><strong>${fmtAUD(p.estimated_annual_turnover_aud)}</strong></td>
    </tr>
  `).join("");

  const catCounts = {};
  sites.forEach(s => { catCounts[s.priority_unmet_category] = (catCounts[s.priority_unmet_category] || 0) + 1; });
  renderDonut("categoryDonut", "categoryDonutLegend", Object.entries(catCounts), sites.length);

  document.getElementById("affinityList").innerHTML = DATA.affinity.slice(0, 4).map(a => `
    <div class="bar-row">
      <div class="bar-top">
        <span><strong>${esc(a.origin_category)}</strong> &harr; <strong>${esc(a.destination_category)}</strong></span>
        <span class="pill emerald">Lift ${Number(a.chaining_lift_factor).toFixed(2)}x</span>
      </div>
    </div>
  `).join("");

  document.getElementById("opsBody").innerHTML = sites.slice().sort((a, b) => Number(b.popup_kiosk_suitability_score) - Number(a.popup_kiosk_suitability_score)).slice(0, 12).map(s => `
    <tr class="clickable" onclick="selectSiteAndJump(${s.sensor_id}, true)">
      <td><strong>${esc(s.sensor_name)}</strong></td>
      <td><span class="pill gold">${Number(s.popup_kiosk_suitability_score).toFixed(1)}</span></td>
      <td>${fmtNum(s.projected_daily_parcel_handovers)} / day</td>
      <td>${fmtAUD(s.projected_evening_revenue_aud)}</td>
      <td>${Number(s.total_daily_staff_hours).toFixed(0)} hrs</td>
    </tr>
  `).join("");
}

function renderProof(sites) {
  document.getElementById("proofKpis").innerHTML = kpiHtml([
    { label: "Mean Green ESG Score", icon: "E", val: `${avg(sites, "esg_retail_location_score").toFixed(1)} / 100`, sub: "Walkability & transit feeder mix", cls: "emerald" },
    { label: "EV / E-Bike Dock Bays", icon: "B", val: `${fmtNum(sum(sites, "recommended_dock_bays"))} Bays`, sub: "Across selected transit corridors", cls: "cyan" },
    { label: "Lighting Energy Saved", icon: "K", val: `${avg(sites, "projected_energy_reduction_pct").toFixed(1)}% kWh`, sub: "Off-peak smart dimming savings", cls: "gold" },
    { label: "Step-Free Accessibility", icon: "A", val: `${avg(sites, "accessibility_inclusion_score").toFixed(1)} / 100`, sub: "Pram & wheelchair corridor grade", cls: "violet" }
  ]);

  const accCounts = {};
  sites.forEach(s => { accCounts[s.accessibility_grade] = (accCounts[s.accessibility_grade] || 0) + 1; });
  const aCols = ["#10b981", "#22d3ee", "#f59e0b", "#fb7185"];
  renderProgressList("esgBars", Object.entries(accCounts).map(([label, cnt], idx) => ({
    label, value: cnt, display: `${cnt} Corridors`, color: aCols[idx % aCols.length]
  })), Math.max(1, sites.length));

  document.getElementById("esgBody").innerHTML = sites.slice().sort((a, b) => Number(b.esg_retail_location_score) - Number(a.esg_retail_location_score)).slice(0, 10).map(s => `
    <tr class="clickable" onclick="selectSiteAndJump(${s.sensor_id}, true)">
      <td><strong>${esc(s.sensor_name)}</strong></td>
      <td><span class="pill emerald">${Number(s.esg_retail_location_score).toFixed(1)}</span></td>
      <td>${s.recommended_dock_bays} bays</td>
      <td>${Number(s.projected_energy_reduction_pct).toFixed(1)}%</td>
      <td>${Number(s.accessibility_inclusion_score).toFixed(1)}</td>
    </tr>
  `).join("");

  const audit = DATA.auditSummary || {};
  const inv = DATA.auditInventory || [];
  document.getElementById("auditSubtitle").textContent = `SQLite Warehouse: ${audit.sqlite_warehouse_status?.sensor_locations_rows || 91} sensors & ${fmtNum(audit.sqlite_warehouse_status?.hourly_counts_rows || 250000)} hourly rows | Total Artifacts: ${audit.total_analytical_csv_json_files || 113}`;
  document.getElementById("auditGrid").innerHTML = inv.map(r => `
    <div class="audit-item">
      <div>
        <strong>${esc(r.domain)}</strong><br/>
        <span class="card-note">${esc(r.artifact_file)} (${r.row_count} rows, ${r.column_count} cols)</span>
      </div>
      <span class="pill emerald">${esc(r.audit_status)}</span>
    </div>
  `).join("");
}

function renderAll() {
  const sites = getFilteredSites();
  renderOverview(sites);
  renderMap(sites);
  renderDirectory(sites);
  renderFinance(sites);
  renderRisk(sites);
  renderGrowth(sites);
  renderProof(sites);
}

initControls();
renderAll();
</script>
</body>
</html>
"""


def build_final_review_dashboard():
    """Compile the colored, multi-page Week 1-4 + 16-module Final Review standalone HTML dashboard."""
    print("=" * 70)
    print("GeoPulse: Building Standalone Colored Multi-Page Final Review Dashboard")
    print("=" * 70)

    bundle = load_dashboard_bundle()
    sites_df = bundle["sites_df"].fillna(0)
    hourly_df = bundle["hourly_df"].fillna(0)
    precinct_df = bundle["precinct_df"].fillna(0)
    cannibal_df = bundle["cannibalization_df"].fillna(0)
    portfolios_df = bundle["portfolios_df"].fillna(0)
    affinity_df = bundle["affinity_df"].fillna(0)
    summaries = bundle["summaries"]

    inv_path = os.path.join(REPORTS_DIR, "analytical_deliverables_inventory.csv")
    audit_inventory = pd.read_csv(inv_path).to_dict(orient="records") if os.path.exists(inv_path) else []
    audit_summary = _read_json_safe("pipeline_integrity_audit.json")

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
        "auditInventory": audit_inventory,
        "auditSummary": audit_summary,
        "totalFootfallVolume": summaries.get("temporal", {}).get("overall_footfall_volume", 151851314),
    }

    payload_json = json.dumps(payload).replace("</", "<\\/")
    html = HTML_TEMPLATE.replace("__PAYLOAD__", payload_json)

    with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
        f.write(html)

    size_kb = os.path.getsize(OUTPUT_HTML) / 1024.0
    print(f"[OK] Generated Final Review HTML Dashboard -> {OUTPUT_HTML} ({size_kb:.1f} KB)")
    print("=" * 70)
    return OUTPUT_HTML


if __name__ == "__main__":
    build_final_review_dashboard()
