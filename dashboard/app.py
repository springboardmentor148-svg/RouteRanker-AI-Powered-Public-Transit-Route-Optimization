from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="RouteRanker Dashboard",
    page_icon="🚌",
    layout="wide"
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent

MODULE2 = PROJECT_ROOT / "data" / "processed" / "module2"
MODULE5 = PROJECT_ROOT / "data" / "processed" / "module5"
MODULE6 = PROJECT_ROOT / "data" / "processed" / "module6"
MODULE7 = PROJECT_ROOT / "data" / "processed" / "module7"


# --------------------------------------------------
# 2. DATA LOADING HELPER
# --------------------------------------------------

def load_csv(file_path):
    """Load a CSV file if it exists; otherwise return an empty DataFrame."""
    if file_path.exists():
        return pd.read_csv(file_path)

    return pd.DataFrame()


# --------------------------------------------------
# 3. DASHBOARD TITLE
# --------------------------------------------------

st.title("🚌 RouteRanker")
st.subheader("AI-Powered Public Transit Route Optimization")

st.write(
    "This dashboard presents processed GTFS route data, "
    "clustering results, and simulated optimization outputs."
)

st.info(
    "Optimization results are simulated. They are not confirmed "
    "real-world service changes or passenger-demand predictions."
)

# --------------------------------------------------
# 4. LOAD MODULE 2 ROUTE-PROFILE DATA
# --------------------------------------------------

route_profile = load_csv(
    MODULE2 / "all_cities_route_profile.csv"
)


# --------------------------------------------------
# 5. PROJECT OVERVIEW
# --------------------------------------------------

st.header("Project Overview")

if route_profile.empty:
    st.warning(
        "Route-profile data was not found. "
        "Please check the Module 2 CSV filename."
    )
else:
    total_routes = len(route_profile)

    if "city" in route_profile.columns:
        total_cities = route_profile["city"].nunique()
    else:
        total_cities = 0

    if "trip_count" in route_profile.columns:
        total_trips = route_profile["trip_count"].sum()
    else:
        total_trips = 0

    col1, col2, col3 = st.columns(3)

    col1.metric("Route Records", f"{total_routes:,}")
    col2.metric("Cities", f"{total_cities:,}")
    col3.metric("Scheduled Trips", f"{total_trips:,.0f}")

    # --------------------------------------------------
# 6. DATASET OVERVIEW
# --------------------------------------------------

st.header("Dataset Overview")

if not route_profile.empty:
    st.write("Preview of the route-profile dataset")

    st.dataframe(
        route_profile.head(10),
        use_container_width=True
    )

    st.subheader("Dataset Shape")
    st.write(
        f"Rows: {route_profile.shape[0]:,} | "
        f"Columns: {route_profile.shape[1]:,}"
    )

    st.subheader("Column Names")
    st.write(route_profile.columns.tolist())

    # --------------------------------------------------
# 7. MISSING VALUES SUMMARY
# --------------------------------------------------

st.subheader("Missing Values by Column")

missing_values = route_profile.isnull().sum()

missing_summary = pd.DataFrame({
    "Column": missing_values.index,
    "Missing Values": missing_values.values
})

st.dataframe(
    missing_summary,
    use_container_width=True,
    hide_index=True
)

# --------------------------------------------------
# 8. EXPLORATORY DATA ANALYSIS
# --------------------------------------------------

st.header("Exploratory Data Analysis")

if not route_profile.empty:

    # Route records by city
    if "city" in route_profile.columns:
        st.subheader("Route Records by City")

        city_counts = (
            route_profile["city"]
            .value_counts()
            .rename_axis("City")
            .reset_index(name="Route Records")
        )

        city_chart = px.bar(
            city_counts,
            x="City",
            y="Route Records",
            title="Number of Route Records by City"
        )

        st.plotly_chart(city_chart, use_container_width=True)

    # Trip-count distribution
    if "trip_count" in route_profile.columns:
        st.subheader("Trip-Count Distribution")

        trip_data = route_profile.dropna(subset=["trip_count"])

        trip_chart = px.histogram(
            trip_data,
            x="trip_count",
            nbins=50,
            title="Distribution of Scheduled Trips per Route"
        )

        st.plotly_chart(trip_chart, use_container_width=True)

        # --------------------------------------------------
