
# Module 7 — Assumptions and Limitations

## 1. Data Assumptions

- The dashboard uses the existing processed GTFS data from the earlier RouteRanker modules.
- The route profile contains scheduled-trip and route-characteristic information.
- Missing values are handled according to the dashboard’s data-processing logic; records with missing values may be excluded from specific analyses or predictions.
- GTFS scheduled trips are not actual passenger counts.

## 2. EDA Limitations

- EDA charts describe the available processed route data.
- Correlation shows association between numeric features; it does not establish causation.
- Results may be affected by missing or incomplete source data.

## 3. Clustering Limitations

- K-Means and DBSCAN group routes using the selected features.
- Cluster labels indicate groups, not route quality, efficiency, or passenger demand.
- DBSCAN noise points are records not assigned to a regular cluster under the configured parameters; they are not automatically invalid routes.

## 4. Prediction Assumptions and Limitations

- Random Forest and XGBoost estimate scheduled GTFS trip counts from route features.
- Predictions are estimates and may differ from actual scheduled values.
- The models do not predict passenger demand, passenger counts, or overcrowding.
- Model performance is evaluated using the available held-out test data and reported metrics.

## 5. Optimization Limitations

- Module 6 outputs are simulated trip-frequency adjustments based on the project’s implementation.
- Simulated results are not confirmed real-world service changes or proven improvements.
- Route merging and route splitting have not been implemented or validated.
- No route merge/split recommendations or impacts are claimed.
- Operational use would require additional validation, including service coverage and real-world transit constraints.

## 6. General Limitations

- The dashboard depends on the availability and quality of the project’s processed files and trained model artifacts.
- The dashboard does not use real-time traffic or passenger-demand observations.
- Findings should be interpreted within the scope of the available GTFS data and project methods.
