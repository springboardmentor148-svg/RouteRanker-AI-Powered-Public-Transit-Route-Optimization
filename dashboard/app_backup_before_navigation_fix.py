from pathlib import Path
import joblib

import pandas as pd
import streamlit as st
import numpy as np
import plotly.express as px

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="RouteRanker Dashboard",
    page_icon="🚌",
    layout="wide"
)

# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

MODULE2 = PROJECT_ROOT / "data" / "processed" / "module2"
MODULE5 = PROJECT_ROOT / "data" / "processed" / "module5"
MODULE6 = PROJECT_ROOT / "data" / "processed" / "module6"
MODULE7 = PROJECT_ROOT / "data" / "processed" / "module7"

# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("🚌 RouteRanker")
pages = [
    "🏠 Overview",
    "📊 Dataset",
    "🔎 EDA",
    "🚌 Route Analysis",
    "🧩 Clustering",
    "🔮 Predictions",
    "⚙️ Optimization",
    "📈 Metrics",
    "ℹ️ About",
]
selected_page = st.sidebar.radio(
    "Navigation",
    pages,
    key="sidebar_navigation"
)  
st.sidebar.write("Selected page:", repr(selected_page))

# --------------------------------------------------
# CITY DATA UPLOAD
# --------------------------------------------------

st.sidebar.subheader("Upload City Data")

uploaded_files = st.sidebar.file_uploader(
    "Upload city CSV files",
    type=["csv"],
    accept_multiple_files=True,
    key="city_upload"
)

if "uploaded_city_data" not in st.session_state:
    st.session_state.uploaded_city_data = {}

if uploaded_files:
    for uploaded_file in uploaded_files:
        city_name = uploaded_file.name.rsplit(".", 1)[0].replace("_", " ").title()

        try:
            city_df = pd.read_csv(uploaded_file)
            st.session_state.uploaded_city_data[city_name] = city_df
        except Exception as e:
            st.sidebar.error(
                f"Could not read {uploaded_file.name}: {e}"
            )

    st.sidebar.success("Uploaded file(s) processed.")
# --------------------------------------------------
# AVAILABLE CITIES
# --------------------------------------------------

existing_cities = [
    "Bangalore",
    "Hyderabad",
    "Delhi",
    "Mumbai",
    "Pune"
]

uploaded_cities = list(
    st.session_state.uploaded_city_data.keys()
)

all_cities = sorted(
    set(existing_cities + uploaded_cities)
)

selected_city = st.sidebar.selectbox(
    "Select City",
    all_cities,
    key="selected_city"
)

if selected_city in st.session_state.uploaded_city_data:
    city_df = st.session_state.uploaded_city_data[
        selected_city
    ]

    st.title(f"{selected_city} Dashboard")

    st.write("Uploaded City Dataset")

    st.dataframe(
        city_df,
        use_container_width=True
    )

    st.write("Dataset Shape:", city_df.shape)

    st.write("Missing Values:", city_df.isnull().sum().sum())


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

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

# --------------------------------------------------
# 4. LOAD MODULE 2 ROUTE-PROFILE DATA
# --------------------------------------------------

route_profile = load_csv(
    MODULE2 / "all_cities_route_profile.csv"
)
# --------------------------------------------------
# PROJECT OVERVIEW
# --------------------------------------------------

if selected_page == "🏠 Overview":
    st.header("RouteRanker Project Overview")
    st.write(
        "RouteRanker analyzes public-transit GTFS schedule data "
        "for Bangalore, Hyderabad, Delhi, Mumbai, and Pune."
    )

    total_routes = len(route_profile)
    total_cities = (
        route_profile["city"].nunique()
        if "city" in route_profile.columns
        else 0
    )
    total_trips = (
        pd.to_numeric(route_profile["trip_count"], errors="coerce").sum()
        if "trip_count" in route_profile.columns
        else 0
    )

    col1, col2, col3 = st.columns(3)
    col1.metric("Route Records", f"{total_routes:,}")
    col2.metric("Cities", f"{total_cities:,}")
    col3.metric("Scheduled Trips", f"{total_trips:,.0f}")

# --------------------------------------------------
# DATASET OVERVIEW
# --------------------------------------------------

