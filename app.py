
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

from dashboard.data_loader import (
    load_project_data,
    get_available_cities,
    filter_by_city
)

from dashboard.visualizations import (
    show_route_distribution,
    show_prediction_distribution,
    show_feature_distribution,
    show_cluster_distribution
)


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="RouteRanker | Transit Optimization",
    page_icon="🚌",
    layout="wide"
)


# ==================================================
# 2. LOAD PROJECT DATA
# ==================================================

data = load_project_data()

route_data = data.get("route_features")
prediction_data = data.get("predictions")
investigation_data = data.get("investigation")
recommendation_data = data.get("recommendations")
inference_summary = data.get("inference_summary")
city_investigation_summary = data.get("city_investigation_summary")


# ==================================================
# 3. SIDEBAR NAVIGATION
# ==================================================

st.sidebar.title("🚌 RouteRanker")

st.sidebar.caption(
    "AI-Powered Public Transit Route Optimization"
)

pages = [
    "Home",
    "Dataset Overview",
    "Exploratory Data Analysis",
    "Route Analysis",
    "Clustering Results",
    "Machine Learning Predictions",
    "Optimization Recommendations",
    "Current vs Proposed Optimization",
    "About & Methodology"
]

selected_page = st.sidebar.radio(
    "Navigation",
    pages
)


# ==================================================
# 4. CITY FILTER
# ==================================================

available_cities = get_available_cities(data)

selected_cities = st.sidebar.multiselect(
    "Filter by city",
    options=available_cities,
    default=available_cities
)


# ==================================================
# 5. FILTER DATA
# ==================================================

filtered_routes = filter_by_city(
    route_data,
    selected_cities
)

filtered_predictions = filter_by_city(
    prediction_data,
    selected_cities
)

filtered_investigation = filter_by_city(
    investigation_data,
    selected_cities
)

filtered_recommendations = filter_by_city(
    recommendation_data,
    selected_cities
)

filtered_city_summary = filter_by_city(
    city_investigation_summary,
    selected_cities
)


# ==================================================
# 6. HELPER FUNCTIONS
# ==================================================

def show_missing_file_message(dataset_name):
    st.warning(
        f"The {dataset_name} dataset is unavailable. "
        "Please check the expected project output file."
    )


def show_dataframe(dataframe):
    if dataframe is None:
        st.info("Dataset is unavailable.")

    elif dataframe.empty:
        st.info("No records match the current filters.")

    else:
        st.dataframe(
            dataframe,
            use_container_width=True
        )


def metric_count(dataframe):
    return len(dataframe) if dataframe is not None else 0


def route_metric(route, column, suffix=""):
    value = route.get(column, None)

    if value is None or pd.isna(value):
        return "Unavailable"

    try:
        return f"{float(value):,.2f}{suffix}"

    except (ValueError, TypeError):
        return str(value)


def get_matching_route(dataset, city, route_id):
    if dataset is None or dataset.empty:
        return None

    required_columns = {"city", "route_id"}

    if not required_columns.issubset(dataset.columns):
        return None

    matched = dataset[
        (dataset["city"].astype(str) == str(city))
        & (dataset["route_id"].astype(str) == str(route_id))
    ]

    if matched.empty:
        return None

    return matched


def numeric_sum(dataframe, column):
    if dataframe is None or column not in dataframe.columns:
        return None

    values = pd.to_numeric(
        dataframe[column],
        errors="coerce"
    )

    return values.sum(min_count=1)


def count_missing_distance(dataframe):
    if dataframe is None or dataframe.empty:
        return 0

    if "distance_available" not in dataframe.columns:
        return 0

    available = (
        dataframe["distance_available"]
        .astype(str)
        .str.strip()
        .str.lower()
        .isin(["true", "1", "yes"])
    )

    return int((~available).sum())


# ==================================================
# 7. HOME
# ==================================================

