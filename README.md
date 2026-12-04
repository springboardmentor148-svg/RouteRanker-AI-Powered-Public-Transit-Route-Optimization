# RouteRanker – AI-Powered Public Transit Route Optimization

## 1. Project Overview

RouteRanker is an AI-assisted public transit analytics and route investigation project developed to analyse public transportation networks using General Transit Feed Specification (GTFS) data.

The project processes transit data from eight Indian cities, performs data validation and quality assessment, engineers route-level operational features, applies clustering and machine-learning techniques, and presents the results through an interactive Streamlit dashboard.

RouteRanker aims to support evidence-based investigation of public transit routes and identify areas that may require operational review.

**Important:** The project uses timetable-derived operational indicators and proxy labels. Its predictions should not be interpreted as verified measurements of passenger demand, actual route efficiency, or passenger satisfaction.

## 2. Project Objectives

- Collect and organize GTFS datasets from multiple cities.
- Validate GTFS files and relationships between transit tables.
- Identify missing, inconsistent, and unusual schedule information.
- Perform exploratory data analysis.
- Engineer route-level operational features.
- Apply clustering techniques to identify patterns among routes.
- Develop machine-learning models for operational category prediction.
- Investigate routes requiring further data-quality or operational review.
- Present analytical findings through an interactive dashboard.

## 3. Project Development

The project was developed through the following stages:

| Stage | Main activities |
|---|---|
| Module 1 | GTFS data collection and organization |
| Module 2 | GTFS validation and relationship checking |
| Module 3 | Data-quality assessment and reporting |
| Module 4 | Data preprocessing and exploratory analysis |
| Module 5 | Route-level feature engineering, clustering and model development |
| Module 6 | Model inference, route investigation and quality auditing |
| Module 7 | Streamlit frontend and interactive dashboard development |

## 4. Dataset Overview

The project analyses GTFS-based public transit information from eight cities:

- Bangalore
- Chennai
- Dehli
- Gujarati
- Kochi
- Mumbai
- Pune
- Telangana

The processed route-level dataset contains:

- **10,514 routes**
- **8 cities**
- **16 engineered operational features**

Common GTFS files used in transit analysis include:

- `routes.txt` – route information.
- `trips.txt` – scheduled trips.
- `stops.txt` – stop information.
- `stop_times.txt` – scheduled arrival and departure times.
- `calendar.txt` – recurring service schedules.
- `calendar_dates.txt` – service-date exceptions.
- `shapes.txt` – geographic route shapes, when available.

## 5. Machine-Learning and Analytical Methods

### Clustering

The project uses:

- K-Means clustering.
- DBSCAN clustering.

Recorded Module 5 results:

| Method | Result |
|---|---|
| K-Means silhouette score | 0.6725 |
| DBSCAN clusters | 9 |
| DBSCAN noise points | 167 |
| DBSCAN silhouette score | 0.7196 |

### Classification

The project developed and evaluated:

- Random Forest
- XGBoost

Recorded Module 5 evaluation results:

| Metric | XGBoost | Random Forest |
|---|---:|---:|
| Accuracy | 0.9729 | 0.9710 |
| F1-score | 0.9730 | 0.9710 |

These classification results measure agreement with the project's proxy operational labels. They do not establish equivalent accuracy in predicting actual passenger demand or real-world route efficiency.

### Route Investigation

Module 6 integrates model outputs and data-quality findings to identify routes requiring further investigation.

The investigation considers timetable patterns, schedule anomalies, route-distance availability and other available operational indicators.

DBSCAN does not provide a native prediction method for unseen samples. The project's Module 6 assignment uses a nearest-core-sample heuristic; it should not be interpreted as native DBSCAN prediction.

## 6. Streamlit Dashboard – Module 7

The interactive dashboard integrates the available project datasets and analytical outputs.

### Dashboard pages

1. **Home / Project Overview** – introduction and project summary.
2. **Dataset Overview** – dataset statistics and available data.
3. **Exploratory Data Analysis** – visual exploration of route characteristics.
4. **Route Analysis** – individual route information and investigation findings.
5. **Clustering Results** – K-Means and DBSCAN analysis.
6. **Machine Learning Predictions** – classification results and predictions.
7. **Optimization Recommendations** – proposed actions based on route investigation.
8. **Current Conditions vs Proposed Optimization Actions** – comparison of existing conditions and suggested actions.
9. **About / Methodology** – project methodology and limitations.

The current-versus-proposed page presents baseline information and proposed review actions. It does not represent a completed simulation of operational improvements.

## 7. Technology Stack

- Python
- Pandas
- NumPy
- Scikit-learn
- XGBoost
- Joblib
- Streamlit
- Plotly
- Matplotlib
- GTFS
- Git and GitHub

## 8. Project Setup

### Prerequisites

- Python 3.12 or a compatible Python version for the dashboard.
- Git.
- The project repository and its required processed datasets and model files.

### Clone the repository

```bash
git clone https://github.com/springboardmentor148-svg/RouteRanker-AI-Powered-Public-Transit-Route-Optimization.git
cd RouteRanker-AI-Powered-Public-Transit-Route-Optimization
```

### Create a virtual environment

Windows:

```bash
py -3.12 -m venv .venv-dashboard
```

Activate it in Git Bash:

```bash
source .venv-dashboard/Scripts/activate
```

### Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Run the dashboard

From the project root:

```bash
streamlit run app.py
```

Open the local URL displayed in the terminal, normally:

```text
http://localhost:8501
```

## 9. Important Project Files

The project includes analytical scripts, processed datasets, trained models, reports and dashboard components.

Important output locations include:

- `reports/` – processed route features, clustering outputs, model metrics and analytical reports.
- `models/` – trained machine-learning models and supporting files.
- `outputs/module6/` – Module 6 inference, route investigation and data-quality outputs.
- `dashboard/` – dashboard data-loading and visualization components.
- `app.py` – Streamlit dashboard entry point.
- `requirements.txt` – Python dependencies.

The dashboard requires the relevant processed datasets and model-related outputs to be available in their expected project locations.

## 10. Project Limitations

- GTFS timetable data does not directly provide passenger counts, occupancy or passenger demand.
- Operational categories are based on engineered proxy labels.
- Classification metrics measure reproduction of those proxy labels.
- Module 6 inference was performed on the same 10,514-route dataset used in the earlier project pipeline; it is not an independent unseen-data generalization test.
- Some routes have unavailable or incomplete geographic distance information.
- DBSCAN inference uses a nearest-core-sample heuristic.
- The current dashboard does not contain a completed before-and-after operational optimization simulation.
- Proposed recommendations require further validation using real operational and passenger data.

## 11. Future Improvements

- Integrate passenger demand and occupancy datasets.
- Improve geographic route-distance coverage.
- Validate model performance on independent datasets.
- Develop a proper route optimization and simulation framework.
- Evaluate proposed changes using travel time, service frequency and passenger waiting-time indicators.
- Extend the dashboard with additional interactive analysis.

## 12. Project Status

**Module 7 – Frontend Development and Interactive Dashboard Development**

The Streamlit dashboard has been implemented with nine interactive pages and integrated with the available project datasets and analytical outputs.

Further improvements may include independent model validation, passenger-demand integration and actual optimization simulation.

## 13. Author

**Lee Rangwani**

GitHub: https://github.com/springboardmentor148-svg/RouteRanker-AI-Powered-Public-Transit-Route-Optimization