

# RouteRanker – AI-Powered Public Transit Route Optimization

## 1. Project Overview

RouteRanker is a public transit route analysis and optimization project built using General Transit Feed Specification (GTFS) data. The project analyses transit routes and scheduled trips across five Indian cities:

- Bangalore
- Hyderabad
- Delhi
- Mumbai
- Pune

The project combines data collection, preprocessing, exploratory data analysis, route feature engineering, clustering, machine-learning prediction, route optimization analysis, and an interactive Streamlit dashboard.

The dashboard brings together outputs from earlier modules so users can explore route information, visualizations, clustering results, model predictions, and simulated optimization scenarios in one application.

### Project scope

This project uses scheduled GTFS information. It does not contain passenger-demand measurements and does not establish actual overcrowding. Route optimization outputs are simulated analysis results and must not be presented as confirmed real-world service changes or improvements.

## 2. Project Objectives

The main objectives are to:

1. Work with the GTFS data used throughout the project.
2. Prepare and validate transit data for analysis.
3. Explore route and scheduled-trip characteristics.
4. Generate route-level features for machine-learning analysis.
5. Group similar routes using K-Means and DBSCAN.
6. Estimate scheduled trip counts using trained prediction models.
7. Examine possible route and trip-frequency optimization scenarios.
8. Compare existing scheduled values with simulated outputs.
9. Present project results through an interactive dashboard.
10. Document the implementation, results, assumptions, and limitations for final submission.

## 3. Project Workflow

The project follows this general workflow:

1. **Data collection:** obtain the GTFS data used for the selected cities.
2. **Data inspection and preparation:** examine the data structure and prepare relevant files.
3. **Exploratory data analysis:** understand route characteristics and scheduled-trip patterns.
4. **Feature engineering:** create route-level features for analysis and modelling.
5. **Clustering:** apply K-Means and DBSCAN to group similar routes.
6. **Inference and optimization analysis:** generate route-level results and simulated scenarios.
7. **Prediction modelling:** train and evaluate models for scheduled trip-count estimation.
8. **Dashboard development:** integrate available processed data and outputs into Streamlit.
9. **Testing and documentation:** verify the application and prepare the final project documentation.

## 4. Modules and Implementation Details

### Module 1 – Data Collection and Initial Inspection

**Purpose:** Prepare the source transit data for the project.

The module begins with the GTFS data used for the selected cities. The data is inspected to understand the available files, fields, and transit information.

The work includes:

- Identifying the available GTFS files.
- Inspecting their structure and columns.
- Understanding which files contain route, trip, stop, and service information.
- Organizing the source data for subsequent processing.

**Output:** Source data organized for the next stages of the project.

**Technologies:** Python, Pandas, GTFS data files.

### Module 2 – Data Processing and Route-Level Data Preparation

**Purpose:** Prepare route-related data for analysis.

This module processes the source data and creates route-level and scheduled-trip summaries for later analysis.

The work includes:

- Loading and processing the existing GTFS data.
- Preparing route profiles and relevant scheduled-trip summaries.
- Combining data for the selected cities where required.
- Saving processed outputs for EDA, route analysis, and dashboard integration.
- Identifying missing values in route-level metrics.

**Output:** Processed route profiles and scheduled-trip summaries.

**Technologies:** Python, Pandas, NumPy.

### Module 3 – Exploratory Data Analysis (EDA)

**Purpose:** Understand the processed transit data before applying machine-learning methods.

The analysis includes:

- Reviewing dataset dimensions, columns, and data types.
- Examining missing values and data quality.
- Summarizing route and trip characteristics.
- Comparing route distributions across cities.
- Visualizing relevant features and scheduled-trip patterns.
- Identifying patterns that may be useful for later analysis.

**Output:** EDA summaries, charts, and observations documented in the Module 3 notebook or report.

**Technologies:** Python, Pandas, Matplotlib, Seaborn, and other visualization tools used in the notebook.

### Module 4 – Route Feature Preparation and Data Quality Analysis

**Purpose:** Investigate route-level data quality and prepare features for downstream modelling.

The Module 4 notebook documents data-quality checks and feature preparation using route-level data from earlier modules.

The work includes:

- Generating route-level missing-value reports.
- Creating and reviewing headway missing-value reports.
- Investigating missing headway values, including stop-sequence checks.
- Inspecting records with stop sequence zero and missing headway.
- Comparing relevant Delhi records with the original Delhi `stop_times` data.
- Preparing headway-quality and outlier-verification reports.
- Generating an IQR-based outlier summary.
- Reviewing duplicate records and repeated feature combinations.
- Encoding city information and selecting numerical route features.
- Identifying route records with complete numerical features.
- Saving the processed feature dataset and documenting assumptions and limitations.

