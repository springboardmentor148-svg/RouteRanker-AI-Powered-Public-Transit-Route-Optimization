# RouteRanker — Technical Documentation

**Version:** Module 7 (Dashboard)
**Last Updated:** 2026-11-30
**Author:** Ayush Singh

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Data Layer](#data-layer)
3. [Module File Descriptions](#module-file-descriptions)
4. [Data Flow: Saved Outputs → Dashboard Pages](#data-flow-saved-outputs--dashboard-pages)
5. [Result-Type Tagging System](#result-type-tagging-system)
6. [Unseen City (Chennai MTC) Integration](#unseen-city-chennai-mtc-integration)
7. [Model Integration](#model-integration)
8. [Caching Strategy](#caching-strategy)
9. [Error Handling](#error-handling)
10. [CSV Upload Pipeline](#csv-upload-pipeline)
11. [Neumorphic Design System](#neumorphic-design-system)
12. [Testing Performed & Results](#testing-performed--results)
13. [Known Limitations & Future Work](#known-limitations--future-work)

---

## 1. Architecture Overview

RouteRanker follows a **read-only dashboard** architecture. The Streamlit app loads pre-computed outputs (CSVs, joblib models, PNGs, HTML maps, Markdown reports) produced by Jupyter notebooks (Modules 1–6) and displays them without modification.

```
┌─────────────────────────────────────────────────────────┐
│                    Streamlit App (app.py)                │
│                                                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌────────┐ │
│  │   Home   │  │ Dataset  │  │   EDA    │  │ Route  │ │
│  │          │  │ Overview │  │          │  │Analysis│ │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └───┬────┘ │
│       │              │              │             │      │
│  ┌────┴─────┐  ┌────┴─────┐  ┌────┴─────┐  ┌───┴────┐ │
│  │Clustering│  │  Model   │  │  Route   │  │Metrics │ │
│  │ Results  │  │Predictions│ │  Optim.  │  │Compare │ │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └───┬────┘ │
│       └──────────────┴──────────────┴────────────┘      │
│                          │                               │
│              ┌───────────┴───────────┐                   │
│              │  modules/ (shared)    │                   │
│              │  data_loader.py       │                   │
│              │  data_validation.py   │                   │
│              │  visualizations.py    │                   │
│              │  ui_components.py     │                   │
│              │  styles.py            │                   │
│              └───────────┬───────────┘                   │
│                          │                               │
└──────────────────────────┼───────────────────────────────┘
                           │  read-only file I/O
           ┌───────────────┼───────────────┐
           │               │               │
     ┌─────┴─────┐  ┌─────┴─────┐  ┌─────┴─────┐
     │ processed/ │  │ inference/│  │ simulation/│
     │ models/    │  │ results/  │  │            │
     │ reports/   │  │ visual./  │  │            │
     └───────────┘  └───────────┘  └────────────┘
```

**Key design principles:**
- **No raw GTFS processing at runtime.** The app never reads from `RAW DATASET/` or `NEW CITY/GTFS/`.
- **No data mutation.** All loaders are read-only. CSVs on disk are never modified.
- **Graceful degradation.** Missing optional files produce `st.info()` or `st.warning()` messages, never crashes.
- **Consistent tagging.** Every metric, table, and chart carries result-type pills and city-type badges.

---

## 2. Data Layer

### 2.1 Central Path Registry

All project assets are addressed through a single dictionary `DATA_PATHS` in `modules/data_loader.py`. Each entry has:

```python
{
    "path": "relative/path/to/file.csv",
    "label": "Human-readable description",
    "provenance": "ACTUAL | ESTIMATED | PREDICTED | SIMULATED | PIPELINE"
}
```

The registry currently contains **54 entries** covering:
- Processed training datasets (8 cities)
- Pipeline artifacts (scaler, encoder, length cap, feature list)
- Serialised ML models (K-Means, DBSCAN, RF, XGBoost)
- Module 3 EDA and quality reports
- Module 5 clustering and classification results
- Module 6 Chennai inference outputs
- Module 6 simulation scenario tables
- Markdown documentation reports

### 2.2 Cached Loaders

| Loader | Cache Type | Purpose |
|--------|-----------|---------|
| `load_csv_safe(path)` | `@st.cache_data` | Load CSV with string dtype preservation |
| `load_json_safe(path)` | `@st.cache_data` | Load JSON config/metadata |
| `load_text_safe(path)` | `@st.cache_data` | Load Markdown/text reports |
| `load_joblib_safe(path)` | `@st.cache_resource` | Load serialised sklearn/xgboost models |
| `load_dataset(key)` | Dispatches to above | Unified loader by DATA_PATHS key |
| `load_combined_route_features(scope)` | `@st.cache_data` | Merge training + Chennai features with cluster labels |
| `load_combined_model_features()` | `@st.cache_data` | Merge preprocessed numerical matrices |
| `load_all_hourly_profiles(cities)` | `@st.cache_data` | Concatenate per-city hourly trip count CSVs |
| `list_visualizations(subdir)` | `@st.cache_data` | List PNG files in a visualizations subdirectory |
| `list_html_maps()` | `@st.cache_data` | List interactive HTML maps |

**String dtype preservation:** Columns like `city`, `route_id`, `stop_id`, and `route_short_name` are explicitly cast to `string` dtype via `STRING_DTYPES` to prevent pandas from interpreting numeric-looking route IDs as integers.

---

## 3. Module File Descriptions

### `app.py` (1,718 lines)
- **Page config and navigation:** Sets `st.set_page_config(layout="wide")`, renders sidebar with `st.radio()` for 9-page navigation, calls `inject_neumorphic_css()`.
- **Inline pages:** Renders Home, Dataset Overview, EDA, and About directly (these pages use many shared components and don't warrant separate modules).
- **Delegated pages:** Calls `render_*_page()` from dedicated modules for Route Analysis, Clustering, Predictions, Optimisation, and Metrics Comparison.

### `modules/data_loader.py` (508 lines)
Central path configuration and cached read-only loaders. Contains the `DATA_PATHS` registry (sole source of truth for file locations), `STRING_DTYPES` mapping, and all `load_*_safe()` functions. `BASE_DIR` defaults to `.` (the working directory where `streamlit run` is invoked).

### `modules/data_validation.py` (600 lines)
Non-mutating data validation, schema checking, and presentation utilities:
- `TRAINING_CITIES` / `UNSEEN_CITY`: City lists (constants).
- `COLUMN_PROVENANCE`: Maps column names to result-type tags.
- `validate_and_score_uploaded_csv()`: Full pipeline for uploaded CSVs (column check → dtype coercion → active-route filter → pipeline transform → K-Means/DBSCAN predict → out-of-range audit).
- `report_missing_values()`: Live per-column missing/invalid count audit.
- `filter_by_city()`, `filter_by_cluster()`, `filter_active_routes()`: DataFrame filters.
- `badge_html()`, `city_role_badge()`, `render_metric_card()`, `render_provenance_legend()`: UI rendering helpers.
- `build_city_sources_table()`: Generates the GTFS source/download reference table.
- `format_city_name()`: Pretty-prints city keys (e.g., `"hdbrt"` → `"HDBRT"`, `"chennai"` → `"Chennai (MTC)"`).

### `modules/styles.py` (499 lines)
Neumorphic CSS theme system:
- `NEUMO_TOKENS`: Single source of truth for all design tokens (colours, shadows, radii, fonts).
- `RESULT_TAG_META`: Tag styling definitions (symbol, colour, description) for the 5 result types.
- `CHART_PALETTE`: 9-colour accessible palette for data visualisation.
- `build_neumorphic_css()`: Returns the full `<style>` block targeting Streamlit 1.67.0 `data-testid` selectors across 10 CSS groups.
- `inject_neumorphic_css()`: Injects the CSS once per page run via `st.markdown(unsafe_allow_html=True)`.

### `modules/ui_components.py` (316 lines)
Shared interactive UI components:
- `PAGE_ICONS` / `PAGE_DESCRIPTIONS`: Page metadata for navigation labels and quick-action cards.
- `SHARED_SCOPE_OPTIONS`: The 3-way city scope toggle options.
- `section_header()`: Renders a page title with subtitle, tags, and usage hint.
- `neumorphic_card()`: Renders a styled card with title, body, and tag pills.
- `render_route_detail_card()`: Shared route detail card used by Route Analysis and Clustering.
- `render_empty_state()`: "No results" placeholder with optional reset button.
- `render_how_to_read()`: Collapsible "How to read this page" guide.
- `render_quick_tour_expander()`: Home-page quick tour.
- `navigate_to()` / `page_from_nav_label()`: Cross-page navigation via `st.session_state`.
- `init_widget_from_persisted()` / `save_persisted_widget()`: Session-state persistence for scope toggles across pages.
- `safe_str()` / `safe_float()`: Null-safe value extractors (handles `pd.NA`, `NaN`, `None`).

### `modules/visualizations.py` (453 lines)
Chart and image rendering utilities:
- `bar_chart()`, `line_chart()`, `scatter_chart()`, `histogram_chart()`, `boxplot_chart()`, `heatmap_chart()`: Altair-based charting functions with mandatory `title`, `x_label`, `y_label`, and `tag` parameters.
- `render_image_safe()`: Safely loads and displays pre-rendered PNG images with PIL verification and `@st.cache_data` on the byte-loading step.
- `render_html_map_safe()`: Displays interactive Folium HTML maps via `st.components.v1.html()`.
- `render_chennai_stop_map()`: PyDeck 3D scatterplot of Chennai stop coordinates.

### `modules/route_analysis.py` (515 lines)
**Route Analysis page.** City/scope/period filters with segmented controls, searchable route table, route detail cards with per-route hourly departure curves (Altair), route length comparisons, and stop coordinate maps where available.

### `modules/clustering.py` (604 lines)
**Clustering Results page.** Two tabs:
- **K-Means:** K=2–10 evaluation curves (inertia, silhouette, Davies-Bouldin), K=5 PCA scatter plot, cluster profiles (centroid bar chart, key-feature boxplots), city composition breakdown, and Chennai K-Means overlay.
- **DBSCAN:** Parameter grid sensitivity curves, PCA scatter (core + noise), noise feature profiles, and Chennai DBSCAN distance-rule assignments.

### `modules/predictions.py` (428 lines)
**Model Predictions page.** Label definition box explaining the `scheduled_service_level` classification target and leakage audit, RF and XGBoost evaluation metrics (accuracy, precision, recall, F1), interactive Altair confusion matrices (`heatmap_chart`) and feature importances (when `classification_val_predictions.csv` or `sklearn`+`xgboost` runtime is available, otherwise rendering the saved `classification_confusion_and_importance.png` chart), route-level validation browser (`ACTUAL` label and, when live/exported predictions exist, RF/XGBoost `PREDICTED` outputs + agreement matrix), compact Chennai clustering summary, and explicit Option A notice explaining why RF/XGBoost were intentionally omitted from Chennai inference.

### `modules/optimization.py` (522 lines)
**Route Optimisation page.** Overview cards (merge/split/frequency/flagged counts), flagged routes evidence table with filters, merge pair explorer (Jaccard overlap, shared stops, stop maps), split candidates table, frequency adjustment tables with existing vs. proposed headway charts, and prominent "investigation only" notices.

---

## 4. Data Flow: Saved Outputs → Dashboard Pages

| Dashboard Page | Primary Data Sources (DATA_PATHS keys) |
|----------------|---------------------------------------|
| **Home** | `train_route_features`, `chennai_route_features`, `kmeans_assignments`, `chennai_kmeans`, `pipeline_feature_list` |
| **Dataset Overview** | Same as Home + `missing_values_summary`, `data_quality_checks` |
| **EDA** | `train_route_features`, `chennai_route_features`, hourly profiles, `visualizations/*.png`, `visualizations/maps/*.html` |
| **Route Analysis** | Combined route features + hourly profiles + stop coordinates |
| **Clustering Results** | `kmeans_k_comparison`, `kmeans_assignments`, `dbscan_parameter_grid`, `dbscan_assignments`, `algorithm_comparison`, `train_X_all`, `chennai_kmeans`, `chennai_dbscan`, `chennai_dist_comparison` |
| **Model Predictions** | `classification_comparison`, `train_lookup_val`, models (`model_rf`, `model_xgb`), `chennai_kmeans`, `chennai_dbscan` |
| **Route Optimisation** | `chennai_candidates`, `chennai_suggestions`, `chennai_merge_detail`, `chennai_split_detail`, `chennai_frequency_detail`, `chennai_all_evidence` |
| **Metrics Comparison** | `current_vs_simulated`, `sim_network_comparison`, `sim_stop_comparison`, `sim_routes_*`, `sim_change_log` |
| **About** | `report_module5`, `report_module6`, `pipeline_feature_list`, `requirements.txt` + native pipeline stage cards |

---

## 5. Result-Type Tagging System

Every metric, table, chart, and card in the dashboard is tagged with one or more result-type pills:

| Tag | Symbol | Colour | Meaning |
|-----|--------|--------|---------|
| `ACTUAL` | ◉ | #15588A (blue) | Directly observed from published GTFS schedules, stops, or trip counts |
| `ESTIMATED` | ≈ | #8F4500 (orange) | Approximated where `shapes.txt` is absent (stop-chord distance km) |
| `PREDICTED` | ◆ | #5A308C (purple) | Model output (K-Means, DBSCAN, RF/XGBoost) |
| `SIMULATED` | ⟳ | #0A614F (teal) | What-if scenario computed on isolated copies |
| `PIPELINE` | ⚙ | #364FC7 (indigo) | Frozen preprocessing artifact fitted on training split |

**Implementation:** Tags are rendered as neumorphic pills via the `badge_html()` function in `data_validation.py`, using colour and symbol definitions from `RESULT_TAG_META` in `styles.py`. The `COLUMN_PROVENANCE` dictionary maps individual DataFrame columns to their applicable tag. Chart/table rendering functions accept a `tag` parameter.

**Accessibility:** All tag colours have ≥ 5.4:1 contrast ratio against the #E0E5EC surface background. Each tag includes a distinct Unicode symbol so it remains distinguishable without colour.

---

## 6. Unseen City (Chennai MTC) Integration

Chennai MTC is treated as a fully **unseen city** — it was not part of any training, fitting, or parameter selection:

### How Chennai Results Are Produced

1. **Feature Engineering** (`src/feature_pipeline.py`): Raw GTFS files from `NEW CITY/GTFS/` are processed using the same feature engineering code as training cities (extracted verbatim from Module 2).

2. **Preprocessing** (`processed/pipeline/`): The frozen training pipeline (`feature_scaler.joblib`, `one_hot_encoder.joblib`, `length_cap.json`, `feature_list.json`) is applied with **`transform()` only** — never `fit()` or `fit_transform()`.

3. **K-Means Inference**: The saved K-Means model (`models/kmeans_model.joblib`, K=5) calls `predict()` on the transformed Chennai feature matrix. Each route is assigned to the nearest training centroid. Distance-to-centroid and distance-ratio (`d1/d2`) are computed to flag uncertain assignments.

4. **DBSCAN Inference**: Since DBSCAN has no native `predict()`, a `NearestNeighbors` model is fitted on the saved DBSCAN `components_` (core sample feature vectors). Each Chennai route is assigned to the nearest core sample's cluster if the distance is ≤ ε (1.0); otherwise it is marked `unassigned`.

5. **Multi-Indicator Screening**: Routes triggering ≥ 2 of 5 independent indicators are flagged as "candidates for investigation". Indicators include K-Means centroid distance, DBSCAN unassigned status, low trip count vs. cluster peers, high headway, and extreme route length.

6. **Classification (Option A Decision)**: Random Forest and XGBoost were **NOT applied to Chennai** in the original Module 6 inference notebook, and the dashboard preserves this choice (Option A) rather than extrapolating within-city trip-count tertiles across networks. The Model Predictions page states this explicitly, notes Chennai's nocturnal distribution shift (`9.63% > 3 SD` on `night_trip_share_scaled`) and `100%` stop-chord `ESTIMATED` lengths, and links users to the Clustering Results page for Chennai's K-Means/DBSCAN outputs.

### How Chennai Is Shown

- **City-type badge:** Every page shows `🔍 UNSEEN CITY: Chennai MTC` for Chennai data.
- **Separate scope toggle:** The 3-way `All Cities / Training Cities (8) / Unseen: Chennai MTC` segmented control filters data across pages.
- **Out-of-distribution warnings:** Feature distribution comparison (`phase2_feature_distribution_comparison.csv`) is shown on the Clustering page, highlighting features outside training range.

---

## 7. Model Integration

### What Is Loaded (joblib)

| Model | File | Purpose |
|-------|------|---------|
| K-Means | `models/kmeans_model.joblib` | Used by the Dataset Overview CSV upload pipeline (`validate_and_score_uploaded_csv()`) to `predict()` cluster assignments (requires `scikit-learn` in runtime; caught gracefully if unavailable) |
| DBSCAN | `models/dbscan_model.joblib` | Used by the CSV upload pipeline (`components_`, `labels_`, `core_sample_indices_`, `eps`) to assign uploaded routes to core clusters or `unassigned` |
| Random Forest | `models/random_forest_model.joblib` | Optionally loaded on Model Predictions when `xgboost` and `scikit-learn` are permitted by the runtime (never retrained; skipped gracefully if unavailable) |
| XGBoost | `models/xgboost_model.joblib` | Same as Random Forest |
| RobustScaler | `processed/pipeline/feature_scaler.joblib` | Used by the CSV upload pipeline to `transform()` uploaded numeric features |
| OneHotEncoder | `processed/pipeline/one_hot_encoder.joblib` | Used by the CSV upload pipeline to encode `dominant_time_period` |

### What Is Only Displayed (from CSVs)

Training-time evaluation metrics (accuracy, F1, confusion matrices) are loaded from `results/classification_model_comparison.csv` and displayed. The dashboard does **not retrain** any model.

---

## 8. Caching Strategy

| Layer | Mechanism | Invalidation |
|-------|-----------|-------------|
| Data loading | `@st.cache_data` | Automatic (Streamlit hashes function + args; file content changes trigger reload) |
| Model loading | `@st.cache_resource` | Same (resource objects are shared across sessions) |
| Image bytes | `@st.cache_data` on `_load_verified_image_bytes(path, mtime_ns)` | File modification time changes |
| Hourly profiles | `@st.cache_data` on `load_all_hourly_profiles(cities_tuple)` | City selection changes |

**Performance benchmarks (after caching optimisation):**
- Data loader cold: 83 ms → warm: 4 ms (26× speedup)
- EDA page (16 images + charts): ~2.7 s warm
- All other pages: < 650 ms warm
- Memory: ~95 MB current, ~140 MB peak for 14,526-row dataset

---

## 9. Error Handling

### Graceful Degradation Pattern

Every file load follows the pattern:

```python
data, error = load_dataset("key_name")
if error:
    st.info(f"Optional file note: {error}")
    return  # or skip section
```

- **Missing required files:** `st.error()` with the missing path.
- **Missing optional files:** `st.info()` or `st.warning()` with an explanation.
- **DLL load failures (Windows Application Control):** `load_joblib_safe()` catches `ImportError` and returns `(None, reason)`.
- **Corrupted CSVs:** `load_csv_safe()` wraps `pd.read_csv()` in try/except.
- **Empty filter results:** `render_empty_state()` shows a friendly "no results" message with a reset button.
- **pandas.NA in route fields:** `safe_str()` and `safe_float()` helpers prevent `TypeError: boolean value of NA is ambiguous`.

### Upload Validation

`validate_and_score_uploaded_csv()` performs 6 validation steps:
1. Column presence check → lists missing columns
2. Dtype coercion → reports unconvertible columns
3. Active route filter (trip_count > 0) → reports excluded rows
4. Pipeline transform (length cap, encoding, scaling)
5. Model prediction (K-Means + DBSCAN)
6. Out-of-training-range audit → warns per-feature

Each step reports issues to the user without crashing.

---

## 10. CSV Upload Pipeline

The Dataset Overview page (Section 8) accepts a user-uploaded CSV matching the 20-column `route_features.csv` schema:

```
Upload CSV → Column check → Dtype coercion → Filter active routes
         → Apply saved length_cap (transform) → One-hot encode dominant_time_period
         → RobustScaler transform → K-Means predict → DBSCAN core-distance assign
         → Out-of-range audit → Display results with PREDICTED tags
```

**Critical rule:** The pipeline only calls `transform()` / `predict()` on saved artifacts. It **never** calls `fit()` or `fit_transform()`.

---

## 11. Neumorphic Design System

### Design Tokens (defined in `styles.py`)

| Token | Value | Usage |
|-------|-------|-------|
| `surface` | `#E0E5EC` | Page, sidebar, card backgrounds |
| `light_shadow` | `#FFFFFF` | Light side of raised/inset shadows |
| `dark_shadow` | `#A3B1C6` | Dark side of raised/inset shadows |
| `text_primary` | `#2F3550` | Primary text (9.50:1 contrast, AAA) |
| `text_secondary` | `#5B6482` | Captions, labels (4.62:1, AA at ≥14px) |
| `accent` | `#4F6BED` | Focus rings, slider accents (3.56:1, AA for UI) |
| `accent_text` | `#364FC7` | Link text, active nav labels (5.35:1, AA for text) |
| `font_family` | `"Segoe UI", system-ui, -apple-system, Roboto, sans-serif` | No internet required |

### Shadow System

- **Raised elements** (cards, buttons, metrics): `8px 8px 16px dark + -8px -8px 16px light`
- **Inset elements** (inputs, tables, selectors): `inset 4px 4px 8px dark + inset -4px -4px 8px light`
- **Active/pressed states:** Transition from raised to inset
- **Hover states:** Slightly stronger shadow + slight `translateY(-1px)` lift

### CSS Groups (10 total)

1. Global canvas & typography
2. Sidebar with top-aligned brand header
3. Metric cards, action cards & pills
4. Buttons & download buttons
5. Form controls (text, select, multiselect, slider, uploader)
6. Tabs & expanders
7. DataFrame & table containers
8. Alert containers (info, warning, success, error)
9. Chart, image, map & iframe containers
10. Responsive wrapping & reduced-motion accessibility

### Streamlit Theme Integration

`.streamlit/config.toml` aligns Streamlit's native theme with the neumorphic palette:
```toml
[theme]
base = "light"
primaryColor = "#4F6BED"
backgroundColor = "#E0E5EC"
secondaryBackgroundColor = "#E0E5EC"
textColor = "#2F3550"
font = "sans serif"
```

---

## 12. Testing Performed & Results

### Test Suite (Phase 10)

| Test Dimension | Method | Result |
|----------------|--------|--------|
| All 9 pages load | Streamlit AppTest + live browser | ✅ PASS |
| All 9 cities render | Per-city filter iteration | ✅ PASS |
| All filters/selectors work | Programmatic widget interaction | ✅ PASS |
| Empty filter edge cases | Force-empty each filter | ✅ PASS |
| Missing optional files | Rename 5 files in isolated copy | ✅ PASS (friendly messages) |
| Invalid CSV upload | 3 test cases (missing cols, bad dtypes, valid subset) | ✅ PASS |
| Numeric accuracy | 16 values cross-checked against ground-truth CSVs | ✅ PASS (all exact) |
| No hardcoded numbers | AST parse + regex audit of 28 candidates | ✅ PASS (all dynamic) |
| No bare `random()` calls | grep across all source | ✅ PASS (16 hits all `random_state=42` or model name) |
| Sensitive words qualified | "passenger", "overcrowded", "underutilised", "inefficient" | ✅ PASS (13 hits, all with guardrails) |
| Charts titled & labelled | AST parse of 131 chart/table calls | ✅ PASS |
| Result-type tags present | Per-call inspection | ✅ PASS |
| City-type badges present | AppTest + browser verification | ✅ PASS |
| Performance acceptable | Benchmark with timeit | ✅ PASS (all pages < 2.8s warm) |
| Caching working | Cold vs warm comparison | ✅ PASS (26× data loader speedup) |
| Memory acceptable | RSS monitoring | ✅ PASS (95 MB current, 140 MB peak) |

### Issues Found & Fixed During Testing

| # | Issue | Fix |
|---|-------|-----|
| 1 | `pandas.NA` boolean crash on Delhi routes | Added `safe_str()`/`safe_float()` helpers |
| 2 | K-Means label said `k=6` but model is K=5 | Corrected to `k=5` |
| 3 | `render_image_safe` uncached (1.96s on EDA) | Added `@st.cache_data` on byte loader |
| 4 | Segmented control clipping at narrow widths | Added `flex-wrap: wrap` CSS |
| 5 | Reset Filters crash (`WidgetAlreadyInstantiated`) | Moved to `on_click` callback |
| 6 | Default-value vs session-state warning | Used `st.session_state.setdefault` |
| 7 | Cross-page scope not persisting | Rewrote `init_widget_from_persisted` sync |

---

## 13. Known Limitations & Future Work

### Current Limitations

1. **No real-time data.** Dashboard reads static pre-computed files. Live GTFS feed updates require re-running notebooks.
2. **No raw GTFS upload (and optional `scikit-learn` for CSV scoring).** The CSV upload accepts pre-engineered route features only, not raw GTFS zip files. Additionally, `requirements.txt` intentionally pins lightweight dashboard libraries only; unpickling `.joblib` estimators for live CSV upload scoring requires `scikit-learn` in the runtime environment (handled gracefully with a clear notice if absent or blocked by host OS policies).
3. **EDA page is the slowest** (~2.7s warm) due to 16 image loads + multiple Altair charts.
4. **No multi-user state.** Streamlit's session state is per-browser-tab. Concurrent users share cached data but have independent filter states.
5. **Classification on Chennai is optional.** RF and XGBoost were not run on the unseen city in the original pipeline. On-demand classification is available but may extrapolate beyond training distribution.
6. **Route coordinate maps depend on stop data.** Cities without `shapes.txt` or stop coordinates show no map.
7. **Segmented control labels clip** at very narrow viewport widths (< 260px per column).

### Future Work

1. **Raw GTFS upload & processing.** Accept raw GTFS zip files, run `feature_pipeline.py` on the server, and present results.
2. **Additional cities.** Expand training data beyond 8 Indian cities to improve model generalisation.
3. **Demand data integration.** If ridership, boarding, or AFC data becomes available, overlay it with supply metrics.
4. **Transfer analysis.** Add origin-destination transfer path analysis for split/merge candidate evaluation.
5. **Interactive "what-if" editor.** Allow users to modify merge/split/frequency parameters and see live simulation updates.
6. **Authentication & persistence.** Add user accounts, saved filter presets, and annotation capabilities.
7. **Containerised deployment.** Dockerfile and docker-compose for reproducible deployment.