if selected_page == "Home":

    st.title("🚌 RouteRanker")

    st.subheader(
        "AI-Powered Public Transit Route Optimization"
    )

    st.markdown("""
    RouteRanker is a data-driven public transport analysis
    project that uses GTFS timetable information, machine
    learning, clustering and route-level investigation to
    support public transport planning.
    """)

    st.divider()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Routes",
        f"{metric_count(filtered_routes):,}"
    )

    if (
        filtered_routes is not None
        and "city" in filtered_routes.columns
    ):
        city_count = filtered_routes["city"].nunique()
    else:
        city_count = 0

    col2.metric(
        "Cities",
        city_count
    )

    col3.metric(
        "Prediction Records",
        f"{metric_count(filtered_predictions):,}"
    )

    col4.metric(
        "Investigation Records",
        f"{metric_count(filtered_investigation):,}"
    )

    st.divider()

    st.subheader("Route Distribution")

    show_route_distribution(filtered_routes)

    st.subheader("Project Modules")

    st.markdown("""
    - **Module 1:** Data collection and GTFS dataset preparation
    - **Module 2:** Data preprocessing and cleaning
    - **Module 3:** Feature engineering and exploratory analysis
    - **Module 4:** Model preparation and development
    - **Module 5:** Clustering and machine learning
    - **Module 6:** Inference, route investigation and data-quality auditing
    - **Module 7:** Interactive dashboard development
    """)


# ==================================================
# 8. DATASET OVERVIEW
# ==================================================

elif selected_page == "Dataset Overview":

    st.title("Dataset Overview")

    if filtered_routes is None:

        show_missing_file_message("Route features")

    else:

        col1, col2 = st.columns(2)

        col1.metric(
            "Total Route Records",
            f"{len(filtered_routes):,}"
        )

        col2.metric(
            "Number of Features",
            len(filtered_routes.columns)
        )

        st.subheader("Dataset Preview")

        show_dataframe(
            filtered_routes.head(100)
        )

        st.subheader("Column Information")

        information = pd.DataFrame({
            "Column": filtered_routes.columns,
            "Data Type": filtered_routes.dtypes.astype(str).values,
            "Missing Values": filtered_routes.isna().sum().values,
            "Missing Percentage": (
                filtered_routes.isna().mean().values * 100
            ).round(2)
        })

        show_dataframe(information)

        st.subheader("Numerical Summary")

        numeric_data = filtered_routes.select_dtypes(
            include="number"
        )

        if not numeric_data.empty:
            show_dataframe(
                numeric_data.describe().T
            )

        st.subheader("Filter Records")

        if "city" in filtered_routes.columns:

            city_options = sorted(
                filtered_routes["city"]
                .dropna()
                .astype(str)
                .unique()
            )

            city_filter = st.selectbox(
                "Select a city to inspect",
                ["All cities"] + city_options
            )

            if city_filter != "All cities":

                city_records = filtered_routes[
                    filtered_routes["city"].astype(str)
                    == city_filter
                ]

            else:
                city_records = filtered_routes

            show_dataframe(city_records)


# ==================================================
# 9. EXPLORATORY DATA ANALYSIS
# ==================================================