elif selected_page == "📊 Dataset":
    st.header("Dataset Overview")

    if route_profile.empty:
        st.warning("The route-profile dataset could not be loaded or is empty.")
    else:
        dataset_cities = ["All Cities"]
        if "city" in route_profile.columns:
            dataset_cities += sorted(
                route_profile["city"].dropna().unique().tolist()
            )

        selected_dataset_city = st.selectbox(
            "Filter dataset by city",
            dataset_cities,
            key="dataset_overview_city",
        )

        if selected_dataset_city == "All Cities" or "city" not in route_profile.columns:
            dataset_view = route_profile
        else:
            dataset_view = route_profile[
                route_profile["city"] == selected_dataset_city
            ]

        st.write(
            f"Showing {len(dataset_view):,} of {len(route_profile):,} records"
        )
        st.dataframe(dataset_view.head(10), use_container_width=True)

        st.subheader("Dataset Shape")
        st.write(f"Rows: {dataset_view.shape[0]:,} | Columns: {dataset_view.shape[1]:,}")

        st.subheader("Column Data Types")
        data_types = pd.DataFrame({
            "Column": dataset_view.columns,
            "Data Type": dataset_view.dtypes.astype(str).values,
        })
        st.dataframe(data_types, use_container_width=True, hide_index=True)

        st.subheader("Descriptive Statistics")
        st.dataframe(
            dataset_view.describe(include="all").transpose(),
            use_container_width=True,
        )

        st.subheader("Missing Values by Column")
        missing_summary = dataset_view.isnull().sum().rename_axis("Column").reset_index(name="Missing Values")
        st.dataframe(missing_summary, use_container_width=True, hide_index=True)
# --------------------------------------------------
# 8. 🔎 EXPLORATORY DATA ANALYSIS
# --------------------------------------------------
elif selected_page == "🔎 EDA":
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

            # Distinct-stop-count distribution
    if "distinct_stop_count" in route_profile.columns:
        st.subheader("Distinct Stops per Route")

        stop_data = route_profile.dropna(
            subset=["distinct_stop_count"]
        )

        if not stop_data.empty:
            stop_chart = px.histogram(
                stop_data,
                x="distinct_stop_count",
                nbins=30,
                title="Distribution of Distinct Stops per Route"
            )

            st.plotly_chart(
                stop_chart,
                use_container_width=True
            )
        else:
            st.info("No distinct-stop-count values are available to plot.")

                # Average stops per trip distribution
    if "average_stops_per_trip" in route_profile.columns:
        st.subheader("Average Stops per Trip")

        average_stops_data = route_profile.dropna(
            subset=["average_stops_per_trip"]
        )

        if not average_stops_data.empty:
            average_stops_chart = px.histogram(
                average_stops_data,
                x="average_stops_per_trip",
                nbins=30,
                title="Distribution of Average Stops per Trip"
            )

            st.plotly_chart(
                average_stops_chart,
                use_container_width=True
            )
        else:
            st.info("No average-stops-per-trip values are available to plot.")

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

            # Route records by route type
    if "route_type" in route_profile.columns:
        st.subheader("Route Records by Route Type")

        route_type_counts = (
            route_profile["route_type"]
            .fillna("Missing")
            .astype(str)
            .value_counts()
            .rename_axis("Route Type")
            .reset_index(name="Route Records")
        )

        route_type_chart = px.bar(
            route_type_counts,
            x="Route Type",
            y="Route Records",
            title="Number of Route Records by Route Type"
        )

        st.plotly_chart(
            route_type_chart,
            use_container_width=True
        )

            # Correlation heatmap for numeric route features
    correlation_columns = [
        "trip_count",
        "service_count",
        "distinct_stop_count",
        "average_stops_per_trip",
    ]

    available_correlation_columns = [
        column
        for column in correlation_columns
        if column in route_profile.columns
    ]

    if len(available_correlation_columns) >= 2:
        correlation_data = route_profile[
            available_correlation_columns
        ].apply(pd.to_numeric, errors="coerce")

        correlation_matrix = correlation_data.corr()

        if not correlation_matrix.empty:
            st.subheader("Route Feature Correlation")

            correlation_chart = px.imshow(
                correlation_matrix,
                text_auto=".2f",
                aspect="auto",
                color_continuous_scale="RdBu",
                zmin=-1,
                zmax=1,
                title="Correlation Between Numeric Route Features",
            )

            st.plotly_chart(
                correlation_chart,
                use_container_width=True,
            )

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

    # Hourly trip-count chart
    hourly_chart_data = hourly_counts.sort_values("hour")

    fig = px.line(
        hourly_chart_data,
        x="hour",
        y="trip_count",
        color="city",
        markers=True,
        title="Hourly Scheduled Trip Counts"
    )

    st.plotly_chart(fig, use_container_width=True)

