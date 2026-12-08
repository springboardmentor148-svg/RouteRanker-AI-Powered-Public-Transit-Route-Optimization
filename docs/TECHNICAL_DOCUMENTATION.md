# RouteRanker Module 7 technical documentation

## Purpose

Module 7 is a local Streamlit front end over the existing RouteRanker artifacts. It reads the source project, saved Module 4 feature matrix, saved Module 5 clustering outputs, and Module 6 proposal/simulation outputs. It does not alter source data or retrain saved models.

## Architecture

- `app.py`: Streamlit page configuration and entry point only.
- `config.py`: theme tokens, route names, local animation paths, and project-root discovery.
- `modules/app_shell.py`: cached data loading, global city/route filters, animation toggle, and page dispatch.
- `modules/data_loader.py`: path discovery and cached reads for raw route features, prepared data, assignments, hourly summaries, stop coordinates, and Module 6 results.
- `modules/data_validation.py`: CSV/XLSX upload parsing and route-key schema checks. Invalid or duplicate keys are reported, not silently repaired.
- `modules/route_analysis.py`: global filters, per-route lookup, numeric-feature selection, summaries, missing-value reporting, and ranking.
- `modules/clustering.py`: saved cluster count/profile helpers and a sampled, display-only PCA projection of saved Module 4 features.
- `modules/predictions.py`: checks classifier availability. It does not train or infer with a model whose saved feature order/label mapping cannot be verified.
- `modules/optimization.py`: candidate filtering and comparison calculations over saved Module 6 outputs.
- `modules/visualizations.py`: Plotly figures and the shared dark theme.
- `modules/ui_components.py`: shared headers, badges, metric cards, chart/table display, downloads and accessible CSS.
- `modules/animations.py`: optional local Jitter files with a CSS fallback. The sidebar toggle disables decorative motion.
- `modules/dashboard_pages.py`: renderers for the nine application sections.
- `tests/test_smoke.py`: route data, schema, filtering, comparison and Streamlit AppTest coverage.

## Data flow

1. Project-root discovery checks `ROUTERANKER_ROOT`, the app folder and its parents for the existing Module 4 prepared dataset. Set the environment variable only when launching from a different folder.
2. The dashboard reads the five saved `Module6_Submission/data/raw/route_features_*.csv` files for actual route-level service measures. It reads `data/processed/routes_ml_ready.csv` separately for already-transformed Module 4 model features.
3. Saved `Module6_Submission/results/network_model_assignments.csv` is joined to route records on normalized `(city, route_id)` keys. Duplicate keys disable the join and produce a warning.
4. EDA uses saved route-hour and stop-usage files when valid. Stop-coordinate charts show point coordinates only; they do not draw route geometry or infer missing locations.
5. Clustering pages display saved K-Means/DBSCAN assignments, parameters and evaluation outputs. The PCA view is computed from prepared features for visualization only and does not change model assignments.
6. Optimization pages read the saved merge/split/frequency candidate files and separate frequency simulation. Comparisons use `current_vs_simulated_network_metrics.csv` as saved by Module 6.
7. Uploads are read in memory and checked for `city` and `route_id`; uploads are never written to the project or mixed into model outputs.

## Section-to-source mapping

| Dashboard section | Module 1-6 artifacts used |
|---|---|
| Home | Raw route feature files, prepared data, saved assignment tables |
| Dataset Overview | `data/processed/routes_ml_ready.csv`, `X_train.csv`, `X_validation.csv`, raw route features |
| Exploratory Data Analysis | `module3_eda.ipynb`, `module3_eda.py`, route features, route-hour summaries, valid stop-coordinate files |
| Route Analysis | Route feature tables and saved assignment join |
| Clustering Results | `models/model_index.json`, K-Means/DBSCAN NPZ/JSON, Module 5 metrics and Module 6 network assignments |
| Machine Learning Predictions | Module 6 classifier-availability status and saved cluster assignments; supervised models are unavailable in the supplied project |
| Route Optimization | `optimization_suggestions.csv`, `merge_review_candidates.csv`, `split_review_candidates.csv`, `potential_route_review.csv`, simulated network CSV |
| Current vs Optimized Results | `current_vs_simulated_network_metrics.csv` |
| About / Project Information | Root README, Modules 2-6 notebooks/scripts, saved manifests and reports |

## Interpretation labels

- **Actual**: read directly from an existing route table, saved model output, or Module 6 metric file.
- **Derived**: computed in the dashboard from loaded rows (for example, a city count, histogram or correlation). The method is shown in the caption.
- **Predicted**: not displayed for Random Forest or XGBoost because this project contains neither trained classifier artifacts nor target labels. Saved cluster assignments are labeled as clustering outputs, not supervised predictions.
- **Simulated / Proposed**: the saved Module 6 frequency sensitivity scenario and planner-review candidates. They are not operational recommendations or validated outcomes.

## Data limitations

- The model-ready dataset contains 12,660 route records from Bengaluru, Chennai, Delhi, Hyderabad and Pune. Module 1 has integrated data for additional cities, but they are not part of this Module 4-6 model-ready dataset.
- The records describe schedules. They do not contain observed passenger counts, occupancy, crowding, or validated demand.
- No Random Forest/XGBoost trained models or labels are present. No classifier prediction, confidence or score is fabricated.
- Merge/split candidates are based on aggregate overlap/route-feature evidence. Stop sequences, transfer paths, fleet/capacity constraints and route-coverage checks are unavailable.
- The saved simulation is frequency-only. Unique network-wide stop coverage is not fully available for the five-city network and is not presented as a measured scenario result.
- Stop coordinates exist only in some stop-usage files; route geometry and a full all-city stop map are not supplied.
- DBSCAN's Module 6 inference uses a nearest saved core sample approximation because DBSCAN has no native predict operation. The dashboard displays the saved assignment and its caveat.

## Performance and accessibility

CSV loads and model availability checks are cached. Heavy PCA scatter is sampled for display and cached. Decorative motion is local-only, may be disabled in the sidebar and is suppressed by `prefers-reduced-motion`. Charts retain text labels and captions so animation never carries unique data meaning. The default interface uses only local dependencies; no CDN fonts or external map tile requests are made.