elif selected_page == "Exploratory Data Analysis":

    st.title("Exploratory Data Analysis")

    if filtered_routes is None:

        show_missing_file_message("Route features")

    elif filtered_routes.empty:

        st.info(
            "No route records match the selected filters."
        )

    else:

        st.subheader("Routes by City")

        show_route_distribution(filtered_routes)

        st.subheader("Numerical Feature Distribution")

        numeric_features = (
            filtered_routes
            .select_dtypes(include="number")
            .columns.tolist()
        )

        if numeric_features:

            feature = st.selectbox(
                "Choose a numerical feature",
                numeric_features
            )

            show_feature_distribution(
                filtered_routes,
                feature
            )

        else:

            st.info(
                "No numerical features are available."
            )

        st.divider()

        st.subheader(
            "Route Feature Correlation Matrix"
        )

        st.markdown("""
        This heatmap illustrates the Pearson correlation
        between numerical route features.

        - **Blue:** Positive correlation
        - **White:** Correlation near zero
        - **Red:** Negative correlation
        """)

        numeric_data = filtered_routes.select_dtypes(
            include="number"
        ).copy()

        numeric_data = numeric_data.dropna(
            axis=1,
            how="all"
        )

        numeric_data = numeric_data.loc[
            :,
            numeric_data.nunique(dropna=True) > 1
        ]

        if numeric_data.shape[1] >= 2:

            correlation = numeric_data.corr(
                method="pearson",
                min_periods=2
            )

            heatmap_values = correlation.to_numpy(
                dtype=float,
                copy=True
            )

            lower_triangle_mask = np.tril(
                np.ones(
                    correlation.shape,
                    dtype=bool
                )
            )

            heatmap_values[
                ~lower_triangle_mask
            ] = np.nan

            readable_names = [
                column.replace("_", " ").title()
                for column in correlation.columns
            ]

            annotations = np.empty(
                heatmap_values.shape,
                dtype=object
            )

            for i in range(heatmap_values.shape[0]):

                for j in range(heatmap_values.shape[1]):

                    value = heatmap_values[i, j]

                    if np.isfinite(value):
                        annotations[i, j] = f"{value:.2f}"
                    else:
                        annotations[i, j] = ""

            figure = go.Figure(
                data=go.Heatmap(
                    z=heatmap_values,
                    x=readable_names,
                    y=readable_names,
                    text=annotations,
                    texttemplate="%{text}",
                    textfont=dict(size=10),

                    colorscale=[
                        [0.0, "#B2182B"],
                        [0.5, "#F7F7F7"],
                        [1.0, "#2166AC"]
                    ],

                    zmin=-1,
                    zmax=1,
                    zmid=0,

                    colorbar=dict(
                        title=dict(text="Correlation"),
                        tickvals=[-1, -0.5, 0, 0.5, 1]
                    ),

                    hovertemplate=(
                        "<b>%{y}</b><br>"
                        "Compared with: %{x}<br>"
                        "Correlation: %{z:.3f}"
                        "<extra></extra>"
                    ),

                    xgap=2,
                    ygap=2
                )
            )

            figure.update_layout(
                title={
                    "text": "Route Feature Correlation Matrix",
                    "x": 0.5,
                    "xanchor": "center"
                },

                height=max(
                    750,
                    len(readable_names) * 42
                ),

                margin=dict(
                    l=210,
                    r=90,
                    t=100,
                    b=240
                ),

                xaxis=dict(
                    title="Features",
                    tickangle=-45,
                    side="bottom",
                    automargin=True,
                    tickfont=dict(size=10)
                ),

                yaxis=dict(
                    title="Features",
                    autorange="reversed",
                    automargin=True,
                    tickfont=dict(size=10)
                ),

                template="plotly_dark"
            )

            st.plotly_chart(
                figure,
                use_container_width=True
            )

            st.caption("""
            Pearson correlation coefficients range from -1 to +1.
            Red represents negative correlation, white represents
            correlation near zero, and blue represents positive
            correlation. Blank cells represent omitted upper-triangle
            values or unavailable correlations. Correlation does not
            establish causation.
            """)

        else:

            st.info(
                "Not enough variable numerical features "
                "to calculate a correlation matrix."
            )


# ==================================================
# 10. ROUTE ANALYSIS
# ==================================================

