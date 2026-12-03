# RouteRanker — Dashboard Walkthrough (Page-by-Page Guide)

Use this guide when walking a teammate, reviewer, or stakeholder through the RouteRanker Streamlit dashboard (`streamlit run app.py`). Every page follows the same design conventions:

- **Top badges:** `🏫 TRAINING CITY` (8 Indian cities used to build the pipeline) vs. `🔍 UNSEEN CITY: Chennai MTC` (held-out city tested with `transform()`/`predict()` only).
- **Result-type pills:** Every metric, table, and chart states whether values are `◉ ACTUAL` (GTFS schedule counts), `≈ ESTIMATED` (stop-chord km where `shapes.txt` is missing), `◆ PREDICTED` (ML model outputs), or `⟳ SIMULATED` (what-if scenarios).
- **Core rule:** Everything comes from **static GTFS supply schedules only** — zero passenger counts, boarding data, or occupancy figures exist anywhere in the app.

---

## 1. Home (`🏠 Home`)

**Purpose:** Executive summary and launchpad into the rest of the workflow.

**What to point out:**
1. **Top KPI cards:** Total cities (`9`: 8 training + 1 unseen Chennai), training catalog routes (`9,915`, with `9,233` active), Chennai catalog routes (`4,611`, with `3,934` active), and stop-chord estimated lengths (`8,123` tagged `ESTIMATED`).
2. **Navigation buttons:** Each KPI card and the **Quick Actions** grid jumps straight to the corresponding section.
3. **Project Workflow strip:** Visualizes the 8-stage pipeline from raw GTFS collection to scenario comparison.
4. **Cities Covered table & bar chart:** Compares active vs. unserved (`0`-trip) routes and scheduled trips across all 9 networks.
5. **Scope & Data Limitations notice (bottom):** Explains clearly why low trip counts do not mean "underutilised" or "inefficient".

---

## 2. Dataset Overview (`📊 Dataset Overview`)

**Purpose:** Inspect raw engineered route features, schema types, missingness, and optionally score new route-feature CSVs.

**Step-by-step flow:**
1. **Dataset Scope Selector:** Toggle between `All Cities`, `Training Cities (8)`, and `Unseen: Chennai MTC` (your choice carries across EDA and Route Analysis).
2. **Record Preview & Column Provenance:** View up to 100 rows and verify each column's pandas dtype, non-null count, missing count, and `ACTUAL` / `ESTIMATED` tag.
3. **Descriptive Statistics & Missing-Value Audit:** Expand *"How Missing & Invalid Values Were Handled"* to show why single-trip routes lack `median_headway_min` and why zero-trip routes are kept explicitly as `NaN` rather than filled.
4. **Interactive Route Filter Explorer:** Filter by city, cluster, `trip_count` slider, and `route_length_km` slider, toggle unserved routes, customize columns, and download filtered results as CSV.
5. **Data Source Notes:** Displays each city's GTFS origin table (FOSS United CROLA, BMTC, Delhi OTD, ChennaiGTFS).
6. **Upload Route-Features CSV (bottom):** Upload a CSV matching the 20-column schema to validate columns/dtypes, transform with the frozen training pipeline (`transform()` only), assign K-Means & DBSCAN clusters (`PREDICTED`), and flag out-of-training-range values. *(Raw GTFS `.zip` files are not accepted here.)*

---

## 3. Exploratory Data Analysis (`📈 EDA`)

**Purpose:** Compare distributions, 24-hour service shapes, correlations, overlaps, and data quality across cities.

**Step-by-step flow:**
1. **City Selector:** Pick one or more cities (or use the quick group toggle).
2. **Univariate Distributions & Boxplots:** Inspect right-skewed trip counts, stop counts, route lengths, and service spans (via pre-rendered Module 3 PNGs and interactive Altair charts).
3. **24-Hour Service & Period Shares:** Zoom the hour-range slider to see bimodal morning (`08:00`) and evening (`17:00`) supply peaks and period shares (morning, afternoon, evening, night).
4. **Interactive Scatter & Click-to-Inspect:** Click a point on the Stops vs. Route Length plot to inspect that route's Detail Card.
5. **Correlations & Outlier Audits:** Compare Spearman vs. Pearson heatmaps and examine flagged outliers (retained rather than deleted) alongside interactive stop connectivity HTML maps.

---

## 4. Route Analysis (`🗺️ Route Analysis`)

**Purpose:** Drill down into individual routes in any training city or Chennai MTC.

**Step-by-step flow:**
1. **City & Time-Period Filters:** Choose a scope (`All Cities`, `Training Cities (8)`, `Unseen: Chennai MTC`), pick a city, toggle operating periods (`Morning`, `Afternoon`, `Evening`, `Night`), or search by route name/ID.
2. **Route Summary & Table:** Browse matching active routes with scheduled trips, stop counts, headways, length provenance, and K-Means cluster tags.
3. **Route Selector & Detail Card:** Select any route to inspect its **Route Detail Card**, its 24-hour departure curve (where hourly data is available), its length vs. city median comparison, and a stop coordinate map (when coordinates exist).

---

## 5. Clustering Results (`🔬 Clustering Results`)

**Purpose:** Explain how unsupervised models group routes into operational archetypes without using subjective labels.