# 9. LOAD MODULE 2 TIME-BASED DATA
# --------------------------------------------------

hourly_counts = load_csv(
    MODULE2 / "all_cities_hourly_counts.csv"
)

time_period_counts = load_csv(
    MODULE2 / "all_cities_time_period_counts.csv"
)


# --------------------------------------------------
# 10. DISPLAY TIME-BASED DATA PREVIEWS
# --------------------------------------------------

st.header("Time-Based Analysis")

if not hourly_counts.empty:
    st.subheader("Hourly Trip Counts")
    st.dataframe(
        hourly_counts.head(10),
        use_container_width=True
    )
else:
    st.warning("Hourly-count data was not found.")

if not time_period_counts.empty:
    st.subheader("Departures by Time Period")
    st.dataframe(
        time_period_counts.head(10),
        use_container_width=True
    )
else:
    st.warning("Time-period data was not found.")

    # --------------------------------------------------
# 11. ROUTE ANALYSIS
# --------------------------------------------------

st.header("Route Analysis")

if not route_profile.empty and "city" in route_profile.columns:

    cities = ["All Cities"] + sorted(
        route_profile["city"].dropna().unique().tolist()
    )

    selected_city = st.selectbox(
        "Select a city",
        cities,
        key="route_analysis_city"
    )

    if selected_city == "All Cities":
        filtered_routes = route_profile
    else:
        filtered_routes = route_profile[
            route_profile["city"] == selected_city
        ]

    st.write(f"Route records: {len(filtered_routes):,}")

    st.dataframe(
        filtered_routes,
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------------------------
# 12. LOAD MODULE 5 CLUSTERING RESULTS
# --------------------------------------------------

route_cluster_details = load_csv(
    MODULE5 / "module5_route_cluster_details.csv"
)

module5_summary = load_csv(
    MODULE5 / "module5_summary.csv"
)


# --------------------------------------------------
# 13. CLUSTERING ANALYSIS
# --------------------------------------------------

st.header("Clustering Analysis")

if not module5_summary.empty:
    st.subheader("Clustering Summary")
    st.dataframe(
        module5_summary,
        use_container_width=True,
        hide_index=True
    )
else:
    st.warning("Module 5 clustering summary was not found.")

if not route_cluster_details.empty:
    st.subheader("Route Clustering Details")
    st.dataframe(
        route_cluster_details.head(20),
        use_container_width=True,
        hide_index=True
    )
else:
    st.warning("Module 5 route-cluster details were not found.")

    # --------------------------------------------------
# 12. LOAD MODULE 5 CLUSTERING RESULTS
# --------------------------------------------------

route_cluster_details = load_csv(
    MODULE5 / "module5_route_cluster_details.csv"
)

module5_summary = load_csv(
    MODULE5 / "module5_summary.csv"
)


# --------------------------------------------------
# 13. CLUSTERING ANALYSIS
# --------------------------------------------------

st.header("Clustering Analysis")

if not module5_summary.empty:
    st.subheader("Clustering Summary")
    st.dataframe(
        module5_summary,
        use_container_width=True,
        hide_index=True
    )
else:
    st.warning("Module 5 clustering summary was not found.")

if not route_cluster_details.empty:
    st.subheader("Route Clustering Details")
    st.dataframe(
        route_cluster_details.head(20),
        use_container_width=True,
        hide_index=True
    )
else:
    st.warning("Module 5 route-cluster details were not found.")

    # --------------------------------------------------
# 14. CLUSTER DISTRIBUTION CHARTS
# --------------------------------------------------

if not route_cluster_details.empty:

    for cluster_column in ["kmeans_cluster", "dbscan_cluster"]:

        if cluster_column in route_cluster_details.columns:
            st.subheader(
                f"{cluster_column.replace('_', ' ').title()} Distribution"
            )

            cluster_counts = (
                route_cluster_details[cluster_column]
                .value_counts(dropna=False)
                .rename_axis("Cluster")
                .reset_index(name="Route Count")
            )

            cluster_counts["Cluster"] = (
                cluster_counts["Cluster"].astype(str)
            )

            cluster_chart = px.bar(
                cluster_counts,
                x="Cluster",
                y="Route Count",
                title=f"Routes by {cluster_column.replace('_', ' ').title()}"
            )

            st.plotly_chart(
                cluster_chart,
                use_container_width=True
            )

            # --------------------------------------------------
# 15. LOAD MODULE 6 OPTIMIZATION RESULTS
# --------------------------------------------------

optimization_comparison = load_csv(
    MODULE6 / "module6_optimization_comparison.csv"
)

city_comparison = load_csv(
    MODULE6 / "module6_city_wise_comparison.csv"
)

optimization_candidates = load_csv(
    MODULE6 / "module6_route_optimization_candidates.csv"
)


# --------------------------------------------------
# 16. OPTIMIZATION ANALYSIS
# --------------------------------------------------

st.header("Optimization Analysis")

st.info(
    "These are simulated optimization outputs. "
    "They are not confirmed service changes and have not been "
    "validated against real-world operating conditions."
)

if not optimization_comparison.empty:
    st.subheader("Current vs. Simulated Optimization")

    st.dataframe(
        optimization_comparison.head(20),
        use_container_width=True,
        hide_index=True
    )
else:
    st.warning("Optimization comparison data was not found.")

if not city_comparison.empty:
    st.subheader("Optimization Comparison by City")

    st.dataframe(
        city_comparison,
        use_container_width=True,
        hide_index=True
    )
else:
    st.warning("City comparison data was not found.")

if not optimization_candidates.empty:
    st.subheader("Optimization Candidates")

    st.dataframe(
        optimization_candidates.head(20),
        use_container_width=True,
        hide_index=True
    )
else:
    st.warning("Optimization candidates data was not found.")

    # --------------------------------------------------
# 17. ABOUT AND LIMITATIONS
# --------------------------------------------------

st.header("About RouteRanker")

st.write(
    "RouteRanker is a public-transit route analysis project using "
    "GTFS schedule data from five cities: Bangalore, Delhi, Hyderabad, "
    "Mumbai, and Pune."
)

st.subheader("Project Limitations")

st.markdown("""
- The analysis uses scheduled GTFS data, not live transit operations.
- Trip counts are schedule-based and do not represent passenger demand.
- The dashboard does not predict overcrowding.
- Optimization outputs are simulated and are not confirmed service changes.
- Any proposed changes require validation by transit operators before use.
""")

# --------------------------------------------------
# 18. MODEL PREDICTIONS
# --------------------------------------------------

st.header("Model Predictions")

st.write(
    "Models estimate scheduled GTFS trip counts from route features. "
    "They do not predict passenger demand."
)

metrics_path = MODULE7 / "model_prediction_metrics.csv"
prediction_metrics = load_csv(metrics_path)

if not prediction_metrics.empty:
    st.subheader("Model Evaluation Metrics")

    st.dataframe(
        prediction_metrics,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Model Error Comparison")

    error_chart = px.bar(
        prediction_metrics,
        x="model",
        y=["MAE", "RMSE"],
        barmode="group",
        title="MAE and RMSE by Model"
    )

    st.plotly_chart(
        error_chart,
        use_container_width=True
    )
else:
    st.info(
        "Prediction metrics are not available yet. "
        "Run the model-training script to generate them."
    )