elif selected_page == "Route Analysis":

    st.title("Route Analysis")

    if filtered_routes is None:

        show_missing_file_message("Route features")

    elif filtered_routes.empty:

        st.info(
            "No routes match the selected filters."
        )

    elif not {"city", "route_id"}.issubset(
        filtered_routes.columns
    ):

        st.warning(
            "The route dataset must contain city and route_id columns."
        )

    else:

        st.write("""
        Explore individual routes, timetable characteristics,
        machine learning results and investigation recommendations.
        """)

        route_choices = (
            filtered_routes[
                ["city", "route_id"]
            ]
            .dropna()
            .astype(str)
            .drop_duplicates()
            .sort_values(["city", "route_id"])
        )

        route_options = route_choices.to_dict("records")

        if not route_options:

            st.info("No valid route selections are available.")

        else:

            selected_option = st.selectbox(
                "Select a route",
                route_options,
                format_func=lambda x: (
                    f"{x['city']} — Route {x['route_id']}"
                )
            )

            selected_city = selected_option["city"]
            selected_route = selected_option["route_id"]

            route_match = filtered_routes[
                (filtered_routes["city"].astype(str) == selected_city)
                & (filtered_routes["route_id"].astype(str) == selected_route)
            ]

            if route_match.empty:

                st.warning(
                    "The selected route could not be found."
                )

            else:

                route = route_match.iloc[0]

                st.divider()

                st.subheader(
                    f"Route {selected_route} — {selected_city}"
                )

                st.subheader("Timetable Characteristics")

                col1, col2, col3, col4 = st.columns(4)

                col1.metric(
                    "Scheduled Trips",
                    route_metric(route, "scheduled_trip_count")
                )

                col2.metric(
                    "Average Duration",
                    route_metric(
                        route,
                        "average_trip_duration_minutes",
                        " min"
                    )
                )

                col3.metric(
                    "Average Stops",
                    route_metric(
                        route,
                        "average_stops_per_trip"
                    )
                )

                col4.metric(
                    "Average Headway",
                    route_metric(
                        route,
                        "average_headway_minutes",
                        " min"
                    )
                )

                col5, col6, col7, col8 = st.columns(4)

                col5.metric(
                    "Median Headway",
                    route_metric(
                        route,
                        "median_headway_minutes",
                        " min"
                    )
                )

                col6.metric(
                    "Trips Flagged",
                    route_metric(
                        route,
                        "trips_flagged_for_review"
                    )
                )

                col7.metric(
                    "Extreme Schedule Records",
                    route_metric(
                        route,
                        "extreme_schedule_trip_count"
                    )
                )

                col8.metric(
                    "Shape Count",
                    route_metric(route, "shape_count")
                )

                st.divider()

                st.subheader(
                    "Route Distance and Geometry"
                )

                distance_columns = [
                    "distance_available",
                    "distance_status",
                    "distance_match_status",
                    "minimum_shape_distance_km",
                    "median_shape_distance_km",
                    "maximum_shape_distance_km",
                    "shapes_with_large_gaps"
                ]

                available_distance_columns = [
                    c for c in distance_columns
                    if c in route_match.columns
                ]

                if available_distance_columns:

                    show_dataframe(
                        route_match[
                            available_distance_columns
                        ].reset_index(drop=True)
                    )

                    distance_available = route.get(
                        "distance_available"
                    )

                    if (
                        pd.isna(distance_available)
                        or str(distance_available).strip().lower()
                        not in ["true", "1", "yes"]
                    ):

                        st.warning(
                            "Route distance information is unavailable "
                            "or incomplete. Distance-based conclusions "
                            "should not be made for this route."
                        )

                else:

                    st.info(
                        "No route geometry information is available."
                    )

                prediction_match = get_matching_route(
                    filtered_predictions,
                    selected_city,
                    selected_route
                )

                st.divider()

                st.subheader("Machine Learning Results")

                if prediction_match is not None:

                    prediction_columns = [
                        "module6_kmeans_cluster",
                        "module6_dbscan_cluster",
                        "module6_dbscan_status",
                        "module6_random_forest_prediction",
                        "module6_xgboost_prediction"
                    ]

                    available_columns = [
                        c for c in prediction_columns
                        if c in prediction_match.columns
                    ]

                    if available_columns:

                        show_dataframe(
                            prediction_match[
                                available_columns
                            ].reset_index(drop=True)
                        )

                    else:

                        st.info(
                            "Prediction columns are unavailable."
                        )

                else:

                    st.info(
                        "No matching Module 6 prediction record was found."
                    )

                investigation_match = get_matching_route(
                    filtered_investigation,
                    selected_city,
                    selected_route
                )

                st.divider()

                st.subheader("Route Investigation")

                if investigation_match is not None:

                    investigation_columns = [
                        "investigation_priority",
                        "investigation_score",
                        "investigation_reasons",
                        "recommended_review_action",
                        "route_data_coverage",
                        "flagged_trip_percentage",
                        "high_headway_relative_to_city"
                    ]

                    available_columns = [
                        c for c in investigation_columns
                        if c in investigation_match.columns
                    ]

                    if available_columns:

                        show_dataframe(
                            investigation_match[
                                available_columns
                            ].reset_index(drop=True)
                        )

                    else:

                        st.info(
                            "Investigation detail columns are unavailable."
                        )

                else:

                    st.info(
                        "No matching route investigation record was found."
                    )

                recommendation_match = get_matching_route(
                    filtered_recommendations,
                    selected_city,
                    selected_route
                )

                st.divider()

                st.subheader("Optimization Recommendation")

                if recommendation_match is not None:

                    if (
                        "optimization_recommendation"
                        in recommendation_match.columns
                    ):

                        recommendations = (
                            recommendation_match[
                                "optimization_recommendation"
                            ].dropna()
                        )

                        if not recommendations.empty:

                            for recommendation in recommendations:
                                st.info(str(recommendation))

                        else:

                            st.info(
                                "No recommendation text is available."
                            )

                    if (
                        "predicted_operational_category"
                        in recommendation_match.columns
                    ):

                        category = recommendation_match.iloc[0][
                            "predicted_operational_category"
                        ]

                        st.write(
                            "**Predicted operational proxy category:**",
                            category
                        )

                else:

                    st.info(
                        "No matching optimization recommendation was found."
                    )

                st.caption("""
                Predictions and recommendations are analytical outputs.
                They do not establish actual passenger demand or verified
                route efficiency.
                """)

                st.divider()

                st.subheader("Complete Route Feature Record")

                show_dataframe(
                    route_match.reset_index(drop=True)
                )

                csv_data = route_match.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    label="Download Selected Route Data",
                    data=csv_data,
                    file_name=(
                        f"{selected_city}_{selected_route}_route_analysis.csv"
                    ),
                    mime="text/csv"
                )

    st.divider()

    st.subheader("All Filtered Route Records")

    show_dataframe(filtered_routes)


