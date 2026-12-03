# RouteRanker — AI-Powered Public Transit Route Analysis

RouteRanker analyses static GTFS (General Transit Feed Specification) bus schedules from Indian cities to discover **scheduled-service archetypes**, screen **investigation candidates** for route optimisation, and present findings through an interactive Streamlit dashboard — all strictly from planned supply data, without passenger counts, ridership, or vehicle capacity.

> **Important:** This project works with *scheduled service supply only*. It does not contain, assume, or infer passenger demand, boarding counts, or occupancy. Clusters describe routes with similar operational profiles — they are not efficiency ratings. Optimisation outputs are strictly candidates for further investigation, not confirmed improvements.

---

## Table of Contents

1. [Quick Start](#quick-start)
2. [Project Overview](#project-overview)
3. [Folder Structure](#folder-structure)
4. [Requirements & Installation](#requirements--installation)
5. [How to Run the Dashboard](#how-to-run-the-dashboard)
6. [Dashboard Sections](#dashboard-sections)
7. [Data & Model Placement](#data--model-placement)
8. [Data Sources](#data-sources)
9. [Large Files Not in the Repository](#large-files-not-in-the-repository)
10. [Module Pipeline](#module-pipeline)
11. [Limitations](#limitations)
12. [Documentation](#documentation)
13. [Team](#team)

---

## Quick Start

```bash
# 1. Clone the repository
git clone <repository-url>
cd "AI ROUTE RANKER PROJECT"

# 2. Create and activate a virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the dashboard
streamlit run app.py
```

The app opens at `http://localhost:8501`. All data is read from pre-computed CSV/joblib files in the repository — no raw GTFS processing happens at runtime.

---

## Project Overview

RouteRanker processes GTFS feeds from **8 training cities** (Ahmedabad, Bengaluru, Davangere, Delhi, Hubli-Dharwad BRTS, Mumbai, Pune, Rajkot) and **1 unseen city** (Chennai MTC) through a 7-module pipeline:

1. **Data Collection** — Load and inspect raw GTFS feeds from public sources.
2. **Feature Engineering** — Build 20 route-level supply metrics (trip counts, stop counts, headways, service spans, time-period shares, estimated lengths).
3. **Exploratory Data Analysis** — Distributions, correlations, overlaps, low-activity candidates, and data-quality audits.
4. **Preprocessing** — Length capping (`82.60 km` 99th-percentile train cap), `log1p`, `OneHotEncoder`, `RobustScaler`, and train/validation splitting.
5. **Machine Learning** — K-Means (K=5) and DBSCAN (ε=1.0, MinPts=10) clustering; Random Forest (76.45% accuracy) and XGBoost (77.10% accuracy) classification.
6. **Inference & Optimisation** — Apply frozen pipeline to unseen Chennai MTC; screen multi-indicator candidates; simulate merge/split/frequency what-if scenarios.
7. **Dashboard** — Interactive Streamlit web application (`app.py` + `modules/`) reading all saved outputs.

---

## Folder Structure

```
AI ROUTE RANKER PROJECT/
│
├── app.py                       # Streamlit entry point (1,718 lines)
├── requirements.txt             # Pinned runtime dependencies
├── .streamlit/config.toml       # Streamlit theme (neumorphic palette)
├── .gitignore                   # Excludes raw GTFS, venvs, caches
│
├── modules/                     # Dashboard page modules & utilities
│   ├── __init__.py
│   ├── data_loader.py           # Central DATA_PATHS registry & cached loaders (508 lines)
│   ├── data_validation.py       # Schema validation, filters, provenance tags (600 lines)
│   ├── styles.py                # Neumorphic CSS tokens & stylesheet (499 lines)
│   ├── ui_components.py         # Shared UI widgets, cards, navigation (316 lines)
│   ├── visualizations.py        # Altair/Matplotlib/PyDeck chart helpers (453 lines)
│   ├── route_analysis.py        # Route Analysis page (515 lines)
│   ├── clustering.py            # Clustering Results page (604 lines)
│   ├── predictions.py           # Model Predictions page (428 lines)
│   └── optimization.py          # Route Optimization page (522 lines)
│
├── docs/                        # Documentation
│   ├── technical_documentation.md
│   └── dashboard_walkthrough.md
│
├── models/                      # Serialised ML models (joblib)
│   ├── kmeans_model.joblib      # K-Means (K=5)
│   ├── dbscan_model.joblib      # DBSCAN (ε=1.0, MinPts=10)
│   ├── random_forest_model.joblib
│   └── xgboost_model.joblib
│
├── processed/                   # Training data outputs (8 cities)
│   ├── route_features.csv       # 9,915 routes × 20 features
│   ├── route_features_flagged.csv
│   ├── unserved_routes_catalog.csv
│   ├── route_lookup_all.csv     # 9,233 active route index
│   ├── route_lookup_train.csv   # 7,386 training split
│   ├── route_lookup_val.csv     # 1,847 validation split
│   ├── X_all.csv                # Preprocessed feature matrix (all active)
│   ├── X_train.csv / X_val.csv
│   ├── route_features_preprocessed_all.csv / _train.csv / _val.csv
│   ├── feature_list.json / feature_scaler.joblib / one_hot_encoder_period.joblib
│   ├── <city>_route_features*.csv       # Per-city intermediates
│   ├── <city>_hourly_trip_counts.csv    # 24-hour departure profiles
│   └── pipeline/                # Frozen preprocessing artifacts
│       ├── feature_list.json
│       ├── feature_scaler.joblib
│       ├── one_hot_encoder.joblib
│       └── length_cap.json
│
├── inference/                   # Chennai MTC unseen-city outputs
│   ├── new_city_route_features.csv        # 4,611 routes
│   ├── new_city_model_input.csv           # 3,934 active preprocessed
│   ├── new_city_route_lookup.csv
│   ├── new_city_unserved_routes_catalog.csv
│   ├── new_city_kmeans_assignments.csv
│   ├── new_city_dbscan_assignments.csv
│   ├── new_city_all_routes_evidence.csv
│   ├── new_city_candidates.csv            # 440 flagged routes
│   ├── optimization_suggestions.csv       # 481 candidates
│   ├── merge_candidates_detail.csv        # 169 merge pairs
│   ├── split_candidates_detail.csv        # 25 split candidates
│   ├── frequency_candidates_detail.csv    # 287 frequency candidates
│   ├── unsupported_optimization_categories.csv
│   └── phase2_feature_distribution_comparison.csv
│
├── simulation/                  # What-if scenario tables
│   ├── baseline_route_features.csv
│   ├── baseline_stop_coverage.csv
│   ├── SIMULATED_routes_merge.csv
│   ├── SIMULATED_routes_split.csv
│   ├── SIMULATED_routes_frequency.csv
│   ├── SIMULATED_routes_combined.csv
│   ├── SIMULATED_change_log.csv
│   ├── SIMULATED_stop_coverage_comparison.csv
│   └── SIMULATED_network_metrics_comparison.csv
│
├── results/                     # Evaluation summaries
│   ├── kmeans_k_comparison.csv
│   ├── kmeans_cluster_assignments.csv
│   ├── dbscan_parameter_grid.csv
│   ├── dbscan_cluster_assignments.csv
│   ├── algorithm_comparison.csv
│   ├── classification_model_comparison.csv
│   └── current_vs_simulated.csv
│
├── reports/                     # Markdown & CSV reports
│   ├── module1_dataset_inventory.md
│   ├── feature_dictionary.md
│   ├── route_profile_summary.md
│   ├── data_quality_report.md / data_quality_checks.csv
│   ├── assumptions_and_limitations.md
│   ├── exploratory_analysis_report.md
│   ├── findings_and_limitations.md
│   ├── missing_values_summary.csv / .md
│   ├── encoding_and_scaling_documentation.md
│   ├── preprocessing_report.md
│   ├── train_validation_strategy.md
│   ├── module5_model_report.md
│   ├── inference_and_optimization_report.md
│   └── final_report/           # Research report chapters (DOCX + PDF)
│
├── visualizations/              # Pre-rendered charts and maps
│   ├── *.png                    # 17 EDA charts
│   ├── models/*.png             # 11 clustering/classification plots
│   ├── maps/*.html              # 3 interactive Folium maps
│   ├── inference/*.png          # 15 inference diagnostic charts
│   └── report_figures/*.png     # 8 research report figures
│
├── src/                         # Reusable pipeline code
│   └── feature_pipeline.py      # GTFS → route features (Module 2 extraction)
│
├── NEW CITY/                    # Unseen city (Chennai MTC)
│   └── GTFS/                    # Raw GTFS files (not in repo)
│
├── RAW DATASET/                 # Training city workspace
│   ├── module1_data_collection.ipynb
│   ├── module2_feature_engineering.ipynb
│   ├── module3_eda.ipynb
│   ├── module4_preprocessing.ipynb
│   ├── module5_models.ipynb
│   └── GTFS <CITY>/            # Raw GTFS feeds (not in repo)
│
├── module3_eda.ipynb            # Root-level notebook copies
├── module4_preprocessing.ipynb
├── module5_models.ipynb
├── module6_inference.ipynb
├── verify_module5_phase10.py    # Independent verification scripts
└── verify_module6_phase10.py
```

---

## Requirements & Installation

### System Requirements
- **Python 3.10 or newer** (developed on Python 3.12/3.14)
- **OS:** Windows, macOS, or Linux

### Install Dependencies

```bash
# Create a virtual environment (recommended)
python -m venv .venv

# Activate it
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

# Install pinned dependencies
pip install -r requirements.txt
```

**`requirements.txt` contents:**
```
streamlit==1.67.0
pandas==3.1.1
numpy==2.5.5
altair==6.3.0
matplotlib==3.11.2
pydeck==0.9.3
pillow==13.0.0
pyarrow==26.0.1
joblib==1.6.0
```

> **Note:** The notebooks (Modules 1–6) additionally require `scikit-learn`, `xgboost`, `seaborn`, `folium`, `jupyter`, `ipykernel`, and `nbformat`. These are needed only to re-run the ML pipeline, not for the dashboard.

---

## How to Run the Dashboard

```bash
streamlit run app.py
```

This starts the app at `http://localhost:8501` with the neumorphic theme defined in `.streamlit/config.toml`.

**Headless mode** (e.g., for a remote server):
```bash
streamlit run app.py --server.headless true --server.port 8501
```

The dashboard reads all data from pre-computed CSV, JSON, and joblib files at startup. No raw GTFS feeds are processed at runtime.

---

## Dashboard Sections

| # | Page | What It Shows |
|---|------|--------------|
| 1 | **Home** | Project overview, KPI cards (cities, routes, lengths), quick-action navigation, city summary table and chart, scope & limitations banner |
| 2 | **Dataset Overview** | Route-feature table preview, dtypes, descriptive stats, missing-value audit, interactive multi-filter explorer, GTFS source notes, CSV upload (transform & cluster only) |
| 3 | **EDA** | 17 pre-rendered distribution/correlation charts, Altair histograms and box plots, 24-hour service curves, Spearman heatmaps, interactive stop coordinate maps |
| 4 | **Route Analysis** | Searchable route cards with detail cards, city/scope/period filters, hourly departure curves, route length comparisons, stop maps (where coordinates exist) |
| 5 | **Clustering Results** | K-Means (K=2–10 evaluation, PCA scatter, cluster profiles, city composition) and DBSCAN (parameter grid, PCA, noise analysis) tabs; Chennai overlay predictions |
| 6 | **Model Predictions** | Label definition box, RF & XGB confusion matrices, feature importances, route-level predictions with probabilities, model agreement analysis, Chennai clustering summary |
| 7 | **Route Optimisation** | Flagged route table (440 candidates), merge pairs (169), split candidates (25), frequency adjustment (287), stop-overlap maps, evidence per route |
| 8 | **Metrics Comparison** | Baseline vs scenario metric cards with deltas (merge/split/frequency/combined), comparison tables, trips-per-hour charts, coverage checks, downloadable CSVs |
| 9 | **About** | Methodology, technologies used, data sources, pipeline diagram, limitations section |

Every table and chart carries **result-type pills** (`ACTUAL`, `ESTIMATED`, `PREDICTED`, `SIMULATED`) and every page shows **city-type badges** (`TRAINING CITY` / `UNSEEN CITY: Chennai MTC`).

---

## Data & Model Placement

The dashboard expects files in these locations relative to the project root:

| Directory | Contents | Required? |
|-----------|----------|-----------|
| `processed/` | Training route features, lookups, preprocessed matrices, hourly profiles | ✅ Yes |
| `processed/pipeline/` | Frozen scaler, encoder, length cap, feature list | ✅ Yes |
| `models/` | kmeans, dbscan, random_forest, xgboost `.joblib` files | ✅ Yes |
| `results/` | Evaluation CSVs (K comparison, cluster assignments, model comparison, simulation comparison) | ✅ Yes |
| `inference/` | Chennai MTC route features, assignments, candidates, suggestions | ✅ Yes (for Chennai pages) |
| `simulation/` | Baseline and simulated route tables, stop coverage, change log | ✅ Yes (for Metrics Comparison) |
| `reports/` | Markdown and CSV reports | Optional (graceful fallback) |
| `visualizations/` | Pre-rendered PNG charts and HTML maps | Optional (graceful fallback) |
| `RAW DATASET/GTFS */` | Raw GTFS feeds (8 training cities) | ❌ Not read by dashboard |
| `NEW CITY/GTFS/` | Raw Chennai MTC GTFS feed | ❌ Not read by dashboard |

---

## Data Sources

### Primary Source

**FOSS United — CROLA GTFS Project:** https://fossunited.org/grants/directory/crola
Open GTFS feeds for Mumbai, Pune, Ahmedabad, Rajkot, Hubli-Dharwad, Davangere, and others.

### Per-City Sources

| City | Source | Download Date |
|------|--------|---------------|
| Ahmedabad | FOSS United / CROLA | 16 Oct 2026 |
| Bengaluru | BMTC GTFS (Vonter, unofficial) | 16 Oct 2026 |
| Davangere | FOSS United / CROLA | 16 Oct 2026 |
| Delhi | Delhi Open Transit Data (`otd.delhi.gov.in`) | 16 Oct 2026 |
| Hubli-Dharwad (HDBRT) | FOSS United / CROLA | 16 Oct 2026 |
| Mumbai | FOSS United / CROLA | 16 Oct 2026 |
| Pune | FOSS United / CROLA | 16 Oct 2026 |
| Rajkot | FOSS United / CROLA | 16 Oct 2026 |
| **Chennai MTC (unseen)** | [ChennaiGTFS](https://github.com/ungalsoththu/ChennaiGTFS/blob/main/data/mtc-gtfs.zip) | 21 Nov 2026 |

### Additional References

| Source | Link |
|--------|------|
| Delhi NIUA DataSpace mirror | https://ndp.ckan.civicdatalab.in/dataset/delhi-gtfs-static |
| Karnataka official transport portal | https://tdh.dult-karnataka.com |
| Chartr open GTFS | https://chartr.in/products/gtfs/ |
| MobilityDatabase | https://mobilitydatabase.org |

---

## Large Files Not in the Repository

The following are excluded via `.gitignore` and must be obtained separately:

| What | Where to place | How to obtain |
|------|---------------|---------------|
| Training GTFS feeds (8 cities) | `RAW DATASET/GTFS <CITY>/` | Download from sources in the table above |
| Chennai MTC GTFS feed | `NEW CITY/GTFS/` | Download from [ChennaiGTFS](https://github.com/ungalsoththu/ChennaiGTFS/blob/main/data/mtc-gtfs.zip) |

> **The dashboard does not need raw GTFS files.** It reads only the pre-computed outputs in `processed/`, `inference/`, `simulation/`, `results/`, `models/`, `reports/`, and `visualizations/`. Raw GTFS files are only needed to re-run the Jupyter notebooks (Modules 1–6).

---

## Module Pipeline

```
Module 1: Data Collection          → RAW DATASET/GTFS */
Module 2: Feature Engineering      → processed/route_features.csv (9,915 routes × 20 features)
Module 3: Exploratory Data Analysis→ reports/*.md, visualizations/*.png
Module 4: Preprocessing            → processed/pipeline/, X_train.csv, X_val.csv
Module 5: ML Models                → models/*.joblib, results/*.csv
Module 6: Inference & Optimisation → inference/*.csv, simulation/*.csv
Module 7: Dashboard (this app)     → app.py + modules/
```

Each module's notebook is in `RAW DATASET/` with root-level copies for Modules 3–6. Independent verification scripts (`verify_module5_phase10.py`, `verify_module6_phase10.py`) can audit model outputs without re-running notebooks.

---

## Limitations

1. **Scheduled supply data only.** All GTFS feeds describe planned bus schedules. The dataset contains **zero passenger counts, boardings, load factors, occupancy, or revenue**. No ridership values have been created or assumed.
2. **No demand or capacity inference.** Lower trip counts, fewer stops, or assignment to a particular cluster must never be interpreted as "overcrowded", "underutilised", or "inefficient".
3. **Limited city coverage.** 8 training cities + 1 unseen city (Chennai MTC). Results may not generalise to other geographies or transit modes.
4. **Estimated route lengths.** Cities without `shapes.txt` (including all Chennai routes) use stop-sequence straight-line chord estimates, not actual road distances. These are tagged `ESTIMATED`.
5. **Models trained on limited data.** Random Forest and XGBoost classify within-city relative service levels (Low/Medium/High) using within-agency trip-count percentiles — a schedule-derived label, not a performance or quality assessment.
6. **Chennai may lie outside the training distribution.** Night-period shares (9.63% > 3 SD) and elevated nocturnal scheduling differ from training cities.
7. **Clusters are descriptive archetypes, not ratings.** K-Means groups routes by similar supply profiles. DBSCAN noise points represent atypical schedules (e.g., night-owl routes), not bad data.
8. **Optimisation outputs are candidates for investigation, not recommendations.** Merge, split, and frequency suggestions require validation with ridership data, O–D transfer analysis, capacity checks, and operational constraints before any real-world action.
9. **Some feeds are unofficial or community-built.** Quality and update dates vary by city.

---

## Documentation

| Document | Description |
|----------|-------------|
| [`docs/technical_documentation.md`](docs/technical_documentation.md) | Architecture, data flow, module descriptions, error handling, testing results |
| [`docs/dashboard_walkthrough.md`](docs/dashboard_walkthrough.md) | Page-by-page guide for team members |
| [`reports/feature_dictionary.md`](reports/feature_dictionary.md) | All 20 route-feature definitions |
| [`reports/module5_model_report.md`](reports/module5_model_report.md) | ML model training & evaluation report |
| [`reports/inference_and_optimization_report.md`](reports/inference_and_optimization_report.md) | Chennai inference & simulation report |

---

## Team

AYUSH SINGH
