# RouteRanker – Technical Documentation



## 1. Project Overview



RouteRanker is an AI-powered public transit route analysis and optimization project. It uses General Transit Feed Specification (GTFS) data, Python, machine learning, and Streamlit to analyze public transportation routes and schedules.



The project studies five Indian cities:

\- Ahmedabad

\- Chennai

\- Hyderabad

\- Mumbai

\- Pune



## 2. Project Objectives



\- Process and validate GTFS datasets.

\- Analyze routes, trips, stops, and schedules.

\- Generate route-level features.

\- Identify route patterns using clustering algorithms.

\- Classify route categories using machine learning.

\- Explore hypothetical schedule optimization scenarios.

\- Display results through an interactive dashboard.



## 3. Technologies Used



| Technology | Purpose |

|---|---|

| Python | Programming language |

| Pandas | Data processing |

| NumPy | Numerical operations |

| Scikit-learn | Machine learning |

| XGBoost | Classification |

| Joblib | Model and pipeline storage |

| Matplotlib | Data visualization |

| Seaborn | Statistical visualization |

| Streamlit | Interactive dashboard |

| GTFS | Public transit schedule data |



## 4. System Architecture



The project follows this workflow:



1\. Collect GTFS datasets.

2\. Convert GTFS files into structured CSV files.

3\. Validate data and relationships.

4\. Extract route-level features.

5\. Clean and preprocess the dataset.

6\. Apply machine learning algorithms.

7\. Generate model predictions and hypothetical optimization results.

8\. Display the outputs through the Streamlit dashboard.



## 5. Module Description



### Module 1 – GTFS Conversion and Validation

\- Converts GTFS files into CSV format.

\- Validates routes, trips, stops, and stop-time relationships.

\- Checks missing values, duplicates, and invalid records.



### Module 2 – Route-Level Feature Engineering

\- Extracts route and schedule information.

\- Generates route-level indicators.

\- Examines trip counts, stop counts, and schedule characteristics.



### Module 3 – Route Data Analysis

\- Analyzes route-level features.

\- Examines schedule patterns and route relationships.

\- Generates indicators for further processing.



### Module 4 – Data Preprocessing

\- Handles missing values.

\- Removes unsuitable records.

\- Prepares numerical and categorical features.

\- Saves the preprocessing pipeline and processed datasets.



### Module 5 – Machine Learning

Clustering algorithms:

\- K-Means

\- DBSCAN



Classification algorithms:

\- Random Forest

\- XGBoost



The models identify patterns and classify route categories using the available training data.



### Module 6 – Model Inference and Route Optimization

\- Applies trained models to route data.

\- Analyzes route patterns.

\- Examines hypothetical schedule modification scenarios.

\- Compares scheduled trip counts before and after simulated changes.



### Module 7 – Interactive Dashboard and Documentation

\- Develops the Streamlit dashboard.

\- Integrates datasets, model outputs, and visualizations.

\- Provides interactive filters and downloadable results.

\- Documents the project workflow and limitations.



## 6. Machine Learning Evaluation



The classification models were evaluated using the available Chennai dataset.



| Metric | Random Forest | XGBoost |

|---|---:|---:|

| Accuracy | 99.58% | 99.58% |

| F1 Score | 99.24% | 99.25% |



These results represent performance on the available evaluation data and do not establish generalization across all five cities.



## 7. Dashboard Description



The RouteRanker dashboard contains nine pages:



1\. **Home:** Project introduction and summary.

2\. **Dataset Overview:** Displays dataset information and filters.

3\. **Exploratory Data Analysis:** Presents data patterns and visualizations.

4\. **Route Analysis:** Displays route-level information.

5\. **Clustering Results:** Presents K-Means and DBSCAN results.

6\. **Model Predictions:** Displays classification predictions.

7\. **Route Optimization:** Explores hypothetical schedule changes.

8\. **Metrics Comparison:** Compares machine learning model performance.

9\. **About:** Displays project details and information.



## 8. Installation and Execution



### Requirements

\- Python

\- pip

\- Required project datasets and model files



### Setup Commands



Run the following commands from the project directory:



```powershell

py -m venv .venv

.\\.venv\\Scripts\\Activate.ps1

py -m pip install -r requirements.txt

```



### Run the Dashboard



```powershell

py -m streamlit run dashboard/app.py

```



Open the local URL displayed in the terminal.



## 9. Project Structure



\- `dashboard/` – Streamlit dashboard application.

\- `data/` – Raw and processed datasets.

\- `models/` – Trained machine learning models.

\- `module6/` – Module 6 outputs.

\- `notebook/` – Jupyter notebooks.

\- `reports/` – Project reports and documentation.

\- `src/` – Source code.

\- `visualizations/` – Generated charts.

\- `requirements.txt` – Python dependencies.

\- `README.md` – Project overview and setup instructions.



## 10. Limitations



\- GTFS data represents planned schedules, not actual passenger counts.