else:
    st.warning("Hourly-count data was not found.")


if not time_period_counts.empty:
    st.subheader("Departures by Time Period")
    st.dataframe(
        time_period_counts.head(10),
        use_container_width=True
    )

    # Departures by time-period chart
    fig = px.bar(
        time_period_counts,
        x="time_period",
        y="departure_count",
        color="city",
        barmode="group",
        title="Scheduled Departures by Time Period"
    )

    st.plotly_chart(fig, use_container_width=True)

else:
    st.warning("Time-period data was not found.")

# --------------------------------------------------
# 11. 🚌ROUTE ANALYSIS
# --------------------------------------------------
if selected_page == "🚌 Route Analysis":
    st.header("Route Analysis")
if not route_profile.empty and "city" in route_profile.columns:

    # Chart 1: Number of route records by city
    city_route_counts = (
        route_profile["city"]
        .value_counts()
        .rename_axis("city")
        .reset_index(name="route_count")
    )

    fig = px.bar(
        city_route_counts,
        x="city",
        y="route_count",
        title="Route Records by City",
        labels={
            "city": "City",
            "route_count": "Number of Route Records"
        }
    )

    st.plotly_chart(fig, use_container_width=True)

    # City selector
    cities = ["All Cities"] + sorted(
        route_profile["city"].dropna().unique().tolist()
    )

    selected_city = st.selectbox(
        "Select a city",
        cities,
        key="route_analysis_city"
    )

    # Filter routes for the selected city
    if selected_city == "All Cities":
        filtered_routes = route_profile
    else:
        filtered_routes = route_profile[
            route_profile["city"] == selected_city
        ]

    st.write(f"Route records: {len(filtered_routes):,}")

    # Chart 2: Top 10 routes by scheduled trip count
    if "trip_count" in filtered_routes.columns:
        top_routes = (
            filtered_routes
            .dropna(subset=["trip_count"])
            .sort_values("trip_count", ascending=False)
            .head(10)
        )

        if not top_routes.empty:
            route_label = (
                "route_short_name"
                if "route_short_name" in top_routes.columns
                else "route_id"
            )

            fig = px.bar(
                top_routes,
                x=route_label,
                y="trip_count",
                color="city",
                title="Top 10 Routes by Scheduled Trip Count",
                labels={
                    route_label: "Route",
                    "trip_count": "Scheduled Trip Count"
                }
            )

            st.plotly_chart(fig, use_container_width=True)

    # Route table
    st.dataframe(
        filtered_routes,
        use_container_width=True,
        hide_index=True
    )

else:
    st.warning("Route-profile data or the city column was not found.")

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
# 13. 🧩CLUSTERING ANALYSIS
# --------------------------------------------------

