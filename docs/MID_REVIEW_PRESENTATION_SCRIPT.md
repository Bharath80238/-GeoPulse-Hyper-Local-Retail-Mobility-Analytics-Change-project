# GeoPulse MID Review Presentation Script (Easy Panel Guide)
**Presenter:** Amit Prajapati (`amit20055`)  
**Role:** Member 3 — Spatial Mobility & Retail Catchment Analyst  
**Project:** GeoPulse: Hyper-Local Retail Mobility Analytics (Infotact Batch-22.1)

---

## Before You Share Your Screen (30-Second Prep)

You have **two interactive dashboards** ready — pick whichever feels easiest:
1. **Fastest / Zero-Setup Option (Recommended)**: Double-click **`reports/geopulse_mid_review_dashboard.html`** — it opens straight in Chrome/Edge, works even without internet, and has everything in 5 clean tabs. *(Keep **"Presenter Cue Notes: OFF"** unless you want small speaking hints at the top.)*
2. **Live Python Option (If Panel Asks for Streamlit)**: Run `streamlit run app.py` inside the `GeoPulse` folder and open `http://localhost:8501`.

---

## Step-by-Step Spoken Script (4 to 5 Minutes)

### Part 1: Introduction & The Real Business Problem (45 seconds)
> **[SCREEN]:** Start on **Tab 1 — Executive Overview**.

**Say clearly and calmly:**
> *"Good morning/afternoon everyone. My name is Amit Prajapati, and my role in Project GeoPulse is **Member 3 — Spatial Mobility & Retail Catchment Analyst**.*
>
> *Think about the real problem any retail brand faces before opening a new shop: **picking the wrong street loses lakhs/millions in rent**, and opening two branches too close just **steals your own customers**.*
>
> *So my job was to analyze real city footfall data from Melbourne CBD — covering **151.85 million pedestrian movements** across **58 active street sensors** — and build an easy decision system that tells a business: **where to open, what kind of store fits best, how much sales to expect, and what risks to avoid**."*

---

### Part 2: Explaining Overview, Timing & Precincts (1 minute)
> **[SCREEN]:** Point to the **24-Hour Footfall Chart** (hover over bar `13` and bar `17`) and **Precinct Leaderboard** on the right.

**Say:**
> *"First, looking at **when** people shop: our 24-hour curve shows two big daily rush peaks — **lunchtime around 1 PM** (about **1,400 people per hour** per sensor) and **evening rush at 5 PM** (**1,430 people per hour**).*
>
> *On the right, I grouped all 58 locations into **6 city zones (precincts)** and gave every location a simple **0-to-100 Store Viability Score (SVI)** — like a report card for how healthy a street is for retail. **Central Retail Core (Bourke St Mall)** has the highest average score (**71.5**), while **Southbank Waterfront** has the strongest landlord pricing power (**80.7**).*
>
> *Every number also filters live — for example, if I select just **Southbank** from the top dropdown, the whole dashboard updates instantly."*
> *(Optional: switch the top dropdown to a precinct and back to `All 6 Precincts`.)*

---

### Part 3: Live Street Map & Single-Store Scorecard (1 minute)
> **[SCREEN]:** Click **Tab 2 — CBD Map & Site Finder**. Hover over a gold dot, click **Flinders La-Swanston St (West)**, and point to the right **Site Inspector Card**.

**Say:**
> *"Next, in our **Map & Site Finder**, every circle is a real street corner. Bigger circles mean heavier foot traffic. Gold and green spots are top prime locations.*
>
> *For example, our **#1 ranked location** is **Flinders La–Swanston St (West)** with a score of **83.7 out of 100**, around **1,928 passers-by per hour**, and estimated sales of **$34.4M AUD per year**. Our engine recommends a **Luxury or Flagship store** here.*
>
> *And look at those **red dashed lines** on the map — those are **Cannibalization Warnings**. For instance, **Collins St North** and **Australia on Collins** are only **27 meters apart**. If one brand opens two stores that close, they split the exact same customers instead of growing sales — so our system warns them to keep at least a **150m–350m gap**."*

---

### Part 4: Weather & Strike Stress Simulator (1 minute)
> **[SCREEN]:** Click **Tab 3 — Risk & Shock Simulator**. Click **Heavy Rain Weather Shock**, then **Peak Holiday Surge**.

**Say:**
> *"A store shouldn't just do well on sunny days — it needs to survive shocks. So I built this **What-If Stress Simulator**.*
>
> *Watch what happens when I click **Heavy Rain Weather Shock**: open-air streets like Waterfront/Southbank lose around **38%** of their foot traffic, whereas indoor/covered hubs like **Melbourne Central actually gain +25%** because people move inside for shelter.*
>
> *Similarly, we can test **Holiday Surges (+85% traffic boost)** and **Transit Strikes (-30% loss on commuter hubs)** to tell a business which locations stay safe in all weather."*

