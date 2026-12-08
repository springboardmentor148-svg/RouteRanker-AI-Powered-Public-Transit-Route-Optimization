"""Page renderers for the nine RouteRanker dashboard sections."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from config import PALETTE, SECTIONS, TEAM_CREDITS, TECHNOLOGIES
from modules.animations import show_motion
from modules.clustering import cluster_counts, cluster_profile, pca_coordinates
from modules.data_loader import DashboardData
from modules.optimization import SIMULATION_LABEL, comparison_view, filter_candidates, stop_coverage_note
from modules.predictions import classifier_status, prepared_features_for_route
from modules.route_analysis import dataset_summary, filter_routes, missing_value_summary, numeric_features, top_routes
from modules.ui_components import actual_badge, download_csv, metric_cards, page_header, render_chart, render_table
from modules.visualizations import (
    city_route_counts, cluster_bar_comparison, cluster_donut, cluster_profile_chart,
    correlation_heatmap, feature_histogram, hourly_service, metric_comparison,
    pca_scatter, ranked_routes, stop_coordinates, theme_figure,
)


def _filtered_routes(data: DashboardData, filters: dict) -> pd.DataFrame:
    return filter_routes(data.routes, filters.get("city"), filters.get("query", ""))


def _filtered_prepared(data: DashboardData, filters: dict) -> pd.DataFrame:
    frame = data.prepared
    if frame.empty:
        return frame.copy()
    if filters.get("city", "All cities").casefold() != "all cities" and "city" in frame:
        frame = frame.loc[frame["city"].astype("string").str.casefold().eq(filters["city"].casefold())]
    query = filters.get("query", "").strip().casefold()
    if query and "route_id" in frame:
        mask = frame["route_id"].astype("string").str.casefold().str.contains(query, regex=False, na=False)
        if "route_name" in frame:
            mask |= frame["route_name"].astype("string").str.casefold().str.contains(query, regex=False, na=False)
        frame = frame.loc[mask]
    return frame.copy()


def _route_options(frame: pd.DataFrame) -> list[str]:
    if frame.empty or not {"city", "route_id"}.issubset(frame.columns):
        return []
    return (frame["city"].astype(str) + " | " + frame["route_id"].astype(str)).drop_duplicates().sort_values().tolist()


def _lookup_option(frame: pd.DataFrame, option: str) -> pd.Series | None:
    if not option or " | " not in option:
        return None
    city, route_id = option.split(" | ", 1)
    selected = frame.loc[
        frame["city"].astype("string").str.casefold().eq(city.casefold())
        & frame["route_id"].astype("string").str.replace(r"\.0$", "", regex=True).eq(route_id)
    ]
    return selected.iloc[0] if not selected.empty else None


def _route_detail_card(row: pd.Series | None, title: str) -> None:
    st.markdown(f"#### {title}")
    if row is None:
        st.info("Choose a route to see its available schedule features.")
        return
    route_name = str(row.get("route_name", "")).strip()
    st.markdown('<div class="rr-ticket">', unsafe_allow_html=True)
    st.markdown(f"**{route_name or 'Route record'}**  ·  `{row.get('city', '—')}` / `{row.get('route_id', '—')}`")
    values = [
        ("Scheduled trips", "n_trips", "trips"),
        ("Route length", "length_km", "km"),
        ("Median headway", "median_headway_min", "min"),
        ("Unique stops on this route", "n_unique_stops", "stops / route"),
        ("Median trip duration", "median_trip_duration_min", "min"),
        ("Service span", "service_span_h", "hours"),
    ]
    cols = st.columns(3)
    for index, (label, key, suffix) in enumerate(values):
        value = pd.to_numeric(pd.Series([row.get(key)]), errors="coerce").iloc[0]
        text = "Not available" if pd.isna(value) else f"{value:,.2f} {suffix}"
        cols[index % 3].caption(label)
        cols[index % 3].write(text)
    st.markdown('</div>', unsafe_allow_html=True)


def _download_route_table(frame: pd.DataFrame, key: str, label: str = "Download filtered CSV") -> None:
    download_csv(frame, label, "routeranker_filtered_routes.csv", key)


def page_home(data: DashboardData, filters: dict) -> None:
    routes = _filtered_routes(data, filters)
    prepared = _filtered_prepared(data, filters)
    summary = dataset_summary(routes)
    model_index = data.model_metadata.get("model_index", {})
    saved_features = model_index.get("feature_columns", []) if isinstance(model_index, dict) else []
    if saved_features:
        feature_count = len(saved_features)
    elif not prepared.empty:
        excluded = {"split", "route_type"}
        feature_count = len([column for column in prepared.select_dtypes(include="number").columns if column not in excluded])
    else:
        feature_count = 0
    page_header("See the network behind the timetable", "Explore route characteristics, saved clustering results and the Module 6 scenario in one place.", "ROUTERANKER · TRANSPORT ANALYTICS")
    show_motion(data.root, "destinations_map", filters.get("animation_enabled", True), "Route network introduction")
    st.write("")
    actual_badge()
    metric_cards([
        ("Routes in view", f"{summary['routes']:,}", None),
        ("Cities in view", f"{summary['cities']:,}", None),
        ("Route records", f"{summary['records']:,}", None),
        ("Model features", f"{feature_count:,}", None),
    ])
    st.caption("Counts are calculated from the loaded route-feature records and prepared Module 4 matrix. Route counts are unique by city and route ID.")
    left, right = st.columns([1.25, 1])
    with left:
        st.subheader("Project at a glance")
        st.write("RouteRanker brings GTFS-derived scheduled-service data together with descriptive analysis, saved K-Means/DBSCAN groups and a clearly marked Module 6 frequency sensitivity scenario.")
        st.markdown("<span class='rr-chip'>GTFS-derived</span><span class='rr-chip'>Schedule-level data</span><span class='rr-chip'>Saved models</span><span class='rr-chip'>Local dashboard</span>", unsafe_allow_html=True)
    with right:
        st.subheader("Interpret results carefully")
        st.info("Scheduled trips are not passenger boardings. A cluster is a group of similar feature records, and an optimization candidate is not a validated service change.")
    chart = city_route_counts(routes)
    if chart is not None:
        render_chart(chart, "home_city_routes")


def page_dataset(data: DashboardData, filters: dict) -> None:
    page_header("Dataset overview", "Inspect the route-feature data and the preprocessed feature matrix without changing the source files.")
    show_motion(data.root, "cities", filters.get("animation_enabled", True), "Cities represented by the available route data")
    raw, prepared = _filtered_routes(data, filters), _filtered_prepared(data, filters)
    raw_tab, prepared_tab, upload_tab = st.tabs(["Route features", "Module 4 model-ready features", "Optional upload"])
    with raw_tab:
        actual_badge()
        summary = dataset_summary(raw)
        metric_cards([("Rows", f"{summary['records']:,}", None), ("Routes", f"{summary['routes']:,}", None), ("Cities", f"{summary['cities']:,}", None), ("Columns", f"{len(raw.columns):,}", None)])
        if not raw.empty:
            missing = missing_value_summary(raw)
            st.caption("Missing values remain missing unless the saved Module 4 transformation explicitly handled a model feature. This view does not fill values.")
            with st.expander("Columns, types and missing values"):
                schema = pd.DataFrame({"column": raw.columns, "dtype": [str(raw[column].dtype) for column in raw.columns], "missing_rows": [int(raw[column].isna().sum()) for column in raw.columns]})
                render_table(schema, height=360, key="raw_schema")
                if not missing.empty:
                    st.subheader("Statistical summary")
                    render_table(raw.describe(include="all").transpose().reset_index(names="column"), height=380, key="raw_summary")
            max_rows = min(len(raw), 2000)
            display_rows = st.slider("Preview rows", min_value=1, max_value=max(1, max_rows), value=min(25, max_rows), key="dataset_preview_rows")
            render_table(raw.head(display_rows), height=460, key="raw_preview")
            _download_route_table(raw, "download_raw_routes")
        else:
            st.info("No route rows match the selected filters.")
    with prepared_tab:
        if prepared.empty:
            st.warning("The prepared Module 4 dataset is not available for this filter.")
        else:
            metric_cards([("Rows", f"{len(prepared):,}", None), ("Columns", f"{len(prepared.columns):,}", None), ("Model features", f"{len([c for c in prepared.select_dtypes(include='number').columns]):,}", None)])
            st.caption("This is the saved Module 4 feature matrix with route metadata. Values are already transformed; do not scale it again.")
            render_table(prepared.head(min(100, len(prepared))), height=440, key="prepared_preview")
            _download_route_table(prepared, "download_prepared_routes", "Download prepared CSV")
    with upload_tab:
        st.write("Upload a CSV or Excel route table for a separate schema check. Uploads are not merged into the trained models or written to disk.")
        uploaded = st.file_uploader("Choose a route table", type=["csv", "xlsx", "xls"], key="dataset_upload")
        if uploaded is not None:
            from modules.data_validation import read_uploaded_table
            frame, report, error = read_uploaded_table(uploaded.name, uploaded.getvalue())
            if error:
                st.error(error)
            elif frame is not None and report is not None:
                st.success(f"Valid route key schema · {report.row_count:,} rows · values preserved.")
                render_table(frame.head(100), height=400, key="uploaded_preview")
                download_csv(frame, "Download uploaded table as CSV", "uploaded_routes.csv", "download_uploaded_routes")


def page_eda(data: DashboardData, filters: dict) -> None:
    page_header("Exploratory data analysis", "Compare scheduled route features and the hourly service summaries that are present in the project.")
    show_motion(data.root, "animated_line_chart", filters.get("animation_enabled", True), "Schedule analytics")
    routes = _filtered_routes(data, filters)
    if routes.empty:
        st.info("No route records match the current filters.")
        return
    actual_badge()
    render_chart(city_route_counts(routes), "eda_city_routes")
    features = numeric_features(routes)
    if features:
        feature = st.selectbox("Feature distribution", features, index=features.index("n_trips") if "n_trips" in features else 0, key="eda_hist_feature")
        render_chart(feature_histogram(routes, feature), "eda_feature_hist")
        default_corr = [name for name in ("n_trips", "median_headway_min", "length_km", "median_trip_duration_min", "n_unique_stops", "service_span_h") if name in features][:5]
        corr_features = st.multiselect("Correlation features", features, default=default_corr, key="eda_corr_features")
        if corr_features:
            render_chart(correlation_heatmap(routes, corr_features), "eda_corr")
    else:
        st.info("No numeric route features are available for this selection.")

    hourly = data.hourly
    if not hourly.empty and filters.get("city", "All cities").casefold() != "all cities" and "city" in hourly:
        hourly = hourly.loc[hourly["city"].astype("string").str.casefold().eq(filters["city"].casefold())]
    if not hourly.empty:
        st.subheader("Scheduled service by hour")
        st.caption("Values are scheduled trips from the existing route-hour feature files. GTFS service hours may exceed 24:00.")
        render_chart(hourly_service(hourly), "eda_hourly")
    if not data.stop_locations.empty:
        st.subheader("Stop coordinate coverage")
        st.caption("Point coordinates from existing stop-usage files only; this is not a route shape or a complete all-city coverage map.")
        render_chart(stop_coordinates(data.stop_locations, filters.get("city")), "eda_stop_locations")


def page_routes(data: DashboardData, filters: dict) -> None:
    page_header("Route analysis", "Compare available service characteristics and rank routes by a selected schedule feature.")
    show_motion(data.root, "departures_board", filters.get("animation_enabled", True), "Scheduled service board")
    routes = _filtered_routes(data, filters)
    if routes.empty:
        st.info("No route rows match the current filters.")
        return
    actual_badge()
    options = _route_options(routes)
    left, right = st.columns(2)
    route_a = left.selectbox("Route A", options, key="route_compare_a") if options else ""
    route_b = right.selectbox("Route B", options, index=min(1, len(options) - 1), key="route_compare_b") if options else ""
    _route_detail_card(_lookup_option(routes, route_a), "Route A")
    _route_detail_card(_lookup_option(routes, route_b), "Route B")
    numeric_options = numeric_features(routes)
    if numeric_options and route_a and route_b:
        compare_feature = st.selectbox("Compare one shared feature", numeric_options, key="route_pair_feature")
        pair_rows = []
        for label, selected_option in (("Route A", route_a), ("Route B", route_b)):
            row = _lookup_option(routes, selected_option)
            if row is not None:
                value = pd.to_numeric(pd.Series([row.get(compare_feature)]), errors="coerce").iloc[0]
                pair_rows.append({"Selection": label, "Route": selected_option, "Value": value})
        if pair_rows:
            import plotly.express as px
            render_chart(theme_figure(px.bar(pd.DataFrame(pair_rows), x="Selection", y="Value", color="Selection", title=f"Route comparison · {compare_feature}", color_discrete_sequence=PALETTE["cluster"])), "route_pair_comparison")
    st.divider()
    features = numeric_features(routes)
    if features:
        default_metric = "n_trips" if "n_trips" in features else features[0]
        metric = st.selectbox("Ranking feature", features, index=features.index(default_metric), key="route_rank_metric")
        rank_tabs = st.tabs(["Highest values", "Lowest values"])
        with rank_tabs[0]:
            render_chart(ranked_routes(routes, metric, False), "route_top")
            render_table(top_routes(routes, metric, 20, False), key="route_top_table")
        with rank_tabs[1]:
            render_chart(ranked_routes(routes, metric, True), "route_low")
            render_table(top_routes(routes, metric, 20, True), key="route_low_table")
    _download_route_table(routes, "download_route_analysis")


def page_clustering(data: DashboardData, filters: dict) -> None:
    page_header("Clustering results", "Explore the saved Module 5 and Module 6 assignments. Groups are descriptive, not route-quality ratings.")
    assignments = filter_routes(data.assignments, filters.get("city"), filters.get("query", ""))
    network = filter_routes(data.network, filters.get("city"), filters.get("query", ""))
    if assignments.empty:
        st.warning("Saved clustering assignments are not available for this selection.")
        return
    kmeans_tab, dbscan_tab, compare_tab = st.tabs(["K-Means", "DBSCAN", "Compare / PCA"])
    if "kmeans_cluster" in assignments:
        kcounts = cluster_counts(assignments, "kmeans_cluster")
    else:
        kcounts = pd.DataFrame()
    if "dbscan_cluster" in assignments:
        dcounts = cluster_counts(assignments, "dbscan_cluster")
    else:
        dcounts = pd.DataFrame()
    with kmeans_tab:
        if kcounts.empty:
            st.warning("K-Means assignments were not found in the saved output.")
        else:
            st.caption("Saved K-Means result · selected K and preprocessing are read from the Module 5 artifacts.")
            metric_cards([("Routes assigned", f"{int(kcounts['routes'].sum()):,}", None), ("Groups", f"{kcounts['cluster'].nunique():,}", None)])
            with st.expander("Saved parameters and evaluation metrics"):
                st.json(data.model_metadata.get("model_index", {}))
                if not data.kmeans_metrics.empty:
                    st.subheader("K-Means evaluation")
                    render_table(data.kmeans_metrics, height=260, key="kmeans_saved_metrics")
            render_chart(cluster_donut(kcounts, "K-Means route share"), "kmeans_donut")
            render_table(kcounts, key="kmeans_counts")
            profile_features = [name for name in ("n_trips", "median_headway_min", "length_km", "median_trip_duration_min", "n_unique_stops") if name in network]
            if profile_features:
                feature = st.selectbox("Profile feature", profile_features, key="kmeans_profile_feature")
                profile = cluster_profile(network, "kmeans_cluster", profile_features)
                render_chart(cluster_profile_chart(profile, "kmeans_cluster", feature), "kmeans_profile")
            render_table(assignments[[column for column in ("city", "route_id", "route_name", "kmeans_cluster", "kmeans_distance_to_centroid") if column in assignments]].head(500), key="kmeans_assignments")
    with dbscan_tab:
        if dcounts.empty:
            st.warning("DBSCAN assignments were not found in the saved output.")
        else:
            noise = int(assignments.get("dbscan_is_noise", pd.Series(False, index=assignments.index)).fillna(False).astype(bool).sum())
            share = noise / len(assignments) if len(assignments) else 0
            metric_cards([("Routes assigned", f"{len(assignments):,}", None), ("Groups including noise", f"{dcounts['cluster'].nunique():,}", None), ("Noise / unclustered", f"{noise:,}", f"{share:.1%}"), ("DBSCAN clusters", f"{int((dcounts['cluster'] != 'Noise / Unclustered').sum()):,}", None)])
            with st.expander("Saved parameters and evaluation metrics"):
                st.json(data.model_metadata.get("dbscan", {}))
                if not data.dbscan_metrics.empty:
                    st.subheader("DBSCAN evaluation")
                    render_table(data.dbscan_metrics, height=260, key="dbscan_saved_metrics")
            render_chart(cluster_donut(dcounts, "DBSCAN route share"), "dbscan_donut")
            st.caption("Noise is a density-based assignment, not evidence that a route is inefficient.")
            render_table(dcounts, key="dbscan_counts")
            render_table(assignments[[column for column in ("city", "route_id", "route_name", "dbscan_cluster", "dbscan_is_noise", "dbscan_nearest_core_distance") if column in assignments]].head(500), key="dbscan_assignments")
    with compare_tab:
        charts = []
        if not kcounts.empty:
            charts.append(kcounts.assign(algorithm="K-Means"))
        if not dcounts.empty:
            charts.append(dcounts.assign(algorithm="DBSCAN"))
        if charts:
            comparison = pd.concat(charts, ignore_index=True)
            render_chart(cluster_bar_comparison(comparison), "cluster_compare")
        if not data.prepared.empty:
            with st.spinner("Computing a display-only PCA projection from saved Module 4 features…"):
                coords = pca_coordinates(data.prepared, data.assignments)
            color = st.selectbox("PCA color", [name for name in ("kmeans_cluster", "dbscan_cluster") if name in coords], key="pca_color") if not coords.empty else ""
            if color:
                if filters.get("city", "All cities").casefold() != "all cities":
                    coords = coords.loc[coords["city"].astype("string").str.casefold().eq(filters["city"].casefold())]
                render_chart(pca_scatter(coords, color), "cluster_pca")
                st.caption("PCA is recomputed only to display a 2D projection. It is not a trained model or the input to saved cluster assignments.")
        download_csv(assignments, "Download assignments", "routeranker_cluster_assignments.csv", "download_cluster_assignments")


def page_predictions(data: DashboardData, filters: dict) -> None:
    page_header("Machine-learning predictions", "Supervised route-category predictions appear only when a trained model and verified preprocessing metadata exist.")
    status = classifier_status(data.root, data.classification_status)
    render_table(status, height=210, key="classifier_status")
    unavailable = status["status"].astype("string").str.contains("NOT_FOUND|NOT_EVALUATED|NOT_AVAILABLE|REQUIRES_VALIDATION", case=False, regex=True).all() if not status.empty else True
    if unavailable:
        st.warning("No usable Random Forest or XGBoost classifier is supplied with this project. The data has no ground-truth route-category or passenger-demand labels, so this page does not show fabricated predictions, confidence scores or accuracy.")
    routes = filter_routes(data.network, filters.get("city"), filters.get("query", ""))
    options = _route_options(routes)
    if options:
        option = st.selectbox("Inspect a saved route record", options, key="prediction_route")
        row = _lookup_option(routes, option)
        if row is not None:
            st.markdown("#### Available unsupervised output")
            st.caption("These are saved cluster assignments, not predicted service labels.")
            fields = [name for name in ("city", "route_id", "route_name", "kmeans_cluster", "kmeans_distance_to_centroid", "dbscan_cluster", "dbscan_is_noise", "dbscan_nearest_core_distance") if name in row.index]
            st.json({name: (None if pd.isna(row[name]) else row[name].item() if hasattr(row[name], "item") else row[name]) for name in fields})
            if "city" in row and "route_id" in row:
                features = prepared_features_for_route(data.prepared, str(row["city"]), str(row["route_id"]))
                if not features.empty:
                    with st.expander("Saved Module 4 transformed features"):
                        render_table(features, key="selected_prepared_features")
    else:
        st.info("No route record matches the selected filters.")
    download_csv(routes[[column for column in ("city", "route_id", "route_name", "kmeans_cluster", "dbscan_cluster", "dbscan_is_noise") if column in routes]], "Download saved cluster outputs", "routeranker_saved_cluster_outputs.csv", "download_saved_cluster_outputs")


def page_optimization(data: DashboardData, filters: dict) -> None:
    page_header("Route optimization review", "Inspect the Module 6 proposals and sensitivity scenario. All changes are proposed or simulated, not validated service improvements.")
    show_motion(data.root, "moving_lines", filters.get("animation_enabled", True), "Proposed route review")
    tabs = st.tabs(["Merge review", "Split review", "Frequency scenario", "All suggestions"])
    with tabs[0]:
        frame = filter_candidates(data.merge_candidates, filters.get("city"), query=filters.get("query", ""))
        st.caption("Shared-stop overlap identifies pairs for planner review. The aggregate fields do not verify that coverage or capacity would be preserved.")
        metric_cards([("Pairs in view", f"{len(frame):,}", None)])
        render_table(frame.head(500), key="merge_review")
        download_csv(frame, "Download merge-review candidates", "routeranker_merge_review.csv", "download_merge_review")
    with tabs[1]:
        frame = filter_candidates(data.split_candidates, filters.get("city"), query=filters.get("query", ""))
        st.caption("Candidates are flagged by the saved length/duration screening rules. No split geometry or transfer connections are supplied.")
        metric_cards([("Routes in view", f"{len(frame):,}", None)])
        render_table(frame.head(500), key="split_review")
        download_csv(frame, "Download split-review candidates", "routeranker_split_review.csv", "download_split_review")
    with tabs[2]:
        st.markdown("<span class='rr-status'>Simulated / Proposed</span>", unsafe_allow_html=True)
        sim = filter_routes(data.simulated_network, filters.get("city"), filters.get("query", ""))
        if not sim.empty:
            cols = [column for column in ("city", "route_id", "route_name", "n_trips", "simulated_n_trips", "median_headway_min") if column in sim]
            if "n_trips" in sim and "simulated_n_trips" in sim:
                sim = sim.copy()
                sim["simulated_trip_delta"] = pd.to_numeric(sim["simulated_n_trips"], errors="coerce") - pd.to_numeric(sim["n_trips"], errors="coerce")
                cols.append("simulated_trip_delta")
                only_changed = st.checkbox("Show only routes with a simulated trip change", value=True, key="frequency_only_changed")
                changed_mask = sim["simulated_trip_delta"].fillna(0).ne(0)
                shown = sim.loc[changed_mask] if only_changed else sim
            else:
                shown = sim
            changed_count = int(sim["simulated_trip_delta"].fillna(0).ne(0).sum()) if "simulated_trip_delta" in sim else None
            metric_cards([("Routes in view", f"{len(sim):,}", None), ("Routes changed", f"{changed_count:,}" if changed_count is not None else "Not available", None)])
            render_table(shown[cols].head(500), key="frequency_scenario")
            download_csv(shown[cols], "Download displayed simulated routes", "routeranker_simulated_frequency_routes.csv", "download_frequency_scenario")
        else:
            st.warning("The separate Module 6 simulated network file was not found or has no records for this filter.")
        st.info("The supplied scenario adds scheduled trips to selected routes. It does not estimate ridership, occupancy, operating cost or resulting headway.")
    with tabs[3]:
        suggestions = filter_candidates(data.optimization_suggestions, filters.get("city"), action="All actions", query=filters.get("query", ""))
        if not suggestions.empty and "action_type" in suggestions:
            action = st.selectbox("Action type", ["All actions", *sorted(suggestions["action_type"].dropna().astype(str).unique())], key="optimization_action")
            suggestions = filter_candidates(suggestions, filters.get("city"), action, filters.get("query", ""))
        render_table(suggestions.head(700), key="all_suggestions")
        download_csv(suggestions, "Download suggestions", "routeranker_optimization_suggestions.csv", "download_all_suggestions")


def page_comparison(data: DashboardData, filters: dict) -> None:
    page_header("Current vs optimized results", "Compare saved current-network metrics with the Module 6 frequency sensitivity scenario.")
    st.markdown("<span class='rr-status'>Actual baseline</span> &nbsp; <span class='rr-status'>Simulated / Proposed scenario</span>", unsafe_allow_html=True)
    metrics = comparison_view(data.comparison_metrics)
    if metrics.empty:
        st.warning("Module 6 current-versus-simulated metrics are not available.")
        return
    available = metrics["metric"].dropna().astype(str).tolist()
    if not available:
        st.info("The comparison table has no metric rows.")
        return
    st.caption("These are the saved full-network values from Module 6; the sidebar city filter does not recalculate this scenario summary.")
    selected = st.selectbox("Metric to compare", available, index=available.index("total_scheduled_trips") if "total_scheduled_trips" in available else 0, key="comparison_metric")
    row = metrics.loc[metrics["metric"].eq(selected)].iloc[0]
    unit = str(row.get("unit", ""))
    def format_value(value):
        return "Not available" if pd.isna(value) else f"{value:,.3f}" + (f" {unit}" if unit else "")
    metric_cards([
        ("Current", format_value(row["current_value"]), "Actual"),
        ("Simulated / Proposed", format_value(row["simulated_value"]), "Sensitivity scenario"),
        ("Change", format_value(row["delta"]), None),
        ("Percent change", "Not defined" if pd.isna(row["delta_percent"]) else f"{row['delta_percent']:+.2f}%", None),
    ])
    render_chart(metric_comparison(metrics, selected), "comparison_selected_metric")
    render_table(metrics, height=410, key="comparison_table")
    st.info(stop_coverage_note())
    scenario = str(row.get("scenario", ""))
    if scenario:
        st.caption(f"Scenario definition from saved Module 6 output: {scenario}")


def page_about(data: DashboardData, filters: dict) -> None:
    page_header("About RouteRanker", "Method, source artifacts and limits of the dashboard.")
    st.subheader("Project objective")
    st.write("RouteRanker explores GTFS-derived public-transit schedule features with descriptive analysis, unsupervised route grouping, saved Module 6 inference and simulated planning review.")
    st.subheader("Pipeline and sources")
    mapping = pd.DataFrame([
        {"Project stage": "Module 1 · collection", "Dashboard source": "Root README and metadata; integrated city CSV/XLSX files remain separate", "Use": "Documented city/feed context; not merged into the five-city model dataset"},
        {"Project stage": "Module 2 · feature engineering", "Dashboard source": "Module 6 Submission data/raw/route_features_*.csv and root route-hour/stop-usage files", "Use": "Scheduled route metrics, hourly aggregates and available stop coordinates"},
        {"Project stage": "Module 3 · EDA", "Dashboard source": "module3_eda.ipynb and module3_eda.py", "Use": "Interpretation and chart guidance; charts are regenerated from the saved feature tables"},
        {"Project stage": "Module 4 · preprocessing", "Dashboard source": "data/processed/routes_ml_ready.csv and preprocessing manifest", "Use": "Saved transformed features and split metadata"},
        {"Project stage": "Module 5 · clustering", "Dashboard source": "models/*.npz, models/*.json and results/cluster_assignments.csv", "Use": "Saved K-Means and DBSCAN groups/parameters"},
        {"Project stage": "Module 6 · inference/optimization", "Dashboard source": "Module6_Submission/results/ and data/simulation/", "Use": "Saved route assignments, review candidates, and frequency scenario"},
    ])
    render_table(mapping, height=340, key="about_sources")
    st.subheader("Models and technologies")
    st.write("Saved K-Means and DBSCAN models are descriptive unsupervised models. The supplied project has no trained Random Forest/XGBoost classifier or ground-truth category labels.")
    st.markdown("".join(f"<span class='rr-chip'>{item}</span>" for item in TECHNOLOGIES), unsafe_allow_html=True)
    st.subheader("Limitations")
    for text in [
        "Scheduled trips, stop visits and service span describe the timetable; they are not observed passenger counts, demand, occupancy or crowding.",
        "Cluster labels identify similar feature groups only. They are not quality, efficiency or performance labels.",
        "Route merge/split candidates require stop sequences, transfer paths, service coverage, passenger demand and vehicle-capacity checks that are not supplied here.",
        "The current Module 6 scenario is frequency-only. It is a sensitivity simulation, not a validated recommendation.",
        "Stop coordinates are incomplete across the modeled cities, and route geometries are not available for route-line mapping.",
    ]:
        st.markdown(f"- {text}")
    st.subheader("Team / credits")
    st.caption(TEAM_CREDITS)
    st.caption(f"Project data root: {data.root}")


PAGE_RENDERERS = {
    "Home": page_home,
    "Dataset Overview": page_dataset,
    "Exploratory Data Analysis": page_eda,
    "Route Analysis": page_routes,
    "Clustering Results": page_clustering,
    "Machine Learning Predictions": page_predictions,
    "Route Optimization": page_optimization,
    "Current vs Optimized Results": page_comparison,
    "About / Project Information": page_about,
}
