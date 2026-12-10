
import { useEffect, useMemo, useState } from "react";
import Papa from "papaparse";
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, LineChart, Line, PieChart, Pie, Cell
} from "recharts";
import {
  Store, DollarSign, Users, AlertTriangle,
  MapPin, Train, RefreshCw
} from "lucide-react";

const BASE = "/data/week4/";

const FILES = [
  ["monetization", "catchment_monetization_estimates.csv"],
  ["scenario", "catchment_scenario_simulation.csv"],
  ["affinity", "cross_shopping_affinity_matrix.csv"],
  ["catchment", "pedestrian_catchment_radii.csv"],
  ["cannibalization", "store_cannibalization_risk.csv"],
  ["transit", "transit_catchment_modal_split.csv"],
];

const colors = ["#6554c0", "#19a58c", "#f0a43c", "#e36b79"];

const money = (value) =>
  Number(value || 0).toLocaleString("en-AU", {
    style: "currency",
    currency: "AUD",
    maximumFractionDigits: 0,
  });

const number = (value) =>
  Number(value || 0).toLocaleString("en-AU", {
    maximumFractionDigits: 1,
  });

function Panel({ title, subtitle, children }) {
  return (
    <div className="panel">
      <h3>{title}</h3>
      {subtitle && <p className="panel-subtitle">{subtitle}</p>}
      {children}
    </div>
  );
}

function ChartBox({ children }) {
  return (
    <div style={{ width: "100%", height: 300 }}>
      <ResponsiveContainer width="100%" height="100%">
        {children}
      </ResponsiveContainer>
    </div>
  );
}