# ==================================================
# 11. CLUSTERING RESULTS
# ==================================================

elif selected_page == "Clustering Results":

    st.title("Clustering Results")

    if filtered_predictions is None:

        show_missing_file_message("Clustering predictions")

    elif filtered_predictions.empty:

        st.info(
            "No clustering records match the selected filters."
        )

    else:

        st.markdown("""
        Clustering groups routes with similar feature patterns.
        A cluster number does not automatically represent good
        or poor route performance.
        """)

        st.subheader("K-Means Clustering")

        show_cluster_distribution(
            filtered_predictions,
            "module6_kmeans_cluster"
        )

        st.subheader("DBSCAN Clustering")

        show_cluster_distribution(
            filtered_predictions,
            "module6_dbscan_cluster"
        )

        st.subheader("DBSCAN Assignment Status")

        show_prediction_distribution(
            filtered_predictions,
            "module6_dbscan_status"
        )

        st.subheader("Cluster Records")

        show_dataframe(filtered_predictions)


# ==================================================
# 12. MACHINE LEARNING PREDICTIONS
# ==================================================

elif selected_page == "Machine Learning Predictions":

    st.title("Machine Learning Predictions")

    if filtered_predictions is None:

        show_missing_file_message("Prediction")

    elif filtered_predictions.empty:

        st.info(
            "No prediction records match the selected filters."
        )

    else:

        st.markdown("""
        These predictions represent operational proxy categories
        generated from timetable-derived features.

        They are not direct measurements of passenger demand
        or verified route efficiency.
        """)

        st.subheader("Random Forest Predictions")

        show_prediction_distribution(
            filtered_predictions,
            "module6_random_forest_prediction"
        )

        st.subheader("XGBoost Predictions")

        show_prediction_distribution(
            filtered_predictions,
            "module6_xgboost_prediction"
        )

        st.subheader("Prediction Records")

        show_dataframe(filtered_predictions)


# ==================================================
# 13. OPTIMIZATION RECOMMENDATIONS
# ==================================================

elif selected_page == "Optimization Recommendations":

    st.title("Route Optimization Recommendations")

    st.markdown("""
    The recommendations below are generated from existing
    project analysis.

    They are proposed review actions, not proof that a route
    has already been optimized.
    """)

    if filtered_recommendations is None:

        show_missing_file_message(
            "Optimization recommendations"
        )

    elif filtered_recommendations.empty:

        st.info(
            "No recommendation records match the selected filters."
        )

    else:

        if (
            "predicted_operational_category"
            in filtered_recommendations.columns
        ):

            show_prediction_distribution(
                filtered_recommendations,
                "predicted_operational_category"
            )

        if (
            "optimization_recommendation"
            in filtered_recommendations.columns
        ):

            st.subheader("Recommendations")

            recommendation_columns = [
                column
                for column in [
                    "city",
                    "route_id",
                    "predicted_operational_category",
                    "optimization_recommendation"
                ]
                if column in filtered_recommendations.columns
            ]

            show_dataframe(
                filtered_recommendations[
                    recommendation_columns
                ]
            )

    st.divider()

    st.subheader("Route Investigation Priorities")

    if filtered_investigation is None:

        show_missing_file_message("Route investigation")

    elif filtered_investigation.empty:

        st.info(
            "No investigation records are available."
        )

    else:

        investigation_columns = [
            column
            for column in [
                "city",
                "route_id",
                "investigation_priority",
                "investigation_score",
                "investigation_reasons",
                "recommended_review_action",
                "route_data_coverage"
            ]
            if column in filtered_investigation.columns
        ]

        show_dataframe(
            filtered_investigation[
                investigation_columns
            ]
        )


