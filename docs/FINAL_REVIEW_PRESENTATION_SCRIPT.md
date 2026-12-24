# GeoPulse — Final Review Presentation Script (Easy Language Guide)

**Presenter:** Amit Prajapati (Member 3 — Spatial Mobility & Retail Catchment Analyst)  
**Project:** GeoPulse: Hyper-Local Retail Mobility Analytics (Melbourne CBD)  
**Dashboards Ready to Open:**
1. **Offline Executive HTML Dashboard (Recommended for Panel — works instantly with zero setup):** `reports/geopulse_final_review_dashboard.html`
2. **Live Streamlit Command Center:** Run `streamlit run app.py`

> **Tip before presenting:** Click **`Speaker Cues: ON`** at the top right of the HTML dashboard (or toggle **Show Easy Panel Talking Points** in Streamlit). Click **`Light Mode`** if presenting on a bright projector!

---

## 1. Opening Hook (20 seconds)
> *"Good morning panel! I worked as Member 3 focusing on Spatial Mobility and Retail Site Selection for GeoPulse.  
> In simple words: opening a retail store is expensive. Our system uses **151.85 million real Melbourne CBD pedestrian movements** across **91 sensors** to tell businesses **which street to pick, how much money it can earn, and what hidden risks to avoid.**"*

---

## 2. Tab 1 — Overview & Impact (45 seconds)
*(Stay on **1. Overview & Impact** tab)*
> *"Here is our executive summary:*
> - *We evaluated **58 active commercial locations**, representing **$228.08M AUD** in modeled annual retail sales.*
> - *The **24-hour footfall chart** proves two clear daily peaks: **Lunch Rush at 1:00 PM (~1,399 people/hr)** and **Evening Rush at 5:00 PM (~1,430 people/hr)** — helping managers schedule shifts.*
> - *In our **Precinct Scoreboard**, Central Retail Core leads on street quality (`SVI 71.5`), while Southbank holds the strongest landlord pricing power (`80.7`).*
> - *Every number across our **32 datasets reconciles with $0.00 discrepancy**, verified by **50/50 passing automated tests**."*

---

## 3. Tab 2 — Map & Site Finder (45 seconds)
*(Click **2. Map & Site Finder** & click the #1 dot `Flinders La-Swanston St (West)`)*
> *"This interactive Melbourne CBD map lets executives click any street corner — and switch color lenses between Store Viability, Composite KPI, ESG Green Score, and Overlap Risk.*
> *When I click our #1 site (**Flinders La-Swanston St West**), the scorecard immediately tells the panel in plain English: best tenant match, expected annual sales, exact **break-even footfall per hour**, 5-year lease payback speed, tourist vs commuter visitor tilt, parcel locker demand, and final lease decision."*

---

## 4. Tab 3 — Finance & Forecast (40 seconds)
*(Click **3. Finance & Forecast**)*
> *"A busy street is useless if rent eats all the profit.*
> *Here we modeled fitout CapEx, rent, and 5-year discounted lease cashflows: **51 out of 58 locations are EBITDA-profitable**, with an **11.1-month median payback**.*
> *Our **Quarterly Forecast** shows Q3 winter dips and a massive **Q4 holiday shopping surge**, while digital street signage (DOOH screens) adds secondary ad revenue."*

---

## 5. Tab 4 — Risk & Scenarios (45 seconds)
*(Click **4. Risk & Scenarios**, click **Heavy Rain Shock** then **Holiday Surge**)*
> *"Before signing a 5-year lease, we run live **What-If City Shock Tests**:*
> - *On a **Heavy Rain day**, open riverfront sites drop sharply while covered malls gain +25% shelter traffic.*
> - *We also catch **Sister-Store Cannibalization**: 5 pairs of streets are under 50 meters apart (like Collins St North and Australia on Collins at just 27.3m), warning chains not to open two stores that steal customers from each other."*

---

## 6. Tab 5 & Tab 6 — Growth, ESG & Engineering Proof (45 seconds)
*(Click **5. Growth & Operations**, toggle `5-Store Plan`, then click **6. ESG, Future & Proof**)*
> *"Finally, to expand safely, our **3-, 5-, and 8-store rollout bundles** space every new store over 350 meters apart so there is **zero cannibalization**.*
> *And in **Tab 6**, our 16 operational extensions guide **EV e-bike dock bays**, **smart lighting energy savings**, **step-free accessibility grades**, and **click-and-collect parcel lockers** — backed by **32/32 audited datasets PASS** and **50/50 automated unit tests PASS**."*

---

## Quick Panel Q&A Cheat Sheet
1. **Why Melbourne pedestrian sensors?**  
   *"Real open city hourly counter telemetry (`151.85M` total movements in `geopulse.db`) shows true day/night and rain behavior that census averages miss."*
2. **How do you prevent stores from stealing their own sales?**  
   *"We measure Haversine street distances and decay curves; any pair under 350m gets a Cannibalization Risk score (`CRI`), and our expansion plans enforce >350m spacing."*
3. **Why build both Streamlit and an offline HTML dashboard?**  
   *"The HTML dashboard opens in 1 second offline with zero server setup for presentations, while Streamlit offers Python-live deep-dive filtering."*
4. **How did you verify data accuracy?**  
   *"`pipeline_audit_validator.py` checks all 32 58-sensor CSV files for zero nulls, exact row counts, valid score bounds, and `$0.00` turnover drift, paired with our 50+ unittest suite."*
