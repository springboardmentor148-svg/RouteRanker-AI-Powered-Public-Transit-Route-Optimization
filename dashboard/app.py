from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="RouteRanker Dashboard",
    page_icon="🚌",
    layout="wide",
)

# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

MODULE2 = PROJECT_ROOT / "data" / "processed" / "module2"
MODULE5 = PROJECT_ROOT / "data" / "processed" / "module5"
MODULE6 = PROJECT_ROOT / "data" / "processed" / "module6"
MODULE7 = PROJECT_ROOT / "data" / "processed" / "module7"


# --------------------------------------------------
# DARK THEME
# --------------------------------------------------

st.markdown(
    """
    <style>
    .stApp {
        background: #101827;
        color: #f3f4f6;
    }

    [data-testid="stSidebar"] {
        background: #0b1220;
        border-right: 1px solid #263449;
    }

    [data-testid="stSidebar"] * {
        color: #f3f4f6;
    }

    .block-container {
        padding-top: 1.8rem;
        padding-bottom: 2rem;
    }

    [data-testid="stMetric"] {
        background: #1b293b;
        border: 1px solid #304158;
        border-radius: 12px;
        padding: 16px;
    }

    [data-testid="stMetricLabel"] {
        color: #cbd5e1;
    }

    h1, h2, h3 {
        color: #f8fafc;
    }

    .rr-note {
        background: #1b293b;
        border: 1px solid #304158;
        border-radius: 10px;
        padding: 14px;
        margin-bottom: 14px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# DATA LOADING HELPER
# --------------------------------------------------

@st.cache_data
def load_csv(file_path):
    """Load a CSV file if it exists."""
    if file_path.exists():
        try:
            return pd.read_csv(file_path)
        except Exception:
            return pd.DataFrame()
    return pd.DataFrame()


def show_missing_file(message):
    st.warning(message)


def city_filter(data, selected_city):
    if data is None or data.empty:
        return data

    if "city" not in data.columns:
        return data

    selected = str(selected_city).strip().lower()

    # Show every city when All Cities is selected
    if selected in {"all cities", "all city", "all", ""}:
        return data

    city_names = data["city"].astype(str).str.strip().str.lower()
    return data.loc[city_names == selected].copy()

# --------------------------------------------------
# LOAD PROJECT DATA
# --------------------------------------------------

route_profile = load_csv(
    MODULE2 / "all_cities_route_profile.csv"
)

hourly_counts = load_csv(
    MODULE2 / "all_cities_hourly_counts.csv"
)

time_period_counts = load_csv(
    MODULE2 / "all_cities_time_period_counts.csv"
)

route_cluster_details = load_csv(
    MODULE5 / "module5_route_cluster_details.csv"
)

module5_summary = load_csv(
    MODULE5 / "module5_summary.csv"
)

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

prediction_metrics = load_csv(
    MODULE7 / "model_prediction_metrics.csv"
)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("🚌 RouteRanker")
st.sidebar.caption("Transit network intelligence")

pages = [
    "🏠 Home",
    "📊 Dataset Overview",
    "🔎 Exploratory Data Analysis",
    "🚌 Route Analysis",
    "🧩 Clustering Results",
    "🔮 Machine Learning Predictions",
    "⚙️ Route Optimization",
    "📈 Current vs Optimized Results",
    "ℹ️ About / Project Information",
]

selected_page = st.sidebar.radio(
    "Navigation",
    pages,
    key="route_ranker_navigation",
)

st.sidebar.divider()

# City list from project data, with standard cities as fallback
if "city" in route_profile.columns:
    project_cities = sorted(
        route_profile["city"].dropna().astype(str).unique().tolist()
    )
else:
    project_cities = ["Bangalore", "Delhi", "Hyderabad", "Mumbai", "Pune"]

selected_city = st.sidebar.selectbox(
    "Select City",
    ["All Cities"] + project_cities
)

route_search = st.sidebar.text_input(
    "Find a route",
    placeholder="Route ID or name",
)

st.sidebar.caption(
    "Data describes scheduled service, not passenger boardings."
)

st.sidebar.divider()
st.sidebar.subheader("Upload extra city data")

uploaded_file = st.sidebar.file_uploader(
    "Upload a CSV file",
    type=["csv"],
    key="extra_city_csv",
)

uploaded_df = pd.DataFrame()

if uploaded_file is not None:
    try:
        uploaded_df = pd.read_csv(uploaded_file)
        st.sidebar.success(f"Loaded: {uploaded_file.name}")
    except Exception as error:
        st.sidebar.error(f"Could not read CSV: {error}")


# --------------------------------------------------
# FILTER MAIN DATA
# --------------------------------------------------

filtered_routes = city_filter(route_profile, selected_city)

if route_search and not filtered_routes.empty:
    searchable_columns = [
        column
        for column in ["route_id", "route_short_name", "route_long_name"]
        if column in filtered_routes.columns
    ]

    if searchable_columns:
        search_mask = pd.Series(False, index=filtered_routes.index)

        for column in searchable_columns:
            search_mask = search_mask | (
                filtered_routes[column]
                .astype(str)
                .str.contains(route_search, case=False, na=False)
            )

        filtered_routes = filtered_routes[search_mask]


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("🚌 RouteRanker")
st.caption("AI-Powered Public Transit Route Optimization")

st.info(
    "This dashboard presents processed GTFS route data, clustering results, "
    "model evaluation metrics, and simulated optimization outputs. "
    "It does not show passenger demand or confirmed real-world service changes."
)


# --------------------------------------------------
#🏠 HOME / OVERVIEW
# --------------------------------------------------

if selected_page == "🏠 Home":

    st.header("Project Overview")

    st.markdown(
        """
        <div class="rr-note">
        RouteRanker brings together GTFS-derived scheduled-service data,
        descriptive route analysis, saved K-Means/DBSCAN groups, and a
        clearly marked Module 6 frequency scenario.
        </div>
        """,
        unsafe_allow_html=True,
    )

    total_routes = len(filtered_routes)

    if "city" in filtered_routes.columns:
        total_cities = filtered_routes["city"].nunique()
    else:
        total_cities = 0

    if "trip_count" in filtered_routes.columns:
        total_trips = pd.to_numeric(
            filtered_routes["trip_count"], errors="coerce"
        ).sum()
    else:
        total_trips = 0

    col1, col2, col3 = st.columns(3)
    col1.metric("Route Records", f"{total_routes:,}")
    col2.metric("Cities in View", f"{total_cities:,}")
    col3.metric("Scheduled Trips", f"{total_trips:,.0f}")

    if not filtered_routes.empty and "city" in filtered_routes.columns:
        st.subheader("Route Records by City")

        city_counts = (
            filtered_routes["city"]
            .value_counts()
            .rename_axis("City")
            .reset_index(name="Route Records")
        )

        chart = px.bar(
            city_counts,
            x="City",
            y="Route Records",
            color="City",
            title="Route Records by City",
            template="plotly_dark",
        )

        st.plotly_chart(chart, use_container_width=True)
    else:
        show_missing_file(
            "Route-profile data is unavailable, or no routes match the selected filters."
        )

    st.subheader("Dashboard Workflow")
    st.markdown(
        """
        1. Explore the route dataset and route characteristics.
        2. Review exploratory data analysis.
        3. Inspect saved K-Means and DBSCAN groups.
        4. Review Random Forest / XGBoost evaluation metrics.
        5. Examine simulated optimization scenarios.
        6. Compare current and simulated results.
        """
    )


# --------------------------------------------------
#📊 DATASET OVERVIEW
# --------------------------------------------------

elif selected_page == "📊 Dataset Overview":

    st.header("Dataset Overview")

    if not filtered_routes.empty:
        st.write(
            f"Showing **{len(filtered_routes):,}** route records "
            f"after applying the sidebar filters."
        )

        st.subheader("Route Profile Data")
        st.dataframe(
            filtered_routes,
            use_container_width=True,
            hide_index=True,
        )

        col1, col2 = st.columns(2)
        col1.metric("Rows", f"{filtered_routes.shape[0]:,}")
        col2.metric("Columns", f"{filtered_routes.shape[1]:,}")

        st.subheader("Column Data Types")
        types_df = pd.DataFrame(
            {
                "Column": filtered_routes.columns,
                "Data Type": filtered_routes.dtypes.astype(str).values,
            }
        )
        st.dataframe(types_df, use_container_width=True, hide_index=True)

        st.subheader("Descriptive Statistics")
        st.dataframe(
            filtered_routes.describe(include="all").transpose(),
            use_container_width=True,
        )

        st.subheader("Missing Values")
        missing_df = (
            filtered_routes.isnull()
            .sum()
            .rename_axis("Column")
            .reset_index(name="Missing Values")
        )
        st.dataframe(missing_df, use_container_width=True, hide_index=True)
    else:
        show_missing_file(
            "The route-profile dataset was not found or contains no matching records."
        )

    if not uploaded_df.empty:
        st.subheader("Uploaded CSV Preview")
        st.write(f"Rows: {uploaded_df.shape[0]:,} | Columns: {uploaded_df.shape[1]:,}")
        st.dataframe(uploaded_df, use_container_width=True)


# --------------------------------------------------
# 🔍 EDA
# --------------------------------------------------

elif selected_page == "🔎 Exploratory Data Analysis":

    st.header("Exploratory Data Analysis")

    if filtered_routes.empty:
        show_missing_file("Route-profile data is unavailable.")
    else:
        if "city" in filtered_routes.columns:
            st.subheader("Route Records by City")
            city_counts = (
                filtered_routes["city"]
                .value_counts()
                .rename_axis("City")
                .reset_index(name="Route Records")
            )
            chart = px.bar(
                city_counts,
                x="City",
                y="Route Records",
                template="plotly_dark",
            )
            st.plotly_chart(chart, use_container_width=True)

        for column, heading in [
            ("distinct_stop_count", "Distinct Stops per Route"),
            ("average_stops_per_trip", "Average Stops per Trip"),
            ("trip_count", "Scheduled Trips per Route"),
        ]:
            if column in filtered_routes.columns:
                chart_data = filtered_routes.copy()
                chart_data[column] = pd.to_numeric(
                    chart_data[column], errors="coerce"
                )
                chart_data = chart_data.dropna(subset=[column])

                if not chart_data.empty:
                    st.subheader(heading)
                    chart = px.histogram(
                        chart_data,
                        x=column,
                        nbins=30,
                        template="plotly_dark",
                    )
                    st.plotly_chart(chart, use_container_width=True)

        if "route_type" in filtered_routes.columns:
            st.subheader("Route Records by Route Type")
            route_types = (
                filtered_routes["route_type"]
                .fillna("Missing")
                .astype(str)
                .value_counts()
                .rename_axis("Route Type")
                .reset_index(name="Route Records")
            )
            chart = px.bar(
                route_types,
                x="Route Type",
                y="Route Records",
                template="plotly_dark",
            )
            st.plotly_chart(chart, use_container_width=True)

    st.header("Time-Based Analysis")

    filtered_hourly = city_filter(hourly_counts, selected_city)
    if not filtered_hourly.empty:
        st.subheader("Hourly Scheduled Trip Counts")
        st.dataframe(filtered_hourly, use_container_width=True)

        if {"hour", "trip_count", "city"}.issubset(filtered_hourly.columns):
            chart = px.line(
                filtered_hourly.sort_values("hour"),
                x="hour",
                y="trip_count",
                color="city",
                markers=True,
                template="plotly_dark",
            )
            st.plotly_chart(chart, use_container_width=True)
    else:
        st.info("Hourly-count data was not found.")

    filtered_periods = city_filter(time_period_counts, selected_city)
    if not filtered_periods.empty:
        st.subheader("Departures by Time Period")
        st.dataframe(filtered_periods, use_container_width=True)

        if {"time_period", "departure_count", "city"}.issubset(
            filtered_periods.columns
        ):
            chart = px.bar(
                filtered_periods,
                x="time_period",
                y="departure_count",
                color="city",
                barmode="group",
                template="plotly_dark",
            )
            st.plotly_chart(chart, use_container_width=True)
    else:
        st.info("Time-period data was not found.")


# --------------------------------------------------
# 🚌ROUTE ANALYSIS
# --------------------------------------------------

elif selected_page == "🚌 Route Analysis":

    st.header("Route Analysis")

    if filtered_routes.empty:
        show_missing_file("No route records match the selected filters.")
    else:
        st.subheader("Routes in View")
        st.dataframe(
            filtered_routes,
            use_container_width=True,
            hide_index=True,
        )

        if "trip_count" in filtered_routes.columns:
            top_routes = filtered_routes.copy()
            top_routes["trip_count"] = pd.to_numeric(
                top_routes["trip_count"], errors="coerce"
            )
            top_routes = (
                top_routes.dropna(subset=["trip_count"])
                .sort_values("trip_count", ascending=False)
                .head(10)
            )

            route_label = (
                "route_short_name"
                if "route_short_name" in top_routes.columns
                else "route_id"
            )

            if not top_routes.empty and route_label in top_routes.columns:
                st.subheader("Top 10 Routes by Scheduled Trip Count")
                chart = px.bar(
                    top_routes,
                    x=route_label,
                    y="trip_count",
                    color="city" if "city" in top_routes.columns else None,
                    template="plotly_dark",
                )
                st.plotly_chart(chart, use_container_width=True)


# --------------------------------------------------
# 🧩 CLUSTERING
# --------------------------------------------------

elif selected_page == "🧩 Clustering Results":

    st.header("Clustering Results")

    if not module5_summary.empty:
        st.subheader("Clustering Summary")
        st.dataframe(
            module5_summary,
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.warning("Module 5 clustering summary was not found.")

    if not route_cluster_details.empty:
        cluster_data = city_filter(route_cluster_details, selected_city)

        for column in ["kmeans_cluster", "dbscan_cluster"]:
            if column in cluster_data.columns:
                st.subheader(f"{column.replace('_', ' ').title()} Distribution")

                counts = (
                    cluster_data[column]
                    .value_counts(dropna=False)
                    .rename_axis("Cluster")
                    .reset_index(name="Route Count")
                )
                counts["Cluster"] = counts["Cluster"].astype(str)

                chart = px.bar(
                    counts,
                    x="Cluster",
                    y="Route Count",
                    template="plotly_dark",
                )
                st.plotly_chart(chart, use_container_width=True)

        st.subheader("Route Cluster Details")
        st.dataframe(
            cluster_data,
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.warning("Module 5 route-cluster details were not found.")

# --------------------------------------------------
# 🤖 PREDICTIONS
# --------------------------------------------------

elif selected_page == "🔮 Machine Learning Predictions":

    st.header("Machine Learning Predictions")

    st.info(
        "The models estimate scheduled GTFS trip counts from route features. "
        "They do not predict passenger demand or overcrowding."
    )

    if not prediction_metrics.empty:
        st.subheader("Random Forest and XGBoost Model Results")

        st.dataframe(
            prediction_metrics,
            use_container_width=True,
            hide_index=True,
        )

        st.caption(
            "MAE and RMSE measure prediction error; lower values are better. "
            "R² indicates how much variation the model explains; higher is better."
        )
    else:
        st.warning(
            "Prediction metrics were not found. Check that "
            "data/processed/module7/model_prediction_metrics.csv exists."
        )

    model_file = MODULE7 / "trained_prediction_models.joblib"

    if model_file.exists():
        st.success("Saved prediction model file is available.")
    else:
        st.info(
            "Saved model file was not found. Check that "
            "dashboard/train_prediction_models.py has been run."
        )

# --------------------------------------------------
# ⚙️ ROUTE OPTIMIZATION
# --------------------------------------------------

elif selected_page == "⚙️ Route Optimization":

    st.header("Route Optimization")

    st.warning(
        "These are simulated outputs. They are not confirmed service changes "
        "and have not been validated against real-world operating conditions."
    )

    # Apply the sidebar city selection
    filtered_candidates = city_filter(
        optimization_candidates, selected_city
    )
    filtered_schedule = city_filter(
        simulated_hourly_schedule, selected_city
    )
    if not filtered_candidates.empty:
        st.subheader("Optimization Candidates")

        # Show candidate counts for every city in the current view
        if "city" in filtered_candidates.columns:
            candidate_counts = (
                filtered_candidates["city"]
                .value_counts()
                .rename_axis("City")
                .reset_index(name="Candidate Routes")
            )
            st.dataframe(
                candidate_counts,
                use_container_width=True,
                hide_index=True,
            )

        # Remove .head(50), so the full filtered data is shown
        st.dataframe(
            filtered_candidates,
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.warning("No optimization candidates match the selected city.")

    if not filtered_schedule.empty:
        st.subheader("Simulated Hourly Schedule")

        if "city" in filtered_schedule.columns:
            schedule_counts = (
                filtered_schedule["city"]
                .value_counts()
                .rename_axis("City")
                .reset_index(name="Schedule Records")
            )
            st.dataframe(
                schedule_counts,
                use_container_width=True,
                hide_index=True,
            )

        # Remove .head(50), so all filtered schedule records are shown
        st.dataframe(
            filtered_schedule,
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No simulated schedule records match the selected city.")

# --------------------------------------------------
#📈 CURRENT VS OPTIMIZED RESULTS
# --------------------------------------------------
elif selected_page == "📈 Current vs Optimized Results":
    st.header("Current vs Optimized Results")

    st.info(
        "The optimized values are simulated results, not verified real-world changes."
    )

    if not optimization_comparison.empty:
        st.subheader("Overall Comparison")
        st.dataframe(
            optimization_comparison,
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.warning("Overall optimization comparison was not found.")

    if not city_comparison.empty:
        st.subheader("Comparison by City")
        st.dataframe(
            city_comparison,
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("City-wise comparison was not found.")

# --------------------------------------------------
# ℹ️ ABOUT
# --------------------------------------------------

elif selected_page == "ℹ️ About / Project Information":

    st.header("About RouteRanker")

    st.write(
        "RouteRanker analyzes processed GTFS public-transit schedule data "
        "for Bangalore, Hyderabad, Delhi, Mumbai, and Pune."
    )

    st.subheader("Project Limitations")
    st.markdown(
        """
        - The analysis uses scheduled GTFS data, not live transit operations.
        - Scheduled trip counts do not represent passenger demand.
        - The dashboard does not predict overcrowding.
        - Optimization outputs are simulated, not confirmed service changes.
        - Proposed changes require validation by transit operators.
        """
    )