---

### Part 5: Store Expansion Plan, White-Space & Staffing (45 seconds)
> **[SCREEN]:** Click **Tab 4 — Expansion, Staffing & White-Space**. Click **5-Store Fast Casual** button, then point briefly to White-Space & Staffing tables below.

**Say:**
> *"Finally, to make this directly usable for a business launch:*
> 1. *Our **Expansion Optimizer** picks the best **3, 5, or 8 store locations** (`$46.2M` to `$83.2M` projected sales) while guaranteeing they stay far enough apart so they never compete with each other.*
> 2. *Our **White-Space Finder** finds high-traffic spots with **zero nearby competition** within 350 meters — like **Queen St (West)** and **Melbourne Convention Exhibition Centre**.*
> 3. *Our **Staffing Scheduler** converts hourly traffic into exact **morning, afternoon, evening, and night staff counts** so store managers don't over-hire or under-staff.*
>
> *And everything on my branch is verified by **23 automated unit tests**, all passing 100%. Thank you — I'm happy to answer any questions!"*

---

## 2-Minute Express Version (If Time Is Short)

> *"Hi everyone, I'm Amit Prajapati (Member 3 — Spatial Mobility & Retail Catchment Analyst). For GeoPulse, I analyzed **151.85 million pedestrian counts across 58 Melbourne CBD sensors** to help retail brands pick profitable locations.*
>
> *In this dashboard, I built four main decision tools:*
> 1. *A **0–100 Store Viability Score (SVI)** ranking every street across 6 precincts (`Flinders La–Swanston St West` is #1 at `83.7/100`).*
> 2. *A **Cannibalization Detector** marking places under 150m apart (like Collins St North & Australia on Collins, 27.3m apart) so sister stores don't steal each other's customers.*
> 3. *An **Urban Shock Simulator** showing that covered malls like Melbourne Central grow **+25% in rain**, while open areas drop **-38%**.*
> 4. *An **Expansion, White-Space & Staffing Planner** recommending zero-overlap 3/5/8-store portfolios (`$46M–$83M` sales) and shift-by-shift staff numbers — all backed by **23 passing unit tests**. Thank you!"*

---

## Simple Plain-English Definitions (If Asked About Technical Words)

| Term in Project | Simple 1-Line Explanation for Panel |
|:---|:---|
| **Store Viability Index (SVI)** | *"A 0–100 report card for any street location combining crowd volume, daily consistency, nearby precinct strength, and weekend boost."* |
| **Cannibalization Risk (CRI)** | *"A warning score checking if two sister stores are too close (<150m–350m) and would steal each other's customers."* |
| **White-Space Opportunity (WSOI)** | *"High-traffic locations where very few competing spots exist nearby — like Queen St (West) with 0 overlaps inside 350m."* |
| **Global Moran's I (`0.466`)** | *"A spatial check confirming busy retail corridors cluster together intentionally rather than being spread out randomly."* |
| **Huff Gravity Model** | *"Predicts what % of nearby shoppers a shopping zone pulls in based on its size and walking distance (Central Core pulls ~35.6%)."* |
| **Rent Stress / OCR** | *"Checks how much foot traffic a store needs just to break even on rent, and whether a fixed rent or revenue-share lease is safer."* |

---

## Common Panel Questions & Ready-to-Say Answers

**Q1: How did you handle 151 million pedestrian movements without your laptop crashing?**  
> *"Instead of loading the entire raw 418 MB CSV at once into memory, I wrote a chunked data ingestion pipeline (`src/ingest_mobility_data.py`) that cleans batches and stores indexed tables inside SQLite (`geopulse.db`), keeping every script and the dashboard fast."*

**Q2: Why did you score locations using SVI instead of just picking the street with the highest raw footfall?**  
> *"Because high raw footfall at only one rush hour can fool you. For example, commuter train stations are packed for 2 hours and empty at weekends. SVI balances volume, hour-to-hour stability, surrounding neighborhood synergy, and weekend leisure demand."*

**Q3: How is your work different from other team members' roles?**  
> *"My scope (Member 3) focused strictly on spatial geometry, catchment modeling, cannibalization buffers, weather/transit risk simulation, tenant matching, and commercial ROI scoring — packaged across automated Python modules and 23 passing unit tests on my `Amit-Prajapati` branch."*

**Q4: What is the single most surprising insight you found in Melbourne data?**  
> *"First, indoor malls like Melbourne Central act as rain shelters and actually get **+25% more traffic** on rainy days while open waterfronts drop **38%**. Second, **Queen St (West)** and **Melbourne Convention Exhibition Centre** offer strong viability scores (**65.3** and **62.0** white-space scores) with **zero overlapping sensor nodes within 350m**."*