if selected_page == "⚙️ Optimization":
    st.header("Optimization Analysis")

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

    # Show distribution charts for both clustering methods.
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

    # Let the user choose a clustering method and cluster.
    st.subheader("Explore Routes in a Cluster")

    available_methods = {
        "K-Means": "kmeans_cluster",
        "DBSCAN": "dbscan_cluster",
    }

    available_methods = {
        name: column
        for name, column in available_methods.items()
        if column in route_cluster_details.columns
    }

    if available_methods:
        selected_method = st.selectbox(
            "Select clustering method",
            list(available_methods.keys())
        )

        selected_column = available_methods[selected_method]

        # Optional city filter
        cluster_data = route_cluster_details.copy()

        if "city" in cluster_data.columns:
            city_options = ["All Cities"] + sorted(
                cluster_data["city"].dropna().unique().tolist()
            )

            selected_cluster_city = st.selectbox(
                "Filter by city",
                city_options,
                key="cluster_analysis_city"
            )

            if selected_cluster_city != "All Cities":
                cluster_data = cluster_data[
                    cluster_data["city"] == selected_cluster_city
                ]

        # Select a cluster from the filtered data
        cluster_values = sorted(
            cluster_data[selected_column]
            .dropna()
            .unique()
            .tolist()
        )

        if cluster_values:
            selected_cluster = st.selectbox(
                "Select cluster",
                cluster_values,
                format_func=lambda value: (
                    "Noise (-1)"
                    if selected_method == "DBSCAN" and value == -1
                    else f"Cluster {value}"
                )
            )

            filtered_routes = cluster_data[
                cluster_data[selected_column] == selected_cluster
            ]

            st.write(f"Routes in selected group: {len(filtered_routes):,}")

            st.dataframe(
                filtered_routes,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.warning("No clusters are available for the selected city.")

else:
    st.warning("Module 5 route-cluster details were not found.")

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
simulated_hourly_schedule = load_csv(
    MODULE6 / "module6_simulated_hourly_schedule.csv"
)


# --------------------------------------------------
# 16. ⚙️OPTIMIZATION ANALYSIS
# --------------------------------------------------
 

if selected_page == "🧩 Clustering":
    st.header("Clustering Analysis")

st.info(
    "These are simulated optimization outputs. "
    "They are not confirmed service changes and have not been "
    "validated against real-world operating conditions."
)
st.info(
    "Route merging and splitting scenarios have not been implemented or validated. "
    "The results shown are simulated trip-frequency adjustments, not approved service changes."
)

if not optimization_comparison.empty:
    st.subheader("Current vs. Simulated Optimization")

    st.dataframe(
        optimization_comparison.head(20),
        use_container_width=True,
        hide_index=True
    )

    # Chart: compare original and simulated values
    if {"metric", "original", "simulated"}.issubset(
        optimization_comparison.columns
    ):
        comparison_chart_data = optimization_comparison.melt(
            id_vars="metric",
            value_vars=["original", "simulated"],
            var_name="Scenario",
            value_name="Value"
        )

        fig = px.bar(
            comparison_chart_data,
            x="metric",
            y="Value",
            color="Scenario",
            barmode="group",
            title="Original vs. Simulated Optimization"
        )

        st.plotly_chart(fig, use_container_width=True)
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

    # Display original vs simulated hourly trip counts for a selected route.
if not simulated_hourly_schedule.empty:
    st.subheader("Original vs. Simulated Trip Frequency")

    schedule_routes = (
        simulated_hourly_schedule[["city", "route_id"]]
        .drop_duplicates()
        .copy()
    )

    schedule_routes["route_label"] = (
        schedule_routes["city"].astype(str)
        + " | Route "
        + schedule_routes["route_id"].astype(str)
    )

    selected_schedule_route = st.selectbox(
        "Select a route to compare hourly trip counts",
        schedule_routes["route_label"].tolist(),
        key="schedule_route_selector"
    )

    selected_route_info = schedule_routes[
        schedule_routes["route_label"] == selected_schedule_route
    ].iloc[0]

    selected_schedule = simulated_hourly_schedule[
        (simulated_hourly_schedule["city"] == selected_route_info["city"])
        & (
            simulated_hourly_schedule["route_id"]
            == selected_route_info["route_id"]
        )
    ]

    schedule_columns = [
        "hour",
        "original_trip_count",
        "additional_trips",
        "simulated_trip_count",
    ]

    st.dataframe(
        selected_schedule[schedule_columns].sort_values("hour"),
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("Simulated hourly schedule data was not found.")

if not optimization_candidates.empty:
    st.subheader("Optimization Candidates")

    def count_flagged(series):
        return series.astype(str).str.strip().str.lower().isin(
            ["true", "1"]
        ).sum()

    low_count = count_flagged(
        optimization_candidates["low_trip_count_candidate"]
    )
    high_count = count_flagged(
        optimization_candidates["high_trip_count_candidate"]
    )
    noise_count = count_flagged(
        optimization_candidates["dbscan_noise_candidate"]
    )

    col1, col2, col3 = st.columns(3)
    col1.metric("Low-Trip-Count Candidates", f"{low_count:,}")
    col2.metric("High-Trip-Count Candidates", f"{high_count:,}")
    col3.metric("DBSCAN Noise Candidates", f"{noise_count:,}")

    st.caption(
        "These are investigation candidates, not confirmed route changes."
    )

    st.dataframe(
        optimization_candidates.head(20),
        use_container_width=True,
        hide_index=True
    )
else:
        st.warning("Optimization candidates data was not found.")
# --------------------------------------------------
# 18.🔮 MODEL PREDICTIONS
# --------------------------------------------------

if selected_page == "🔮 Predictions":
    st.header("Model Predictions")


st.write(
    "Models estimate scheduled GTFS trip counts from route features. "
    "They do not predict passenger demand."
)

# Load and display evaluation metrics.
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

# Load saved models and feature-column order.
models_path = MODULE7 / "trained_prediction_models.joblib"

if models_path.exists():
    saved_models = joblib.load(models_path)

    rf_model = saved_models["random_forest"]
    xgb_model = saved_models["xgboost"]
    feature_columns = saved_models["feature_columns"]

    # Load route records for route-level predictions.
    route_profile_path = MODULE2 / "all_cities_route_profile.csv"
    prediction_routes = load_csv(route_profile_path)

        # Show the distribution of actual scheduled trip counts.
    if (
        not prediction_routes.empty
        and "trip_count" in prediction_routes.columns
    ):
        trip_count_data = prediction_routes["trip_count"].dropna()

        if not trip_count_data.empty:
            st.subheader("Trip-Count Distribution")

            trip_count_chart = px.histogram(
                trip_count_data,
                x="trip_count",
                nbins=30,
                title="Distribution of Scheduled Trip Counts",
                labels={
                    "trip_count": "Scheduled Trip Count",
                    "count": "Number of Routes",
                },
            )

            trip_count_chart.update_layout(
                xaxis_title="Scheduled Trip Count",
                yaxis_title="Number of Routes",
            )

            st.plotly_chart(
                trip_count_chart,
                use_container_width=True,
            )
        else:
            st.info("No non-missing trip-count values are available to plot.")
    else:
        st.info("The route-profile data does not contain a trip_count column.")

    required_columns = [
        "distinct_stop_count",
        "average_stops_per_trip",
        "service_count",
        "route_type",
        "city",
    ]

    if not prediction_routes.empty and all(
        column in prediction_routes.columns
        for column in required_columns
    ):
        prediction_routes = prediction_routes.dropna(
            subset=required_columns
        ).copy()

        # Create readable route labels for selection.
        prediction_routes["route_label"] = (
            prediction_routes["city"].astype(str)
            + " | "
            + prediction_routes["route_short_name"].fillna("").astype(str)
            + " | "
            + prediction_routes["route_long_name"].fillna("").astype(str)
        )

        selected_route_label = st.selectbox(
            "Select a route to view its predicted scheduled trip count",
            prediction_routes["route_label"].tolist()
        )

        selected_route = prediction_routes[
            prediction_routes["route_label"] == selected_route_label
        ].iloc[[0]]

        # Prepare the selected route using the same encoding as training.
        prediction_features = selected_route[
            [
                "distinct_stop_count",
                "average_stops_per_trip",
                "service_count",
                "route_type",
                "city",
            ]
        ].copy()

        prediction_features = pd.get_dummies(
            prediction_features,
            columns=["route_type", "city"],
            dtype=int
        )
        # Match the exact feature columns and order used during training.
        prediction_features = prediction_features.reindex(
            columns=feature_columns,
            fill_value=0
        )

        rf_prediction = float(rf_model.predict(prediction_features)[0])
        xgb_prediction = float(xgb_model.predict(prediction_features)[0])


        st.subheader("Predictions for Selected Route")

        if "trip_count" in selected_route.columns:
            actual_trip_count = selected_route["trip_count"].iloc[0]

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Actual Scheduled Trips",
                    f"{actual_trip_count:.2f}"
                )

            with col2:
                st.metric(
                    "Random Forest — Predicted Trips",
                    f"{rf_prediction:.2f}"
                )

            with col3:
                st.metric(
                    "XGBoost — Predicted Trips",
                    f"{xgb_prediction:.2f}"
                )

        else:
            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Random Forest — Predicted Trips",
                    f"{rf_prediction:.2f}"
                )

            with col2:
                st.metric(
                    "XGBoost — Predicted Trips",
                    f"{xgb_prediction:.2f}"
                )

        st.caption(
            "These are model estimates of scheduled GTFS trip counts, "
            "not passenger counts or passenger-demand predictions."
        )

    else:
        st.warning(
            "Route-level predictions cannot be displayed because the "
            "route-profile data is missing required feature columns."
        )

else:
    st.info(
        "Trained prediction models are not available yet. "
        "Run dashboard/train_prediction_models.py to train and save them."
    )

    # --------------------------------------------------
# 18. ℹ️ABOUT AND LIMITATIONS
# --------------------------------------------------
 
if selected_page == "ℹ️ About":
    st.header("About RouteRanker")

st.write(
    "RouteRanker is a public-transit route analysis project using "
    "GTFS schedule data from five cities: Bangalore, Delhi, Hyderabad, "
    "Mumbai, and Pune."
)

st.subheader("Project Limitations")

st.markdown(
    """
- The analysis uses scheduled GTFS data, not live transit operations.
- Trip counts are schedule-based and do not represent passenger demand.
- The dashboard does not predict overcrowding.
- Optimization outputs are simulated and are not confirmed service changes.
- Any proposed changes require validation by transit operators before use.
"""
            )