**Output:** Route feature-preparation results and data-quality reports, including missing-value, headway-quality, outlier, duplicate-investigation, and assumptions/limitations documentation.

**Technologies:** Python, Pandas, NumPy, and Scikit-learn where used in the notebook.

**Important interpretation:** Outlier and duplicate checks support data-quality investigation. They do not automatically establish that a route is invalid or should be removed. Any filtering of records should follow the notebook’s documented processing rules.

### Module 5 – Route Clustering

**Purpose:** Group routes with similar characteristics.

The project uses K-Means and DBSCAN to examine different ways of grouping routes.

The selected route features include:

- Scheduled trip count
- Distinct stop count
- Average stops per trip

The work includes:

- Preparing eligible route records and selected features.
- Applying the required preprocessing and scaling.
- Applying K-Means and selecting the number of clusters.
- Applying DBSCAN to identify density-based groups and noise points.
- Evaluating clustering results using metrics such as Silhouette Score and Davies–Bouldin Index.
- Saving cluster assignments and route-level details for later use.

**Output:** Cluster assignments, evaluation results, and route-level clustering files.

**Important interpretation:** A cluster represents similarity based on the selected features. It should not automatically be described as an efficient or inefficient route.

### Module 6 – Inference and Route Optimization Analysis

**Purpose:** Use route analysis and clustering outputs to investigate possible optimization scenarios.

The work includes:

- Applying the available clustering results to eligible route records.
- Identifying route candidates for further investigation.
- Preparing simulated scheduled-trip or frequency scenarios.
- Comparing existing scheduled values with simulated values.
- Recording the assumptions and limitations of the optimization analysis.

Candidate categories may include low-trip-count routes, high-trip-count routes, DBSCAN noise points, and ambiguous records, depending on the generated outputs.

**Output:** Route-level inference results, optimization candidates, simulated schedule data, and comparison files.

**Important interpretation:** These are simulated analysis results. They do not confirm that routes should be merged or split, that schedules should be changed, or that real-world service has improved. Operational decisions require additional validation.

### Module 7 – Streamlit Dashboard Development

**Purpose:** Present outputs from earlier modules through one interactive application.

The dashboard loads existing project data and generated outputs. Its sections include:

1. **Overview:** project objective and summary.
2. **Dataset:** dataset preview, dimensions, columns, and available statistics.
3. **EDA:** charts and summaries from exploratory analysis.
4. **Route Analysis:** route characteristics and comparisons.
5. **Clustering Results:** K-Means and DBSCAN results, including filtering and noise points where available.
6. **Model Predictions:** prediction results and model metrics where trained models and outputs are available.
7. **Route Optimization:** candidate routes and simulated optimization scenarios.
8. **Current vs Optimized Results:** comparison of existing and simulated values.
9. **About:** project methodology, technologies, assumptions, and limitations.

The dashboard is intended to make project outputs easier to explore without requiring users to run every notebook separately.

#### Prediction scope

Random Forest and XGBoost estimate **scheduled GTFS trip counts from route features**. They do not predict passenger demand, passenger counts, or overcrowding.

#### Dashboard availability

The dashboard should be described as available in the repository only after its source code and required files have been committed or included in the final submission package. If the files are only stored locally, state that clearly.

**Output:** Streamlit dashboard source code, dependency list, dashboard documentation, and screenshots, where included in the final submission.

### Module 8 – Final Documentation, Testing, and Submission

**Purpose:** Complete the project and prepare the final submission.

The Module 8 instructions require documentation covering all four milestones. For each milestone, the documentation should explain:

- What was implemented.
- The technologies and methods used.
- The outputs obtained.
- Relevant screenshots.

The final work includes:

- Completing pending implementation or integration.
- Testing the dashboard and project workflow.
- Documenting all four milestones.
- Explaining the methods and technologies used.
- Recording actual outputs and results.
- Including relevant screenshots.
- Updating the README with installation and execution instructions.
- Preparing the source code and required dependencies.
- Checking that the final submission package is complete.

**Output:** Final source code, updated README, technical documentation, milestone documentation, screenshots, and the project submission package.

**Status:** Update this section after final testing and submission. Do not mark the project as submitted until submission has actually been completed.

## 5. Dataset and Project Outputs

The project uses the GTFS data and processed outputs generated in earlier modules.

The processed data may include route profiles, scheduled-trip summaries, route features, clustering results, prediction metrics, and simulated optimization comparisons.

The dashboard should use actual files generated by the project. It should not use manually invented sample results to demonstrate functionality.

Refer to the notebooks, reports, and processed-data directory for the exact output files and values.