function DataTable({ columns, rows }) {
  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>{columns.map((col) => <th key={col.label}>{col.label}</th>)}</tr>
        </thead>
        <tbody>
          {rows.map((row, i) => (
            <tr key={i}>
              {columns.map((col) => (
                <td key={col.label}>
                  {col.render ? col.render(row) : row[col.key]}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default function Week4({ section }) {
  const [data, setData] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all(
      FILES.map(async ([key, file]) => {
        const response = await fetch(BASE + file);
        if (!response.ok) throw new Error(`${file} could not be loaded`);

        const csv = await response.text();
        const parsed = Papa.parse(csv, {
          header: true,
          skipEmptyLines: true,
          dynamicTyping: true,
        });

        if (parsed.errors.length) {
          console.warn(`CSV parsing warnings in ${file}`, parsed.errors);
        }

        return [key, parsed.data];
      })
    )
      .then((results) => setData(Object.fromEntries(results)))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  const topCatchments = useMemo(
    () => [...(data.catchment || [])]
      .sort((a, b) => (b.store_viability_index || 0) -
                      (a.store_viability_index || 0))
      .slice(0, 10),
    [data.catchment]
  );

  const topMonetization = useMemo(
    () => [...(data.monetization || [])]
      .sort((a, b) => (b.estimated_monthly_turnover_aud || 0) -
                      (a.estimated_monthly_turnover_aud || 0))
      .slice(0, 10),
    [data.monetization]
  );

  const topRisks = useMemo(
    () => [...(data.cannibalization || [])]
      .sort((a, b) => (b.cannibalization_risk_index || 0) -
                      (a.cannibalization_risk_index || 0))
      .slice(0, 10),
    [data.cannibalization]
  );

  if (loading) {
    return (
      <div className="loading-screen">
        <RefreshCw className="spin" /> Loading Week 4 datasets...
      </div>
    );
  }

  if (error) {
    return <div className="loading-screen error-message">{error}</div>;
  }

  const avgViability = data.monetization.length
    ? data.monetization.reduce(
        (sum, r) => sum + (r.store_viability_index || 0), 0
      ) / data.monetization.length
    : 0;

  const avgTurnover = data.monetization.length
    ? data.monetization.reduce(
        (sum, r) => sum + (r.estimated_monthly_turnover_aud || 0), 0
      ) / data.monetization.length
    : 0;

  const criticalRisks = data.cannibalization.filter(
    r => String(r.risk_tier || "").toLowerCase().includes("critical")
  ).length;

  const affinityChart = data.affinity.slice(0, 10).map(r => ({
    name: `${r.origin_category} → ${r.destination_category}`,
    score: r.bidirectional_synergy_score,
  }));

  const transit = data.transit.length
    ? [
        { name: "Heavy Rail", value: data.transit.reduce((s, r) => s + (r.modal_share_heavy_rail_pct || 0), 0) / data.transit.length },
        { name: "Tram", value: data.transit.reduce((s, r) => s + (r.modal_share_tram_light_rail_pct || 0), 0) / data.transit.length },
        { name: "Pedestrian", value: data.transit.reduce((s, r) => s + (r.modal_share_pure_pedestrian_pct || 0), 0) / data.transit.length },
      ]
    : [];

  return (
    <div>
      <div className="welcome">
        <div>
          <p className="eyebrow">GEOPULSE / WEEK 4</p>
          <h2>Retail Catchment & Commercial Intelligence</h2>
          <p>Retail viability, customer affinity, location risks and monetization across Melbourne.</p>
        </div>
        <span className="live-label">6 DATASETS LOADED</span>
      </div>

      {/* KPI CARDS */}
      <div className="kpi-grid">
        <div className="kpi-card">
          <div className="kpi-top"><span>Retail Catchments</span><MapPin size={21}/></div>
          <h3>{data.catchment.length}</h3>
          <p>Catchment locations</p>
        </div>

        <div className="kpi-card">
          <div className="kpi-top"><span>Average Viability</span><Store size={21}/></div>
          <h3>{number(avgViability)}</h3>
          <p>Store viability index</p>
        </div>

        <div className="kpi-card">
          <div className="kpi-top"><span>Average Monthly Turnover</span><DollarSign size={21}/></div>
          <h3>{money(avgTurnover)}</h3>
          <p>Estimated per location</p>
        </div>

        <div className="kpi-card">
          <div className="kpi-top"><span>Critical Risk Pairs</span><AlertTriangle size={21}/></div>
          <h3>{criticalRisks}</h3>
          <p>Store cannibalization</p>
        </div>
      </div>

      {/* CATCHMENT */}
      {section === "Catchment Analysis" && (
      <Panel
        title="1. Pedestrian Catchment Analysis"
        subtitle="Top 10 locations by store viability index"
      >
        <ChartBox>
          <BarChart data={topCatchments} layout="vertical" margin={{ left: 20, right: 20 }}>
            <CartesianGrid strokeDasharray="3 3"/>
            <XAxis type="number"/>
            <YAxis dataKey="sensor_name" type="category" width={145} tick={{fontSize: 10}}/>
            <Tooltip/>
            <Bar dataKey="store_viability_index" name="Viability Index" fill="#6554c0" radius={[0, 5, 5, 0]}/>
          </BarChart>
        </ChartBox>
        <DataTable
          columns={[
            {label: "Location", key: "sensor_name"},
            {label: "Viability", render: r => number(r.store_viability_index)},
            {label: "Catchment Rank", key: "catchment_rank"},
            {label: "Capture Potential", render: r => number(r.effective_capture_potential)},
          ]}
          rows={topCatchments}
        />
      </Panel>
      )}
      


      {/* MONETIZATION */}
      {section === "Monetization Estimates" && (
      <Panel
        title="2. Retail Monetization Analysis"
        subtitle="Estimated monthly commercial turnover by location (AUD)"
      >
        <ChartBox>
          <BarChart data={topMonetization}>
            <CartesianGrid strokeDasharray="3 3"/>
            <XAxis dataKey="sensor_name" angle={-20} textAnchor="end" height={90} tick={{fontSize: 9}}/>
            <YAxis tickFormatter={v => `${(v / 1000000).toFixed(1)}M`}/>
            <Tooltip formatter={v => money(v)}/>
            <Bar dataKey="estimated_monthly_turnover_aud" name="Monthly Turnover" fill="#19a58c" radius={[5, 5, 0, 0]}/>
          </BarChart>
        </ChartBox>
        <DataTable
          columns={[
            {label: "Location", key: "sensor_name"},
            {label: "Tenant", key: "recommended_tenant"},
            {label: "Monthly Turnover", render: r => money(r.estimated_monthly_turnover_aud)},
            {label: "Monthly Rent", render: r => money(r.sustainable_monthly_rent_aud)},
          ]}
          rows={topMonetization}
        />
      </Panel>
      )}

      {/* AFFINITY */}
      {section === "Cross-Shopping Affinity" && (
      <Panel
        title="3. Cross-Shopping Customer Affinity"
        subtitle="Bidirectional synergy between retail categories"
      >
        <ChartBox>
          <BarChart data={affinityChart}>
            <CartesianGrid strokeDasharray="3 3"/>
            <XAxis dataKey="name" angle={-25} textAnchor="end" height={100} tick={{fontSize: 9}}/>
            <YAxis/>
            <Tooltip/>
            <Bar dataKey="score" name="Synergy Score" fill="#e4a23b" radius={[5, 5, 0, 0]}/>
          </BarChart>
        </ChartBox>
        <DataTable
          columns={[
            {label: "Origin", key: "origin_category"},
            {label: "Destination", key: "destination_category"},
            {label: "Synergy Score", key: "bidirectional_synergy_score"},
            {label: "Synergy Tier", key: "synergy_tier"},
          ]}
          rows={data.affinity}
        />
      </Panel>
      )}

      {/* CANNIBALIZATION */}
      {section === "Store Cannibalization" && (
      <Panel
        title="4. Store Cannibalization Risk"
        subtitle="Highest-risk nearby store pairs"
      >
        <ChartBox>
          <BarChart data={topRisks}>
            <CartesianGrid strokeDasharray="3 3"/>
            <XAxis dataKey="sensor_a_name" angle={-25} textAnchor="end" height={100} tick={{fontSize: 9}}/>
            <YAxis domain={[0, 100]}/>
            <Tooltip/>
            <Bar dataKey="cannibalization_risk_index" name="Risk Index" fill="#df6676" radius={[5, 5, 0, 0]}/>
          </BarChart>
        </ChartBox>
        <DataTable
          columns={[
            {label: "Store A", key: "sensor_a_name"},
            {label: "Store B", key: "sensor_b_name"},
            {label: "Distance (m)", key: "distance_meters"},
            {label: "Risk Index", key: "cannibalization_risk_index"},
            {label: "Risk Tier", key: "risk_tier"},
          ]}
          rows={topRisks}
        />
      </Panel>
      )}

      {/* SCENARIO */}
      {section === "Scenario Simulation" && (
      <Panel
        title="5. Catchment Scenario Simulation"
        subtitle="Compare baseline, weather, holiday and transit-strike scenarios"
      >
        <ChartBox>
          <BarChart data={data.scenario.slice(0, 12)}>
            <CartesianGrid strokeDasharray="3 3"/>
            <XAxis dataKey="sensor_name" angle={-20} textAnchor="end" height={90} tick={{fontSize: 9}}/>
            <YAxis/>
            <Tooltip/>
            <Bar dataKey="baseline_hourly_footfall" name="Baseline" fill="#6554c0"/>
            <Bar dataKey="weather_shock_footfall" name="Weather" fill="#19a58c"/>
            <Bar dataKey="holiday_surge_footfall" name="Holiday" fill="#e4a23b"/>
            <Bar dataKey="transit_strike_footfall" name="Transit Strike" fill="#df6676"/>
          </BarChart>
        </ChartBox>
        <DataTable
          columns={[
            {label: "Location", key: "sensor_name"},
            {label: "Baseline", key: "baseline_hourly_footfall"},
            {label: "Holiday", key: "holiday_surge_footfall"},
            {label: "Transit Strike", key: "transit_strike_footfall"},
            {label: "Resilience", key: "catchment_resilience_score"},
          ]}
          rows={data.scenario.slice(0, 15)}
        />
      </Panel>
      )}

      {/* TRANSIT */}
      {section === "Transit Modal Split" && (
      <Panel
        title="6. Transit Catchment Modal Split"
        subtitle="Average transport mode share across sensor locations"
      >
        <ChartBox>
          <PieChart>
            <Pie
              data={transit}
              dataKey="value"
              nameKey="name"
              cx="50%"
              cy="50%"
              outerRadius={105}
              label={({name, value}) => `${name}: ${value.toFixed(1)}%`}
            >
              {transit.map((item, index) => (
                <Cell key={item.name} fill={colors[index]}/>
              ))}
            </Pie>
            <Tooltip formatter={v => `${number(v)}%`}/>
          </PieChart>
        </ChartBox>
        <DataTable
          columns={[
            {label: "Location", key: "sensor_name"},
            {label: "Transport Role", key: "transit_role"},
            {label: "Rail %", key: "modal_share_heavy_rail_pct"},
            {label: "Tram %", key: "modal_share_tram_light_rail_pct"},
            {label: "Pedestrian %", key: "modal_share_pure_pedestrian_pct"},
          ]}
          rows={data.transit}
        />
      </Panel>
      )}

      <div className="panel">
        <h3>Week 4 Business Insights</h3>
        <p className="insight-text">
          Catchment viability and estimated turnover can help identify
          commercially attractive retail locations. Customer affinity
          highlights potential cross-shopping relationships, while
          cannibalization analysis identifies nearby store pairs that
          may compete for overlapping footfall.
        </p>
        <p className="insight-text">
          Scenario simulation compares modeled footfall under different
          conditions. Transit modal shares describe estimated movement
          patterns, not verified individual customer journeys.
        </p>
        <p className="table-note">
          All turnover and rent figures are estimates in Australian dollars.
          Scenario results are modeled projections, not observed outcomes.
        </p>
      </div>
    </div>
  );
}