# ==================================================
# 14. CURRENT VS PROPOSED OPTIMIZATION
# ==================================================

elif selected_page == "Current vs Proposed Optimization":

    st.title("Current Conditions vs Proposed Optimization Actions")

    st.markdown("""
    This section compares the existing timetable-derived route
    conditions with the review actions proposed by RouteRanker.

    **Important:** The current project outputs contain baseline
    measurements and recommendations, but no completed
    before-and-after optimization simulation. Proposed actions
    are therefore not presented as measured improvements.
    """)

    st.divider()

    # ----------------------------------------------
    # A. CURRENT BASELINE
    # ----------------------------------------------

    st.header("A. Current Network Baseline")

    if filtered_routes is None:

        show_missing_file_message("Route features")

    elif filtered_routes.empty:

        st.info("No route records match the selected city filters.")

    else:

        total_routes = len(filtered_routes)

        scheduled_trip_total = numeric_sum(
            filtered_routes,
            "scheduled_trip_count"
        )

        flagged_trip_total = numeric_sum(
            filtered_routes,
            "trips_flagged_for_review"
        )

        missing_distance_routes = count_missing_distance(
            filtered_routes
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Routes in Selection",
            f"{total_routes:,}"
        )

        col2.metric(
            "Scheduled Trips (Route Totals)",
            (
                f"{scheduled_trip_total:,.0f}"
                if scheduled_trip_total is not None
                else "Unavailable"
            )
        )

        col3.metric(
            "Trips Flagged for Review",
            (
                f"{flagged_trip_total:,.0f}"
                if flagged_trip_total is not None
                else "Unavailable"
            )
        )

        col4.metric(
            "Routes Without Distance",
            f"{missing_distance_routes:,}"
        )

        st.caption(
            "Scheduled trip totals are sums of route-level scheduled-trip "
            "counts. They are not passenger counts or passenger demand."
        )

        st.subheader("Current Route Investigation Priorities")

        if (
            filtered_city_summary is not None
            and not filtered_city_summary.empty
        ):

            priority_columns = [
                column
                for column in [
                    "city",
                    "total_routes",
                    "high_priority_routes",
                    "medium_priority_routes",
                    "low_priority_routes",
                    "routes_without_distance",
                    "routes_with_shape_gaps",
                    "routes_with_extreme_schedules"
                ]
                if column in filtered_city_summary.columns
            ]

            show_dataframe(
                filtered_city_summary[priority_columns]
            )

            if {
                "high_priority_routes",
                "medium_priority_routes",
                "low_priority_routes"
            }.issubset(filtered_city_summary.columns):

                high_total = numeric_sum(
                    filtered_city_summary,
                    "high_priority_routes"
                )

                medium_total = numeric_sum(
                    filtered_city_summary,
                    "medium_priority_routes"
                )

                low_total = numeric_sum(
                    filtered_city_summary,
                    "low_priority_routes"
                )

                st.subheader("Investigation Priority Distribution")

                priority_chart_data = pd.DataFrame({
                    "Priority": [
                        "High",
                        "Medium",
                        "Low"
                    ],
                    "Routes": [
                        high_total or 0,
                        medium_total or 0,
                        low_total or 0
                    ]
                })

                priority_figure = go.Figure(
                    data=[
                        go.Bar(
                            x=priority_chart_data["Priority"],
                            y=priority_chart_data["Routes"],
                            text=priority_chart_data["Routes"],
                            textposition="auto"
                        )
                    ]
                )

                priority_figure.update_layout(
                    title="Routes by Investigation Priority",
                    xaxis_title="Investigation Priority",
                    yaxis_title="Number of Routes",
                    template="plotly_dark"
                )

                st.plotly_chart(
                    priority_figure,
                    use_container_width=True
                )

        else:

            st.info(
                "The city investigation summary is unavailable."
            )

        st.subheader("Current Timetable Feature Summary")

        baseline_columns = [
            column
            for column in [
                "scheduled_trip_count",
                "average_trip_duration_minutes",
                "average_stops_per_trip",
                "average_headway_minutes",
                "median_headway_minutes",
                "trips_flagged_for_review",
                "extreme_schedule_trip_count",
                "distance_available"
            ]
            if column in filtered_routes.columns
        ]

        if baseline_columns:

            baseline_summary = (
                filtered_routes[baseline_columns]
                .describe()
                .T
                .reset_index()
                .rename(columns={"index": "Feature"})
            )

            show_dataframe(baseline_summary)

    st.divider()

    # ----------------------------------------------
    # B. MODEL INFERENCE SUMMARY
    # ----------------------------------------------

    st.header("B. Existing Machine Learning Inference")

    st.markdown("""
    The following summary represents the existing Module 6
    model inference output. It is a project-wide summary and
    is not recalculated by the city filter.
    """)

    if inference_summary is None:

        show_missing_file_message("Inference summary")

    elif inference_summary.empty:

        st.info("The inference summary contains no records.")

    else:

        show_dataframe(inference_summary)

        if {
            "model",
            "category",
            "route_count"
        }.issubset(inference_summary.columns):

            st.subheader("Model Prediction Category Distribution")

            inference_chart = go.Figure()

            for model_name in inference_summary["model"].dropna().unique():

                model_rows = inference_summary[
                    inference_summary["model"] == model_name
                ]

                inference_chart.add_trace(
                    go.Bar(
                        name=str(model_name),
                        x=model_rows["category"].astype(str),
                        y=pd.to_numeric(
                            model_rows["route_count"],
                            errors="coerce"
                        )
                    )
                )

            inference_chart.update_layout(
                barmode="group",
                title="Module 6 Inference Results by Model",
                xaxis_title="Predicted Category",
                yaxis_title="Number of Routes",
                template="plotly_dark"
            )

            st.plotly_chart(
                inference_chart,
                use_container_width=True
            )

    st.divider()

    # ----------------------------------------------
    # C. PROPOSED REVIEW ACTIONS
    # ----------------------------------------------

    st.header("C. Proposed Optimization and Review Actions")

    st.markdown("""
    These actions are drawn from the existing Module 5
    recommendations and Module 6 route investigation outputs.
    They identify areas for further operational review.
    """)

    if (
        filtered_recommendations is None
        or filtered_recommendations.empty
    ):

        show_missing_file_message(
            "Optimization recommendations"
        )

    else:

        proposed_columns = [
            column
            for column in [
                "city",
                "route_id",
                "predicted_operational_category",
                "operational_proxy_score",
                "scheduled_trip_count",
                "average_trip_duration_minutes",
                "average_headway_minutes",
                "distance_status",
                "optimization_recommendation"
            ]
            if column in filtered_recommendations.columns
        ]

        show_dataframe(
            filtered_recommendations[proposed_columns]
        )

    st.divider()

    # ----------------------------------------------
    # D. CURRENT VS PROPOSED COMPARISON
    # ----------------------------------------------

    st.header("D. Current Conditions vs Proposed Actions")

    st.markdown("""
    The table below links observed timetable characteristics
    and investigation findings to the corresponding proposed
    review action. It does not contain simulated post-intervention
    values.
    """)

    if (
        filtered_routes is not None
        and not filtered_routes.empty
        and filtered_recommendations is not None
        and not filtered_recommendations.empty
    ):

        comparison_data = filtered_routes.copy()

        if (
            filtered_investigation is not None
            and not filtered_investigation.empty
        ):

            investigation_columns = [
                column
                for column in [
                    "city",
                    "route_id",
                    "investigation_priority",
                    "investigation_score",
                    "investigation_reasons",
                    "recommended_review_action",
                    "route_data_coverage"
                ]
                if column in filtered_investigation.columns
            ]

            if {"city", "route_id"}.issubset(investigation_columns):

                investigation_subset = (
                    filtered_investigation[investigation_columns]
                    .drop_duplicates(
                        subset=["city", "route_id"]
                    )
                )

                comparison_data = comparison_data.merge(
                    investigation_subset,
                    on=["city", "route_id"],
                    how="left"
                )

        recommendation_columns = [
            column
            for column in [
                "city",
                "route_id",
                "optimization_recommendation",
                "predicted_operational_category"
            ]
            if column in filtered_recommendations.columns
        ]

        if {"city", "route_id"}.issubset(recommendation_columns):

            recommendation_subset = (
                filtered_recommendations[recommendation_columns]
                .drop_duplicates(
                    subset=["city", "route_id"]
                )
            )

            comparison_data = comparison_data.merge(
                recommendation_subset,
                on=["city", "route_id"],
                how="left",
                suffixes=("", "_recommendation")
            )

        comparison_columns = [
            column
            for column in [
                "city",
                "route_id",
                "scheduled_trip_count",
                "average_trip_duration_minutes",
                "average_headway_minutes",
                "trips_flagged_for_review",
                "distance_status",
                "investigation_priority",
                "investigation_score",
                "investigation_reasons",
                "recommended_review_action",
                "optimization_recommendation",
                "predicted_operational_category"
            ]
            if column in comparison_data.columns
        ]

        if comparison_columns:

            show_dataframe(
                comparison_data[comparison_columns]
            )

            comparison_csv = comparison_data[
                comparison_columns
            ].to_csv(index=False).encode("utf-8")

            st.download_button(
                label="Download Current vs Proposed Review Data",
                data=comparison_csv,
                file_name="routeranker_current_vs_proposed_review.csv",
                mime="text/csv"
            )

    else:

        st.info(
            "The current route data or recommendation data "
            "is unavailable for comparison."
        )

    st.divider()

    # ----------------------------------------------
    # E. LIMITATIONS AND NEXT VALIDATION
    # ----------------------------------------------

    st.header("E. Interpretation and Validation")

    st.markdown("""
    **What the current project can show**

    - Existing scheduled trip counts and timetable-derived features.
    - Routes flagged for investigation.
    - Route-level model predictions and clustering results.
    - Missing route-distance information and other data-quality concerns.
    - Recommendations for further operational review.

    **What has not yet been measured**

    - Actual passenger demand or occupancy.
    - Actual waiting-time reductions after intervention.
    - Verified travel-time savings.
    - Actual fuel or operating-cost savings.
    - Changes in service coverage after implementation.
    - Before-and-after route performance.

    **Recommended next stage**

    To calculate genuine optimization improvements, implement a
    separate optimization and simulation stage. Define baseline
    service conditions, specify constraints and proposed timetable
    changes, simulate the revised services, and compare both
    scenarios using the same performance indicators.
    """)

    st.info(
        "RouteRanker currently provides a baseline analysis and "
        "proposed review framework. It does not claim completed "
        "or simulated optimization improvements."
    )


