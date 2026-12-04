\# RouteRanker – Module 7 Technical Documentation



\## 1. Module Information



\*\*Module:\*\* 7 – Frontend Development and Interactive Dashboard Development  

\*\*Project:\*\* RouteRanker – AI-Powered Public Transit Route Optimization  

\*\*Framework:\*\* Streamlit  

\*\*Language:\*\* Python



\## 2. Introduction



Module 7 focuses on developing an interactive web-based dashboard for the RouteRanker project.



The dashboard integrates the datasets, machine-learning outputs, clustering results, and route investigation findings generated in the earlier project modules.



The primary objective is to make the analytical results accessible through an interactive interface that supports exploration of public transit route characteristics and identification of routes requiring further investigation.



\## 3. System Architecture



The dashboard follows a modular structure consisting of:



1\. Data sources – processed GTFS datasets and analytical outputs.

2\. Data-loading layer – loads the required CSV files.

3\. Visualization layer – generates charts and analytical visualizations.

4\. Application layer – manages dashboard navigation, filters and user interaction.

5\. Presentation layer – displays tables, charts, metrics and recommendations.



\### Data flow



GTFS and processed project data → Data loading → Data filtering and processing → Analytical visualization → Interactive Streamlit dashboard.



\## 4. Software and Dependencies



The dashboard uses:



| Technology | Purpose |

|---|---|

| Python | Main programming language |

| Streamlit | Interactive dashboard framework |

| Pandas | Data manipulation |

| NumPy | Numerical operations |

| Plotly | Interactive visualizations |

| Matplotlib | Statistical visualization |

| Scikit-learn | Machine-learning support |

| Joblib | Model and object serialization |

| XGBoost | Gradient-boosting model support |



The dependencies are listed in the project's `requirements.txt` file.



\## 5. Project Structure



Important Module 7 files include:



```text

PROJECT AIROUTE OPTIMIZER/

│

├── app.py

├── requirements.txt

├── README.md

│

├── dashboard/

│   ├── data\_loader.py

│   └── visualizations.py

│

├── data/

│

├── models/

│

├── outputs/

│   └── module6/

│

├── reports/

│

├── visuals/

│

└── docs/

&#x20;   └── MODULE7\_TECHNICAL\_DOCUMENTATION.md

```



The dashboard also depends on the processed datasets and model-related outputs stored in their expected project locations.



\## 6. Dashboard Implementation



The application is developed using Streamlit and contains nine pages.



\### 6.1 Home / Project Overview



Presents the project introduction, objectives, scope and overall analytical workflow.



\### 6.2 Dataset Overview



Displays dataset information, route statistics, available cities and general data characteristics.



\### 6.3 Exploratory Data Analysis



Provides visual exploration of the processed route-level dataset using statistical summaries and charts.



\### 6.4 Route Analysis



Allows users to select individual routes and examine available route information, timetable indicators, predictions, investigation findings and recommendations.



\### 6.5 Clustering Results



Presents the results of K-Means and DBSCAN clustering and supports exploration of route groupings.



\### 6.6 Machine Learning Predictions



Displays available classification outputs and model-related results.



\### 6.7 Optimization Recommendations



Presents proposed review actions based on the available route investigation and operational indicators.



\### 6.8 Current Conditions vs Proposed Optimization Actions



Compares available baseline route information with proposed operational review actions.



This page provides an analytical comparison rather than a completed optimization simulation. No measured improvements in passenger waiting time, fuel consumption or travel time are claimed.



\### 6.9 About / Methodology



Explains the project methodology, analytical workflow and limitations.



\## 7. Data Integration



The dashboard uses the project's existing analytical outputs rather than introducing a separate dataset.



The data-loading component is implemented in:



`dashboard/data\_loader.py`



The loader retrieves six principal datasets:



| Dataset | Purpose |

|---|---|

| Route features | Route-level engineered features |

| Predictions | Machine-learning prediction outputs |

| Investigation | Route investigation findings |

| Recommendations | Proposed route review actions |

| Inference summary | Model inference category summaries |

| City investigation summary | City-level investigation statistics |



The loaded data is made available to the dashboard application for filtering, visualization and analysis.



\## 8. Interactive Features



The dashboard provides:



\- Navigation between nine analytical pages.

\- City-based filtering where applicable.

\- Individual route selection.

\- Route-level data exploration.

\- Interactive charts.

\- Summary metrics.

\- Tabular analytical results.

\- CSV download functionality for supported datasets.



\## 9. Running the Application



\### 9.1 Prerequisites



\- Python 3.12 or a compatible version.

\- Git.

\- Project source code.

\- Required processed datasets and model files.



\### 9.2 Create a virtual environment



```bash

py -3.12 -m venv .venv-dashboard

```



\### 9.3 Activate the environment



For Git Bash on Windows:



```bash

source .venv-dashboard/Scripts/activate

```



\### 9.4 Install dependencies



```bash

python -m pip install --upgrade pip

pip install -r requirements.txt

```



\### 9.5 Launch the dashboard



From the project root:



```bash

streamlit run app.py

```



The application will display a local address, normally:



`http://localhost:8501`



Open the address in a web browser to access the dashboard.



To stop the application, press `Ctrl + C` in the terminal.



\## 10. Testing and Verification



The following functional checks were performed:



| Test | Result |

|---|---|

| Dashboard application launch | Passed |

| Home page loading | Passed |

| Dataset Overview page | Passed |

| Exploratory Data Analysis page | Passed |

| Route Analysis page | Passed |

| Clustering Results page | Passed |

| Machine Learning

