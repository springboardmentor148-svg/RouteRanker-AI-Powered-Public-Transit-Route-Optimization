from pathlib import Path
import streamlit as st
import pandas as pd

from modules.data_loader import load_table, find_first_file, DATA_DIR, OUTPUT_DIR
from modules.dashboard import (
    show_home, show_dataset, show_eda, show_route_analysis,
    show_clustering, show_predictions, show_optimization,
    show_comparison, show_about
)

st.set_page_config(page_title="RouteRanker | Transit Analytics", page_icon="🚌", layout="wide")

st.title("🚌 RouteRanker")
st.caption("AI-powered public transit route analysis and optimization dashboard")

with st.sidebar:
    st.header("Navigation")
    page = st.radio(
        "Go to",
        ["Home", "Dataset Overview", "Exploratory Analysis", "Route Analysis",
         "Clustering Results", "Model Predictions", "Route Optimization",
         "Current vs Optimized", "About"]
    )
    st.divider()
    st.subheader("Data source")
    uploaded = st.file_uploader("Upload a CSV or Excel file (optional)", type=["csv", "xlsx", "xls"])
    st.caption("If no file is uploaded, the app looks in the project's data/ folder.")

@st.cache_data(show_spinner=False)
def read_uploaded(file_bytes, filename):
    import io
    if filename.lower().endswith(".csv"):
        return pd.read_csv(io.BytesIO(file_bytes))
    return pd.read_excel(io.BytesIO(file_bytes))

if uploaded is not None:
    try:
        main_df = read_uploaded(uploaded.getvalue(), uploaded.name)
        source_name = uploaded.name
    except Exception as exc:
        st.error(f"Could not read the uploaded file: {exc}")
        st.stop()
else:
    main_path = find_first_file(DATA_DIR, ["route_features.csv", "processed_data.csv", "routes.csv",
                                           "route_data.csv", "gtfs_routes.csv"])
    if main_path is None:
        main_path = find_first_file(DATA_DIR, ["*.csv", "*.xlsx", "*.xls"])
    if main_path:
        main_df = load_table(main_path)
        source_name = str(main_path.relative_to(Path(__file__).parent))
    else:
        main_df = pd.DataFrame()
        source_name = "No dataset found"

st.sidebar.caption(f"Loaded: {source_name}")

# Optional outputs from previous modules. These are displayed only when real files exist.
def optional_output(names):
    path = find_first_file(OUTPUT_DIR, names)
    if path is None:
        path = find_first_file(DATA_DIR, names)
    return load_table(path) if path else pd.DataFrame()

kmeans_df = optional_output(["kmeans_results.csv", "kmeans_clusters.csv"])
dbscan_df = optional_output(["dbscan_results.csv", "dbscan_clusters.csv"])
predictions_df = optional_output(["predictions.csv", "model_predictions.csv"])
optimization_df = optional_output(["optimization_suggestions.csv", "route_optimization.csv"])
comparison_df = optional_output(["metrics_comparison.csv", "current_vs_optimized.csv"])

pages = {
    "Home": lambda: show_home(main_df, source_name),
    "Dataset Overview": lambda: show_dataset(main_df),
    "Exploratory Analysis": lambda: show_eda(main_df),
    "Route Analysis": lambda: show_route_analysis(main_df),
    "Clustering Results": lambda: show_clustering(main_df, kmeans_df, dbscan_df),
    "Model Predictions": lambda: show_predictions(main_df, predictions_df),
    "Route Optimization": lambda: show_optimization(optimization_df),
    "Current vs Optimized": lambda: show_comparison(main_df, comparison_df),
    "About": show_about,
}
pages[page]()