## 6. Machine-Learning Methods

### K-Means

K-Means groups route records into a selected number of clusters based on the chosen route features.

### DBSCAN

DBSCAN groups records based on density and can identify noise points that do not belong to a dense group.

### Random Forest and XGBoost

Random Forest and XGBoost are used, where trained models and required input features are available, to estimate scheduled GTFS trip counts.

Report model performance using the actual evaluation results generated by the project. Do not describe these models as passenger-demand prediction models.

## 7. Route Optimization Analysis

The optimization analysis examines possible changes using the outputs generated in Module 6.

The dashboard may display:

- Routes selected for further investigation.
- Low- or high-trip-count candidates.
- DBSCAN noise points.
- Existing scheduled values.
- Simulated scheduled values.
- Differences between existing and simulated results.

These outputs are not verified operational recommendations. A change in the number of routes or scheduled trips does not by itself prove that the transit network has improved.

Additional validation would require information such as passenger demand, service coverage, route distance, travel time, operational constraints, and transit-agency requirements.

## 8. Implementation Structure

The structure below describes the main project areas. Use the actual filenames and folders present in the final repository when documenting the detailed structure.

```text
RouteRanker/
├── README.md
├── requirements.txt
├── dashboard/
│   └── dashboard application and model-training code
├── data/
│   ├── raw/
│   │   └── source GTFS data
│   └── processed/
│       └── outputs generated by the project modules
├── notebooks/
│   └── notebooks for project modules
└── reports and submission documentation
```

Do not add files to this structure unless they exist in the final project. If source data or generated outputs are not included in the repository, explain how they are provided or accessed.

## 9. Installation and Execution

### Prerequisites

- Python installed
- Git, if obtaining the project from the repository
- Required project data and generated output files

### Install dependencies

From the project root directory, run:

```bash
pip install -r requirements.txt
```

### Run the dashboard

```bash
streamlit run dashboard/app.py
```

Streamlit will display a local URL in the terminal. Open that URL in a browser to use the dashboard.

If the dashboard requires processed data or model files, ensure those files are present in the expected project directories before running it.

## 10. Technologies Used

The project uses the following technologies where applicable:

- **Python:** project implementation and analysis
- **Pandas and NumPy:** data processing and numerical operations
- **Scikit-learn:** preprocessing, clustering, and model evaluation
- **XGBoost:** gradient-boosting prediction model
- **Streamlit:** interactive dashboard
- **Plotly, Matplotlib, and Seaborn:** data visualization
- **Git and GitHub:** source-code version control

The exact dependencies are listed in `requirements.txt`.

## 11. Testing and Validation

Before final submission, verify the following:

- The project files and required data are present or their access is documented.
- The dashboard starts using the documented command.
- All dashboard sections open and display the expected content.
- Dataset filters and route or cluster selections work correctly.
- Charts and tables use the project’s actual data.
- Prediction metrics and model outputs are loaded from generated files.
- Missing or unavailable files are handled clearly.
- Simulated optimization results are labelled as simulated.
- No unsupported passenger-demand or real-world improvement claims are made.
- The README instructions match the final project structure.
- Screenshots and documentation are included in the submission package.

Record known issues or limitations in the technical documentation.

## 12. Final Documentation and Submission Checklist

Mark each item only after verifying it.

- [x] Source code for all required modules is included.
- [x] Existing dataset and required processed outputs are included or their access is documented.
- [x] Trained model files are included if required for dashboard execution.
- [x] `requirements.txt` is updated.
- [x] README installation and execution instructions are correct.
- [x] Documentation covers all four milestones.
- [x] Each milestone explains implementation, technologies, methods, and outputs.
- [x] Dashboard technical documentation is included.
- [x] Assumptions and limitations are documented.
- [x] Relevant screenshots are included.
- [x] Dashboard and project workflow have been tested.
- [x] Final submission package has been checked.
- [x] Submission has been completed and confirmed.

## 13. Limitations

- The project is based on scheduled GTFS data.
- Passenger-demand and actual overcrowding measurements are not available.
- Prediction models estimate scheduled trip counts, not passenger demand.
- Clustering results depend on selected features and preprocessing.
- Optimization outputs are simulated and have not been verified as real-world service changes.
- Additional data and operational validation are required before applying proposed changes.

## 14. Project Completion Status

Modules 1–7 cover the project’s data preparation, analysis, modelling, optimization analysis, and dashboard development.

Module 8 is the final documentation, testing, and submission stage. Update this section with the actual completion date and submission status only after all required work has been completed.

**Final status:** In progress.

Update this status to **Completed** only after final testing and submission have been completed and confirmed.

Completed.