# ==================================================
# 15. ABOUT & METHODOLOGY
# ==================================================

elif selected_page == "About & Methodology":

    st.title("About RouteRanker")

    st.markdown("""
    ### Project Objective

    To develop an AI-assisted public transport route analysis
    platform using GTFS timetable data.

    ### Analytical Methods

    - Pandas-based data processing
    - Exploratory data analysis
    - K-Means clustering
    - DBSCAN clustering
    - Random Forest classification
    - XGBoost classification
    - Rule-based route investigation

    ### Important Methodological Limitations

    1. GTFS timetable information describes scheduled services,
       not actual passenger counts.

    2. Machine learning categories are based on operational
       proxy labels derived from timetable features.

    3. High investigation priority indicates a need for review,
       not confirmed poor route efficiency.

    4. Missing route geometry limits distance-based analysis.

    5. DBSCAN does not provide a native prediction method for
       unseen records. Module 6 uses a nearest-core-sample
       assignment heuristic.

    6. The Module 6 inference run uses the same 10,514 routes
       as the existing project dataset. It validates pipeline
       execution, not generalization to unseen routes.

    7. No actual before-and-after optimization simulation is
       claimed by this dashboard.

    ### Project Scope

    RouteRanker is a decision-support and analytical prototype.
    Its outputs should be validated against operational and
    passenger-level data before real-world implementation.
    """)