\- The project does not measure real-time passenger occupancy or overcrowding.

\- Clustering results do not automatically indicate inefficient routes.

\- DBSCAN noise points are not necessarily inefficient routes.

\- Classification evaluation currently uses Chennai data.

\- Straight-line distance is not equivalent to actual road distance.

\- Optimization scenarios are hypothetical and require real-world validation.

\- A reduction in scheduled trips alone does not prove improved service quality.



## 11. Future Enhancements



\- Integrate actual passenger-count data.

\- Include road-network distances and travel times.

\- Validate optimization scenarios using operational constraints.

\- Expand model evaluation across multiple cities.

\- Improve model generalization using more representative datasets.

\- Explore real-time public transit information.



## 12. Conclusion



RouteRanker demonstrates how GTFS data analysis, machine learning, and interactive visualization can support public transit schedule analysis. It provides a structured platform for studying route patterns and exploring hypothetical schedule improvements.



**Project Title:** RouteRanker – AI-Powered Public Transit Route Analysis and Optimization

---

# 13. Milestone-wise Implementation and Outcomes

This section explains the work completed across the four project milestones, including the technologies, methods, and outputs.

## Milestone 1 – Data Collection and Feature Engineering (Weeks 1–2)

### Objective
Collect public transit GTFS data, understand its structure, validate the data, and create route-level features for analysis.

### Implementation

- Collected GTFS datasets from Mobility Database India for Ahmedabad, Chennai, Hyderabad, Mumbai, and Pune.
- Converted GTFS files into CSV format for easier processing.
- Worked with GTFS files such as routes, trips, stops, stop_times, and calendar information where available.
- Validated relationships between routes, trips, stops, and stop times.
- Checked missing values, duplicate records, and invalid schedule sequences.
- Created route-level features such as scheduled trip count, stop count, operating days, service hours, and estimated straight-line route distance.

### Technologies and Methods

- Python
- Pandas and NumPy
- GTFS data format
- Data cleaning and validation
- Route-level feature engineering

### Outputs Obtained

- Converted and validated GTFS datasets.
- Route-level feature dataset for further analysis.
- No unmatched relationships were reported in the GTFS validation checks.
- Duplicate records and invalid stop-time sequences were checked during validation.

### Milestone 1 Result

The collected and validated GTFS data was transformed into structured route-level information that could be used for exploratory analysis and machine learning.

## Milestone 2 – Exploratory Data Analysis and Data Processing (Weeks 3–4)

### Objective
Understand route and schedule patterns, identify useful features, and prepare datasets for machine learning.

### Implementation

- Analyzed route counts, scheduled trip counts, stop counts, and service characteristics across the five cities.
- Examined hourly scheduled-trip patterns.
- Generated charts to understand the distribution of route features.
- Studied relationships between numerical features using correlation analysis.
- Prepared numerical and categorical features for machine learning.
- Applied preprocessing techniques and generated the processed route dataset.
- Removed routes that did not have usable trip information for the selected analysis.

### Technologies and Methods

- Python
- Pandas and NumPy
- Matplotlib and Seaborn
- Exploratory Data Analysis (EDA)
- Correlation analysis
- Feature preprocessing and transformation

### Outputs Obtained

- Route analysis dataset containing 8,322 rows and 20 columns before final preprocessing.
- Final processed dataset containing 7,312 routes and 20 columns.
- EDA visualizations, including hourly trip patterns, feature distributions, correlation heatmaps, and route-related charts.
- Preprocessing outputs used in subsequent machine learning modules.

### Milestone 2 Result

The project produced a processed dataset containing 7,312 usable route records from five cities. The dataset was prepared for clustering and classification.

## Milestone 3 – Model Selection, Training, Inference and Route Optimization (Weeks 5–6)

### Objective
Apply machine learning algorithms to study route patterns, classify available route categories, and examine hypothetical schedule optimization scenarios.

### Implementation

**Clustering**

- Applied K-Means clustering to group routes based on their features.
- Used the elbow method and silhouette evaluation to examine clustering performance.
- Applied DBSCAN to identify dense groups and noise points.
- Compared clustering evaluation metrics.

**Classification**

- Trained Random Forest and XGBoost classification models.
- Used the available Chennai classification dataset containing 4,721 records.
- Evaluated the models using classification metrics such as accuracy and F1 score.

**Inference and Scenario Analysis**

- Applied trained model outputs to the available route dataset.
- Examined hypothetical schedule modification scenarios.
- Compared original scheduled trip counts with simulated trip counts.
- Generated route-level and city-level comparison outputs.

### Technologies and Methods

- Python
- Scikit-learn
- XGBoost
- K-Means
- DBSCAN
- Random Forest
- Classification evaluation
- Model inference and hypothetical scenario simulation

### Outputs Obtained