**Step-by-step flow:**
1. **K-Means Tab:**
   - Show the **K=2 to K=10 evaluation curves** (elbow inertia, silhouette `0.3066` at `K=5`, Davies-Bouldin `1.0384`).
   - Walk through the **5 cluster archetypes** (Cluster 4 forms the universal ~55% regular-line backbone across training cities) using centroid profiles, boxplots, 2D PCA projection, and per-city composition.
   - Scroll to the **Chennai MTC (Unseen City) Overlay**: see how Chennai's backbone shifts (`46.75%` in Cluster 4; `12.96%` in nocturnal Cluster 2) and why `758` routes are tagged `"assignment less certain"`.
2. **DBSCAN Tab:**
   - Review the **27-configuration grid search** and selected parameters (`ε = 1.0`, `MinPts = 10`, `16` clusters, `5.18%` training noise).
   - Explain why DBSCAN noise points are **specialized schedules** (e.g., midnight/pre-dawn/trunk services), not corrupt data.
   - Show Chennai DBSCAN mapping (`3,411` assigned to training density cores; `523` `unassigned` driven by pre-dawn `04:00` timetables) and the **out-of-range drift check** (`night_trip_share_scaled`).

---

## 6. Model Predictions (`🤖 Model Predictions`)

**Purpose:** Inspect supervised service-level classification (Random Forest & XGBoost) and clearly state label meaning and limitations.

**Step-by-step flow:**
1. **Label Definition Box (Top):** Emphasize first that the Low/Medium/High label is derived from **within-city trip-count percentiles** (planned scheduled-service level only, NOT demand or overcrowding), and that `trip_count_log1p_scaled` was dropped to eliminate direct target leakage.
2. **Evaluation Results (Held-Out Validation Set):** Compare Random Forest (`76.45%` accuracy, `0.7454` macro F1) vs. XGBoost (`77.10%` accuracy, `0.7507` macro F1), inspect confusion matrices and feature importances (`classification_confusion_and_importance.png` or interactive Altair heatmaps/bars when runtime model inference is available; `service_span_hours_scaled` > 35%).
3. **Held-Out Validation Route Inspector & Model Agreement:** Pick a validation route to compare its `ACTUAL` tier and daily scheduled trips (and, when live `sklearn`+`xgboost` runtime or pre-exported validation predictions are present, compare RF and XGBoost `PREDICTED` labels, `predict_proba` confidence %, and agreement cross-tabulation).
4. **Chennai Notice (Option A) & Clustering Summary:** Review the compact Chennai clustering summary (`3,934` active routes, K-Means `758` less certain, DBSCAN `3,411` assigned / `523` unassigned) and note the explicit Option A rationale explaining why RF/XGBoost were intentionally left out of Chennai inference.

---

## 7. Route Optimisation (`⚙️ Route Optimization`)

**Purpose:** Review Chennai MTC investigation candidates screened from static schedules.

**Step-by-step flow:**
1. **Overview & Banner:** Point to the prominent notice — *"proposed or simulated changes for investigation... not confirmed improvements"* — and the summary KPIs (`440` flagged routes triggering ≥ 2 of 5 independent indicators out of `3,934` active routes; `169` merge, `25` split, `287` frequency candidates).
2. **Flagged Routes Evidence Table:** Filter routes to inspect why each was flagged (K-Means centroid distance, DBSCAN unassigned status, peer trip gap, headway, route length).
3. **Tabs by Action Category:**
   - **Route Merging (`169` pairs):** Filter by Jaccard stop overlap, pick a pair to inspect shared stops and a stop coordinate map (`ACTUAL` stop coordinates), and review mandatory operational prerequisites (ridership, seating capacity, running times).
   - **Route Splitting (`25` candidates):** Examine long, high-stop routes flagged for investigation and note missing origin-destination transfer data.
   - **Trip Frequency Adjustment (`287` candidates):** Compare `ACTUAL` existing headway/trips per period side by side against `SIMULATED` proposed values with charts.

---

## 8. Metrics Comparison (`📉 Metrics Comparison`)

**Purpose:** Compare baseline Chennai MTC supply metrics against isolated what-if simulations.

**Step-by-step flow:**
1. **Scenario Selector:** Switch between `Merge Only`, `Split Only`, `Frequency Only`, and `Combined` vs. `Baseline`.
2. **KPI Metric Cards with Deltas:** Compare `ACTUAL` baseline vs. `SIMULATED` scenario counts for total routes, total scheduled trips, `ESTIMATED` total route km, average route length, trips per hour, and stops served (in Combined: `3,934 → 3,849` routes, `47,047 → 53,121` trips).
3. **Grouped Bar & Trips-per-Hour Charts:** Visualise overall shifts and time-of-day impacts (`Morning`, `Afternoon`, `Evening`, `Night`).
4. **Stop & Period Coverage Check:** Verify `0` stops lost service (`5,477 / 5,477` preserved across scenarios) and read the **Interpretation Box** explaining why fewer routes/trips never automatically mean a better network without demand verification.
5. **CSV Download:** Export the comparison matrix via the download button.

---

## 9. About (`ℹ️ About`)

**Purpose:** Reference guide for stakeholders reviewing methodology, stack, sources, and project boundaries.

**What to point out:**
- End-to-end 9-stage methodology workflow diagram (rendered natively on the page)
- Pinned library stack verified from `requirements.txt` and source imports
- Complete city GTFS source list and explicit limitations summary (supply-only data, straight-line length estimates, cluster non-ranking caveat, investigation-only suggestions).
