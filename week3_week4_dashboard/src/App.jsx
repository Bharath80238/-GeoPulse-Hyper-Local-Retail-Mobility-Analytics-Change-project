
import { useEffect, useMemo, useState } from "react";
import Papa from "papaparse";
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, LineChart, Line
} from "recharts";
import {
  LayoutDashboard, MapPin, Activity, BarChart3,
  Lightbulb, Menu, Radio, RefreshCw
} from "lucide-react";
import "./App.css";

const DATA_PATH = "/data/week3/";

function App() {
  const [activePage, setActivePage] = useState("Overview");
  const [thresholds, setThresholds] = useState([]);
  const [hourly, setHourly] = useState([]);
  const [sensors, setSensors] = useState([]);
  const [summary, setSummary] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const files = [
      ["thresholds", "proximity_threshold_comparison.csv"],
      ["hourly", "hourly_sensor_area_proximity.csv"],
      ["sensors", "sensor_area_movement_summary.csv"],
      ["summary", "sensor_area_movement_analysis_summary.csv"],
    ];

    Promise.all(
      files.map(([key, file]) =>
        fetch(DATA_PATH + file)
          .then((response) => {
            if (!response.ok) throw new Error(file + " not found");
            return response.text();
          })
          .then((text) => ({
            key,
            data: Papa.parse(text, {
              header: true,
              skipEmptyLines: true,
              dynamicTyping: true,
            }).data,
          }))
      )
    )
      .then((results) => {
        const result = {};
        results.forEach(({ key, data }) => {
          result[key] = data;
        });
        setThresholds(result.thresholds || []);
        setHourly(result.hourly || []);
        setSensors(result.sensors || []);
        setSummary(result.summary || []);
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  const topSensors = useMemo(
    () =>
      [...sensors]
        .sort((a, b) => (b.Total_GPS_Pings || 0) - (a.Total_GPS_Pings || 0))
        .slice(0, 10)
        .map((item) => ({
          name: String(item.sensor_description || item.sensor_id).slice(0, 22),
          pings: item.Total_GPS_Pings || 0,
        })),
    [sensors]
  );

  const kpis = [
    { label: "Valid GPS Records", value: "50,000", icon: Activity },
    { label: "Unique Devices", value: "2,000", icon: Radio },
    { label: "Pedestrian Sensors", value: "91", icon: MapPin },
    { label: "Within 250m", value: "45.316%", icon: BarChart3 },
  ];

  const navigation = [
    { name: "Overview", icon: LayoutDashboard },
    { name: "Sensor Proximity", icon: MapPin },
    { name: "Hourly Movement", icon: Activity },
    { name: "Sensor Details", icon: Radio },
    { name: "Week 4 Analysis", icon: BarChart3 },
    { name: "Project Insights", icon: Lightbulb },
  ];

  function renderOverview() {
    return (
      <>
        <div className="welcome">
          <div>
            <p className="eyebrow">WEEK 3 & WEEK 4 ANALYTICS</p>
            <h2>Mobility Analytics Overview</h2>
            <p>Explore sensor proximity and movement patterns across Melbourne.</p>
          </div>
          <span className="live-label">WEEK 3 DATA</span>
        </div>

        <div className="kpi-grid">
          {kpis.map(({ label, value, icon: Icon }) => (
            <div className="kpi-card" key={label}>
              <div className="kpi-top">
                <span>{label}</span>
                <Icon size={21} />
              </div>
              <h3>{value}</h3>
              <p>Week 3 analysis</p>
            </div>
          ))}
        </div>

        <div className="chart-grid">
          <div className="panel">
            <h3>GPS Proximity Comparison</h3>
            <p className="panel-subtitle">GPS pings within sensor distance thresholds</p>
            <ProximityChart data={thresholds} />
          </div>
          <div className="panel">
            <h3>Top 10 Active Sensors</h3>
            <p className="panel-subtitle">Sensors ranked by GPS ping count</p>
            <SensorChart data={topSensors} />
          </div>
        </div>

        <div className="panel">
          <h3>Hourly GPS Movement</h3>
          <p className="panel-subtitle">GPS ping activity over the analysis period</p>
          <HourlyChart data={hourly} />
        </div>
      </>
    );
  }

  function renderProximity() {
    return (
      <>
        <PageHeading
          title="Sensor Proximity Analysis"
          subtitle="Understand how GPS devices are distributed around pedestrian sensors."
        />
        <div className="kpi-grid">
          {thresholds.map((item) => (
            <div className="kpi-card" key={item.Threshold_Meters}>
              <div className="kpi-top">
                <span>Within {item.Threshold_Meters}m</span>
                <MapPin size={21} />
              </div>
              <h3>{Number(item.Percentage_of_Valid_GPS_Pings).toFixed(3)}%</h3>
              <p>{Number(item.GPS_Ping_Count).toLocaleString()} GPS pings</p>
            </div>
          ))}
        </div>
        <div className="panel">
          <h3>Distance Threshold Comparison</h3>
          <ProximityChart data={thresholds} />
        </div>
        <div className="panel">
          <h3>How to interpret this analysis</h3>
          <p className="insight-text">
            This analysis assigns each GPS ping to its nearest pedestrian sensor
            and checks whether it falls within 100m, 250m or 500m.
            Proximity indicates geographic closeness, not a confirmed store visit.
          </p>
        </div>
      </>
    );
  }

  function renderHourly() {
    return (
      <>
        <PageHeading
          title="Device & Hourly Movement"
          subtitle="Explore hourly GPS activity across the Melbourne study area."
        />
        <div className="panel">
          <h3>Hourly GPS Ping Activity</h3>
          <p className="panel-subtitle">Each point represents one Melbourne local hour.</p>
          <HourlyChart data={hourly} />
        </div>
        <div className="panel">
          <h3>Hourly Data Preview</h3>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Hour (Melbourne)</th>
                  <th>GPS Pings</th>
                  <th>Unique Devices</th>
                  <th>Sensors Observed</th>
                </tr>
              </thead>
              <tbody>
                {hourly.slice(0, 12).map((row, index) => (
                  <tr key={index}>
                    <td>{String(row.Hour_Melbourne).replace("T", " ")}</td>
                    <td>{Number(row.GPS_Ping_Count).toLocaleString()}</td>
                    <td>{row.Unique_Devices}</td>
                    <td>{row.Sensors_Observed}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </>
    );
  }

  function renderSensors() {
    return (
      <>
        <PageHeading
          title="Sensor Details"
          subtitle="Compare GPS activity and proximity across pedestrian sensors."
        />
        <div className="panel">
          <h3>Top 10 Sensors by GPS Pings</h3>
          <SensorChart data={topSensors} />
        </div>
        <div className="panel">
          <h3>Sensor-wise Movement Summary</h3>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Sensor</th>
                  <th>Location</th>
                  <th>GPS Pings</th>
                  <th>Devices</th>
                  <th>Within 250m</th>
                </tr>
              </thead>
              <tbody>
                {sensors.slice(0, 20).map((row) => (
                  <tr key={row.sensor_id}>
                    <td>{row.sensor_description}</td>
                    <td>{row.location}</td>
                    <td>{Number(row.Total_GPS_Pings).toLocaleString()}</td>
                    <td>{row.Unique_Devices}</td>
                    <td>{Number(row.GPS_Pings_Within_250m).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="table-note">Showing first 20 of {sensors.length} sensors.</p>
        </div>
      </>
    );
  }

  function renderWeek4() {
    return (
      <>
        <PageHeading
          title="Week 4 Analysis"
          subtitle="Dedicated space for the next stage of project analysis."
        />
        <div className="placeholder">
          <BarChart3 size={42} />
          <h3>Week 4 dashboard section</h3>
          <p>
            Week 4 charts, KPIs and findings will be added after the Week 4
            tasks and validated output files are available.
          </p>
        </div>
      </>
    );
  }

  function renderInsights() {
    return (
      <>
        <PageHeading
          title="Project Insights"
          subtitle="Key observations from the Week 3 sensor-area movement analysis."
        />
        <div className="insight-grid">
          <div className="insight-card">
            <span>01</span>
            <h3>Close Proximity</h3>
            <p>7,591 GPS pings were within 100 metres of their nearest sensor.</p>
          </div>
          <div className="insight-card">
            <span>02</span>
            <h3>Wider Coverage</h3>
            <p>22,658 GPS pings were within 250 metres of a pedestrian sensor.</p>
          </div>
          <div className="insight-card">
            <span>03</span>
            <h3>Extended Reach</h3>
            <p>34,405 GPS pings were within 500 metres of their nearest sensor.</p>
          </div>
          <div className="insight-card">
            <span>04</span>
            <h3>Data Limitation</h3>
            <p>GPS proximity is an indicator of geographic closeness, not proof of customer visits or purchases.</p>
          </div>
        </div>
        <div className="panel">
          <h3>Analysis Summary</h3>
          {summary.map((item, index) => (
            <div className="summary-row" key={index}>
              <span>{item.Metric}</span>
              <strong>{item.Value}</strong>
            </div>
          ))}
        </div>
      </>
    );
  }

  if (loading) {
    return <div className="loading-screen"><RefreshCw className="spin" /> Loading GeoPulse dashboard...</div>;
  }

  if (error) {
    return <div className="loading-screen error-message">Unable to load dashboard data: {error}</div>;
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon"><Radio size={23} /></div>
          <div><h1>GeoPulse</h1><span>RETAIL MOBILITY</span></div>
        </div>
        <p className="menu-label">MAIN MENU</p>
        <nav>
          {navigation.map(({ name, icon: Icon }) => (
            <button
              key={name}
              className={activePage === name ? "nav-item active" : "nav-item"}
              onClick={() => setActivePage(name)}
            >
              <Icon size={19} />
              <span>{name}</span>
            </button>
          ))}
        </nav>
        <div className="sidebar-footer">
          <span className="status-dot" /> Data analysis workspace
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <span className="topbar-small">GEOPULSE / ANALYTICS</span>
            <h2>{activePage}</h2>
          </div>
          <div className="profile"><span>TK</span><div><strong>Tanisha Kumari</strong><small>Dashboard Developer</small></div></div>
        </header>

        <section className="content-area">
          {activePage === "Overview" && renderOverview()}
          {activePage === "Sensor Proximity" && renderProximity()}
          {activePage === "Hourly Movement" && renderHourly()}
          {activePage === "Sensor Details" && renderSensors()}
          {activePage === "Week 4 Analysis" && renderWeek4()}
          {activePage === "Project Insights" && renderInsights()}
        </section>
        <footer className="footer">GeoPulse Analytics · Week 3 & Week 4 · Melbourne Mobility Study</footer>
      </main>
    </div>
  );
}

function PageHeading({ title, subtitle }) {
  return <div className="page-heading"><h2>{title}</h2><p>{subtitle}</p></div>;
}

function ProximityChart({ data }) {
  return (
    <div className="chart-box">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" vertical={false} />
          <XAxis dataKey="Threshold_Meters" tickFormatter={(v) => `${v}m`} />
          <YAxis />
          <Tooltip formatter={(value) => Number(value).toLocaleString()} />
          <Bar dataKey="GPS_Ping_Count" name="GPS Pings" fill="#6554c0" radius={[6, 6, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

function SensorChart({ data }) {
  return (
    <div className="chart-box">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} layout="vertical" margin={{ left: 10 }}>
          <CartesianGrid strokeDasharray="3 3" horizontal={false} />
          <XAxis type="number" />
          <YAxis type="category" dataKey="name" width={125} tick={{ fontSize: 10 }} />
          <Tooltip />
          <Bar dataKey="pings" name="GPS Pings" fill="#19a58c" radius={[0, 5, 5, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

function HourlyChart({ data }) {
  const chartData = data.map((row) => ({
    ...row,
    time: String(row.Hour_Melbourne).slice(5, 16),
  }));

  return (
    <div className="chart-box hourly-chart">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" vertical={false} />
          <XAxis dataKey="time" interval="preserveStartEnd" tick={{ fontSize: 10 }} />
          <YAxis />
          <Tooltip />
          <Line type="monotone" dataKey="GPS_Ping_Count" name="GPS Pings" stroke="#6554c0" strokeWidth={2} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

export default App;