- K-Means model with four clusters.
- DBSCAN model using eps = 0.3 and min_samples = 10.
- K-Means silhouette score: approximately 0.8654.
- DBSCAN silhouette score: approximately 0.8663.
- Classification dataset: 4,721 records.
- Random Forest accuracy: approximately 99.58%.
- XGBoost accuracy: approximately 99.58%.
- Random Forest F1 score: approximately 99.24%.
- XGBoost F1 score: approximately 99.25%.

The classification evaluation represents the available Chennai dataset and should not be interpreted as proof of equivalent performance across all five cities.

### Hypothetical Optimization Result

| Measurement | Result |
|---|---:|
| Original scheduled trips | 216,854 |
| Simulated scheduled trips | 216,514 |
| Simulated trip reduction | 340 |
| Reduction percentage | Approximately 0.157% |
| Routes with simulated reductions | 2 |

The two route-level reductions occurred in Hyderabad. These are outputs of a hypothetical schedule simulation, not actual changes made by a public transport operator.

### Milestone 3 Result

The project produced clustering and classification outputs and demonstrated a basic schedule-based scenario comparison. The results help study route patterns but require operational and real-world validation before implementation.

## Milestone 4 – Visualization, Dashboard and Final Documentation (Weeks 7–8)

### Objective
Develop an interactive dashboard to present project data, analysis, machine learning outputs, and hypothetical optimization results.

### Implementation

- Developed an interactive dashboard using Streamlit.
- Integrated processed datasets and generated model outputs.
- Created nine dashboard pages for presenting different parts of the project.
- Added visualizations, data summaries, filters, and result comparisons.
- Prepared project documentation, installation instructions, and project structure details.
- Captured screenshots of the completed dashboard for final evidence.

### Technologies and Methods

- Python
- Streamlit
- Pandas and NumPy
- Matplotlib and Seaborn
- Scikit-learn
- XGBoost
- CSV-based data integration
- Interactive dashboard development

### Dashboard Pages

1. Home
2. Dataset Overview
3. Exploratory Data Analysis
4. Route Analysis
5. Clustering Results
6. Model Predictions
7. Route Optimization
8. Metrics Comparison
9. About

### Main Dashboard Outputs

| KPI | Value |
|---|---:|
| Total routes | 7,312 |
| Cities covered | 5 |
| Original scheduled trips | 216,854 |
| K-Means clusters | 4 |
| DBSCAN clusters | 4 |
| Routes with simulated reductions | 2 |
| Simulated trips reduced | 340 |

### Milestone 4 Result

The Streamlit dashboard was launched successfully, and all nine pages were opened and checked. Screenshots were saved in the `reports/screenshots/` folder as project evidence.

---

# 14. Testing and Verification Evidence

The following checks were performed during final project verification.

| Test | Result |
|---|---|
| Git working-tree check before final evidence collection | Passed |
| Dashboard Python compilation | Passed |
| Dashboard CSV loading | Passed |
| Dashboard KPI output validation | Passed |
| City-wise trip output validation | Passed |
| Simulated route output validation | Passed |
| Streamlit dashboard startup | Passed |
| Opening all nine dashboard pages | Passed |
| Dashboard screenshot collection | Completed |
| Machine learning pickle loading | Blocked by Windows Code Integrity policy |

### Environment Note

During the final model-loading test, Windows Code Integrity blocked certain scikit-learn compiled Python files. This is an operating-system security restriction in the current environment. The model-loading test could therefore not be completed on this machine. The restriction was not bypassed or disabled.

The dashboard startup and page checks were completed separately and succeeded. Successful dashboard navigation should not be interpreted as confirmation that every saved model file was independently loaded and tested.

### Dashboard Screenshots

The following screenshots are stored in `reports/screenshots/`:

1. ![Dashboard Overview](screenshots/01_dashboard_overview.png)
2. ![Dashboard Page](screenshots/02_page2_top.png)
3. ![Data Validation](screenshots/03_data_validation.png)
4. ![Route Analysis](screenshots/04_route_analysis.png)
5. ![Clustering Analysis](screenshots/05_clustering_analysis.png)
6. ![Classification Analysis](screenshots/06_classification_analysis.png)
7. ![Route Optimization](screenshots/07_route_optimization.png)
8. ![Scenario Comparison](screenshots/08_scenario_comparison.png)
9. ![Project Summary](screenshots/09_project_summary.png)

---

# 15. Overall Project Completion

RouteRanker was developed through four milestones, from GTFS data collection and feature engineering to machine learning, hypothetical schedule analysis, and interactive dashboard development.

The implemented project uses GTFS schedule information from five Indian cities. It provides route-level analysis, clustering, classification, and hypothetical schedule comparisons through a Streamlit dashboard.

The original proposal included passenger usage analysis and overcrowding-related insights. However, actual passenger-count data was not available in the selected datasets. Therefore, the implemented analysis is based on scheduled service information and should not be treated as actual passenger occupancy or ridership measurement.

The project is a research and demonstration prototype. Real-world deployment would require passenger-count data, operational constraints, transport-authority validation, and further testing.

