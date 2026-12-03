# RouteRanker – AI-Powered Public Transit Route Optimization

RouteRanker is a public-transit analysis project that uses General Transit Feed Specification (GTFS) schedule data from seven Indian cities. It processes route and service information, applies data analysis and machine-learning techniques, investigates possible network changes, and presents the results through an interactive Streamlit dashboard.

The project currently includes data from **Ahmedabad, Bengaluru, Chennai, Delhi, Hyderabad, Kochi, and Pune**. The dashboard provides a consolidated view of **14,097 route records**.

## Project Modules

| Module | Name | Main purpose |
|---|---|---|
| 1 | GTFS Data Collection | Collects and inspects the available GTFS source data. |
| 2 | Data Processing and Feature Engineering | Cleans the source data and creates route-level and service-related features. |
| 3 | Exploratory Data Analysis (EDA) | Explores route patterns, compares cities, and produces analysis summaries and visualizations. |
| 4 | Data Preprocessing | Prepares model-ready data, creates training and validation splits, and saves the fitted preprocessing pipeline. |
| 5 | Model Development and Insights | Applies clustering and classification methods and saves model outputs and analysis reports. |
| 6 | Inference and Optimization | Applies saved models to route data and generates route investigation results and what-if network simulations. |
| 7 | Interactive Dashboard | Presents the outputs of the earlier modules in a single interactive Streamlit application. |

## Dashboard Features

The Streamlit dashboard includes six main sections:

- **Overview:** Summarizes the network and key route and service metrics.
- **Rankings and Explorer:** Lets users filter, explore, and compare routes.
- **Model Insights:** Displays selected clustering and classification outputs.
- **Investigations:** Shows route candidates and suggestions for further examination.
- **Scenario Lab:** Compares the current schedule-based network with simulated changes.
- **Data Quality:** Presents information that helps users understand the source data and its limitations.

The sidebar includes city filters for the seven cities. Dashboard results update according to the selected cities.

## Technology Stack

- **Language:** Python
- **Dashboard:** Streamlit
- **Data processing:** Pandas, NumPy
- **Visualization:** Plotly, Matplotlib, Seaborn
- **Machine learning:** Scikit-learn, XGBoost (used by the Module 5 workflow when available)
- **Model persistence:** Joblib
- **Additional analysis:** SciPy and Folium are used by parts of the analysis workflow
- **Development:** Jupyter Notebook

## Repository Structure

```text
RouteRanker/
├── app.py                              # Streamlit dashboard (Module 7)
├── download_data_RouteRanker.py        # GTFS data download helper
├── run_module1_RouteRanker.py          # Module 1 runner
├── run_module2_RouteRanker.py          # Module 2 runner
├── run_module3_RouteRanker.py          # Module 3 runner
├── run_module4_RouteRanker.py          # Module 4 runner
├── run_module5_RouteRanker.py          # Module 5 runner
├── run_module6_RouteRanker.py          # Module 6 runner
├── requirements_streamlit.txt          # Dashboard dependencies
├── assets/
│   └── routebus_background.jpg
├── notebooks/                          # Notebooks for Modules 1–6
├── src/                                # Shared processing, analysis,
│                                       # modelling, inference and optimization code
├── data/
│   ├── raw/                            # Source GTFS feeds (not all are tracked)
│   ├── processed/                      # Processed route features and model inputs
│   ├── inference/                      # Module 6 inference outputs
│   └── simulated/                      # What-if simulation outputs
├── models/
│   └── module5/                        # Saved Module 5 models
└── reports/
    ├── figures/
    └── tables/                         # Analysis and dashboard tables
```

Some data and generated artifacts are created by running the pipeline. The repository includes the processed data, model files, and report tables needed by the current dashboard; the original GTFS source feeds are not all stored in Git.

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/springboardmentor148-svg/RouteRanker-AI-Powered-Public-Transit-Route-Optimization.git
cd RouteRanker-AI-Powered-Public-Transit-Route-Optimization
```

### 2. Create and activate a virtual environment

**Windows PowerShell:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dashboard dependencies

```bash
pip install -r requirements_streamlit.txt
```

To run the complete analysis pipeline or notebooks, additional libraries used by the modules may also be required. Install the relevant packages in the same environment, for example:

```bash
pip install matplotlib seaborn scikit-learn joblib scipy folium xgboost jupyter
```

## Running the Project

### Run the complete module pipeline

Run the modules in order because later modules use files produced by earlier ones:

```bash
python run_module1_RouteRanker.py
python run_module2_RouteRanker.py
python run_module3_RouteRanker.py
python run_module4_RouteRanker.py
python run_module5_RouteRanker.py
python run_module6_RouteRanker.py
```

Before running the processing modules, make sure the required GTFS feeds are available under the expected `data/raw/<city>/` folders. Refer to `download_data_RouteRanker.py` for the project's data download helper. Modules 2–6 generate their processed datasets, models, inference outputs, reports, and simulation files in the project folders.

### Run the dashboard

After the dashboard's required processed data, model files, and report tables are available, start Streamlit from the project root:

```bash
streamlit run app.py
```

Streamlit will print a local address in the terminal. Open that address in a browser to use the dashboard.

## Data Scope and Limitations

- The project uses **GTFS scheduled-service data**. Its results describe the published schedule and the features derived from it.
- The project does **not** include live bus GPS tracking, actual passenger counts or occupancy, or real-time delay observations.
- The Scenario Lab presents **what-if simulations**. Simulated changes are not guaranteed real-world improvements or operational forecasts.
- Machine-learning outputs should be interpreted in the context of the input features and the purpose of each model. In particular, city/feed classification is a diagnostic of the available data, not a measure of route quality or passenger demand.
- Hyderabad is available as a project city, but its routes were excluded from the comparable-feed training subset used in Module 4 because its feed characteristics differed from the other feeds.

## Notes

- Run commands from the repository root so that the relative data and output paths resolve correctly.
- Keep the original GTFS source files in the expected `data/raw/<city>/` folders when rerunning the processing pipeline.
- The dashboard can use the included processed and generated outputs without rerunning every module, provided the required files remain in their expected locations.

