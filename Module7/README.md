# RouteRanker — Module 7 Streamlit Dashboard

## 1. What this app does
This dashboard brings your existing RouteRanker work into one Streamlit interface:
- Dataset preview, schema, missing values and statistics
- Exploratory charts
- Route-level inspection
- K-Means and DBSCAN result visualization
- Random Forest / XGBoost prediction output display
- Module 6 optimization suggestions
- Current vs simulated metric comparison

**Important:** The app does not create fake passenger counts, predictions, clusters or optimization outcomes. Put the real outputs from Modules 1–6 into the folders below.

## 2. Folder structure
```text
RouteRanker_Module7/
├── app.py
├── requirements.txt
├── README.md
├── data/
├── models/
├── outputs/
└── modules/
    ├── __init__.py
    ├── data_loader.py
    └── dashboard.py
```

## 3. Setup (Windows)
Open Command Prompt or the VS Code terminal in this folder:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

If `python` does not work, try `py` instead.

## 4. Add your existing files
Copy your processed dataset into `data/`. Recommended names:
- `route_features.csv`
- `processed_data.csv`
- `routes.csv`
- `route_data.csv`

You can also upload one CSV or Excel dataset from the dashboard sidebar.

Put previous-module result files in `outputs/`:
- `kmeans_results.csv` — include a cluster/label column
- `dbscan_results.csv` — include a cluster/label column; DBSCAN noise is often `-1`
- `predictions.csv` — include route_id and prediction/category columns where possible
- `optimization_suggestions.csv` — include suggestion_type/action and route/frequency fields where available
- `metrics_comparison.csv` — recommended columns: metric, current_value, optimized_value

The app displays these saved outputs; it does not retrain models or invent results.

## 5. Run and test
1. Start the app with `streamlit run app.py`.
2. Open the local URL printed in the terminal (usually `http://localhost:8501`).
3. Check every sidebar page.
4. Upload a small copy of your actual dataset and confirm the columns display.
5. Add the real Module 5/6 output files and confirm they appear.
6. Check missing values and unusual data before presenting results.

## 6. Troubleshooting
- `ModuleNotFoundError`: activate the virtual environment and run `pip install -r requirements.txt`.
- No dataset: place a CSV/Excel file in `data/` or upload one in the sidebar.
- No clustering/prediction/optimization results: export the actual previous-module outputs using the filenames above.
- Excel read error: ensure `openpyxl` is installed.
- Column not detected: inspect the actual column names. The dashboard recognizes common names such as `route_id`, `cluster`, `prediction`, `current_value`, and `optimized_value`.

## 7. What to submit for Module 7
- Working Streamlit dashboard
- Complete Python source code
- `requirements.txt`
- Updated README
- Screenshots of each working dashboard section
- Short technical explanation of data sources, model outputs and simulation limitations
