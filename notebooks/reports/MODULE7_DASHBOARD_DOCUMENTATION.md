
# Module 7 — RouteRanker Dashboard Documentation

## 1. Overview

RouteRanker is an AI-powered public transit route optimization project using GTFS data from Bangalore, Delhi, Hyderabad, Mumbai, and Pune.

Module 7 brings together processed route data, exploratory analysis, clustering results, model predictions, and simulated optimization outputs in an interactive Streamlit dashboard.

## 2. Technologies Used

- Python
- Streamlit
- Pandas and NumPy
- Plotly
- Matplotlib and Seaborn
- Scikit-learn
- Random Forest
- XGBoost
- Joblib

## 3. Dashboard Structure

The dashboard contains these main sections:

1. Project Overview
2. Dataset Overview
3. Exploratory Data Analysis
4. Route Analysis
5. Clustering Analysis
6. Model Predictions
7. Optimization Analysis
8. Current vs. Simulated Results
9. About / Project Information

## 4. Data Sources

The dashboard uses existing processed outputs from Modules 2, 5, and 6, along with Module 7 prediction artifacts.

- Module 2: processed route profile and time-based trip data
- Module 5: K-Means and DBSCAN clustering results
- Module 6: optimization candidates, simulated schedule, and comparison outputs
- Module 7: trained prediction models and evaluation metrics

## 5. Exploratory Data Analysis

The EDA section displays:

- Route records by city
- Route records by route type
- Scheduled trip-count distribution
- Distinct stops per route
- Average stops per trip
- Correlation heatmap of available numeric route features

Charts are generated from the project’s processed route-profile data.

## 6. Clustering

The dashboard displays the available K-Means and DBSCAN clustering results, including cluster assignments, route details, and DBSCAN noise points.

Clusters represent similarity based on the selected features. They are not automatically labels of route efficiency.

## 7. Model Predictions

The dashboard integrates the trained Random Forest and XGBoost models and displays evaluation metrics and route-level predictions.

The models estimate scheduled GTFS trip counts. They do not predict passenger demand or passenger counts.

## 8. Optimization Analysis

The dashboard displays available Module 6 optimization candidates, simulated trip-frequency adjustments, and current-versus-simulated comparisons.

The results are simulations and are not confirmed real-world service changes.

Route merging and splitting scenarios have not been implemented or validated. No merge or split recommendations are presented as completed results.

## 9. Running the Dashboard

Install the project dependencies:

```bash
pip install -r requirements.txt
```

Run the dashboard from the project root:

```bash
streamlit run dashboard/app.py
```

## 10. Limitations


- The analysis uses available GTFS data and processed project outputs.
- The prediction models estimate scheduled trip counts, not passenger demand.
- The dashboard does not establish actual overcrowding or passenger counts.
- Optimization outputs are simulated and require further validation before operational use.
- Route merging and splitting are not implemented or validated.
- Real-world service changes should not be inferred from the simulated results alone.
