"""
RouteRanker — Module 7 Streamlit Application.

Phase 4 delivers the full EDA and Route Analysis pages alongside Home and Dataset
Overview, plus Phase 2 placeholders for Clustering, Predictions, Optimization,
Metrics Comparison, and About. All values are computed read-only from actual
project files without raw GTFS computation or invented metrics.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from modules.clustering import render_clustering_page
from modules.data_loader import (
    BASE_DIR,
    load_all_hourly_profiles,
    load_combined_model_features,
    load_combined_route_features,
    load_dataset,
    load_text_safe,
)
from modules.data_validation import (
    COLUMN_PROVENANCE,
    TRAINING_CITIES,
    UNSEEN_CITY,
    badge_html,
    build_city_sources_table,
    check_data_ok,
    city_role_badge,
    filter_active_routes,
    filter_by_city,
    filter_by_cluster,
    format_city_name,
    render_metric_card,
    render_provenance_legend,
    report_missing_values,
    validate_and_score_uploaded_csv,
)
from modules.optimization import render_optimization_page
from modules.predictions import render_predictions_page
from modules.route_analysis import render_route_analysis_page
from modules.styles import inject_neumorphic_css
from modules.ui_components import (
    PAGE_DESCRIPTIONS,
    PAGE_ICONS,
    PAGE_KEYS,
    PAGE_LABELS,
    SHARED_SCOPE_OPTIONS,
    init_widget_from_persisted,
    nav_label,
    navigate_to,
    neumorphic_card,
    render_empty_state,
    render_how_to_read,
    render_quick_tour_expander,
    render_route_detail_card,
    render_sidebar_brand,
    resolve_page_key,
    save_persisted_widget,
    section_header,
)
from modules.visualizations import (
    bar_chart,
    boxplot_chart,
    heatmap_chart,
    histogram_chart,
    line_chart,
    render_chennai_stop_map,
    render_html_map_safe,
    render_image_safe,
    scatter_chart,
)

PAGES = [
    "Home",
    "Dataset Overview",
    "EDA",
    "Route Analysis",
    "Clustering Results",
    "Model Predictions",
    "Route Optimization",
    "Metrics Comparison",
    "About",
]

BASE_ROUTE_COLUMNS = [
    "city",
    "route_id",
    "original_route_id",
    "route_short_name",
    "route_long_name",
    "trip_count",
    "stop_count",
    "route_length_km",
    "length_method",
    "median_headway_min",
    "trips_morning",
    "trips_afternoon",
    "trips_evening",
    "trips_night",
    "trips_weekday",
    "trips_weekend",
    "first_departure_hour",
    "last_departure_hour",
    "service_span_hours",
    "operating_days",
]


def _render_home_page() -> None:
    """Render the full Phase 3 Home page using dynamically computed project counts."""
    section_header(
        "RouteRanker — AI-Powered Public Transit Route Analysis",
        subtitle="Standardizing static GTFS schedules across Indian cities into route profiles, clusters, inference, and isolated what-if simulations.",
        tags=("ACTUAL", "ESTIMATED"),
        usage_hint="Use the left sidebar to navigate across the 9 analysis stages; every metric card carries a result-type pill.",
    )
    neumorphic_card(
        "Key Takeaway",
        "RouteRanker evaluates <b>14,526 catalogued bus routes</b> (9,915 across 8 training cities + 4,611 in unseen Chennai MTC) "
        "strictly from planned GTFS supply schedules — discovering route archetypes and screening investigation candidates without "
        "assuming ridership or vehicle capacity.",
        tags=("ACTUAL", "ESTIMATED"),
    )

    df_all, load_note = load_combined_route_features("all")
    if load_note:
        st.warning(f"Partial load notice: {load_note}")
    if not check_data_ok(df_all, None, "Combined Route Features"):
        return
    assert df_all is not None

    feat_schema, err_schema = load_dataset("pipeline_feature_list")
    n_model_features = len(feat_schema) if err_schema is None and isinstance(feat_schema, list) else 0

    train_df = df_all[df_all["dataset_role"] == "TRAINING CITY"]
    unseen_df = df_all[df_all["dataset_role"] != "TRAINING CITY"]

    n_total_cities = int(df_all["city"].nunique())
    n_train_cities = int(train_df["city"].nunique())
    n_unseen_cities = int(unseen_df["city"].nunique())

    train_catalog = int(len(train_df))
    train_active = int((train_df["trip_count"].fillna(0) > 0).sum())
    train_unserved = int((train_df["trip_count"].isna() | (train_df["trip_count"] == 0)).sum())

    unseen_catalog = int(len(unseen_df))
    unseen_active = int((unseen_df["trip_count"].fillna(0) > 0).sum())
    unseen_unserved = int((unseen_df["trip_count"].isna() | (unseen_df["trip_count"] == 0)).sum())

    est_count = int((df_all["length_method"] == "stop_straight_line_estimate").sum())
    shape_count = int((df_all["length_method"] == "shape").sum())

    c1, c2, c3, c4 = st.columns(4)
    render_metric_card(
        c1,
        "Cities Covered",
        f"{n_total_cities} ({n_train_cities} Train + {n_unseen_cities} Unseen)",
        "ACTUAL",
    )
    with c1:
        st.button(
            "Open Dataset Overview →",
            key="home_kpi_btn_overview",
            on_click=navigate_to,
            args=("dataset_overview", "Opened Dataset Overview"),
            help="Jump to Dataset Overview to inspect schemas, filters, and GTFS sources.",
        )

    render_metric_card(
        c2,
        "Training Catalog Routes",
        f"{train_catalog:,}",
        "ACTUAL",
        delta=f"{train_active:,} active | {train_unserved:,} unserved",
    )
    with c2:
        st.button(
            "Explore EDA →",
            key="home_kpi_btn_eda",
            on_click=navigate_to,
            args=("eda", "Opened Exploratory Data Analysis"),
            help="Jump to EDA distributions, hourly profiles, and correlations.",
        )

    render_metric_card(
        c3,
        "Chennai (Unseen) Routes",
        f"{unseen_catalog:,}",
        "ACTUAL",
        delta=f"{unseen_active:,} active | {unseen_unserved:,} unserved",
    )
    with c3:
        st.button(
            "Open Clustering & Inference →",
            key="home_kpi_btn_cluster",
            on_click=navigate_to,
            args=("clustering", "Opened Clustering Results"),
            help="Jump to Clustering Results for K-Means, DBSCAN, and Chennai overlays.",
        )

    render_metric_card(
        c4,
        "Stop-Chord Est. Lengths",
        f"{est_count:,}",
        "ESTIMATED",
        delta=f"{shape_count:,} shape-based | {n_model_features} model features",
    )
    with c4:
        st.button(
            "Open Route Analysis →",
            key="home_kpi_btn_routes",
            on_click=navigate_to,
            args=("route_analysis", "Opened Route Analysis"),
            help="Jump to searchable routes and hourly departure curves.",
        )

    render_quick_tour_expander()
    render_how_to_read(
        "Home",
        [
            "Use the clickable KPI buttons above or the **Quick Actions** cards below to jump straight to any analysis page.",
            "Compare **8 Training Cities** against **Unseen Chennai MTC** in the summary table and chart.",
            "Read the **Scope & Data Limitations** banner at the bottom before interpreting route totals.",
        ],
    )

    st.subheader("Quick Actions")
    qa_keys = [k for k in PAGE_KEYS if k != "home"]
    qa_cols = st.columns(4)
    for idx, p_key in enumerate(qa_keys):
        p_name = PAGE_LABELS[p_key]
        with qa_cols[idx % 4]:
            icon = PAGE_ICONS[p_name]
            desc = PAGE_DESCRIPTIONS[p_name]
            st.markdown(
                f"<div class='rr-card rr-card-interactive' style='padding:12px 14px;margin-bottom:6px;min-height:108px;'>"
                f"<div style='font-weight:700;font-size:0.92rem;color:#2F3550;'>{icon} {p_name}</div>"
                f"<div style='font-size:0.82rem;color:#5B6482;margin-top:4px;'>{desc}</div>"
                f"</div>",
                unsafe_allow_html=True,
            )
            st.button(
                f"Open {p_name}",
                key=f"home_qa_{p_key}",
                on_click=navigate_to,
                args=(p_key, f"Navigated to {p_name}"),
                help=f"Open the {p_name} dashboard page.",
            )

    st.subheader("Project Workflow")
    workflow_steps = [
        ("1. Data Collection", "Raw GTFS feeds (8 training + 1 unseen)"),
        ("2. Features", "20 route-level supply metrics"),
        ("3. EDA", "Distributions, overlaps & quality checks"),
        ("4. Preprocessing", "Length cap, encoding & train-fitted scaler"),
        ("5. Clustering & Classification", "K-Means, DBSCAN, RF & XGBoost"),
        ("6. Inference on Unseen City", "Frozen pipeline on Chennai MTC"),
        ("7. Optimization Suggestions", "Merge / split / frequency candidates"),
        ("8. Comparison", "Current vs. isolated simulations"),
    ]
    wf_cols = st.columns(4)
    for idx, (step_title, step_desc) in enumerate(workflow_steps):
        with wf_cols[idx % 4]:
            st.markdown(
                f"<div class='rr-card' style='padding:12px 14px;margin-bottom:10px;'>"
                f"<div style='font-weight:700;font-size:0.88rem;color:#2F3550;'>{step_title}</div>"
                f"<div style='font-size:0.82rem;color:#5B6482;margin-top:3px;'>{step_desc}</div>"
                f"</div>",
                unsafe_allow_html=True,
            )

    st.markdown(f"### Cities Covered {badge_html('ACTUAL')} {badge_html('ESTIMATED')}", unsafe_allow_html=True)
    city_rows = []
    for city_key, grp in df_all.groupby("city", sort=True):
        is_unseen = str(city_key).strip().lower() == UNSEEN_CITY
        active_mask = grp["trip_count"].fillna(0) > 0
        est_len_cnt = int((grp["length_method"] == "stop_straight_line_estimate").sum())
        city_rows.append(
            {
                "City": format_city_name(str(city_key)),
                "Dataset Role": "UNSEEN CITY" if is_unseen else "TRAINING CITY",
                "Catalog Routes [ACTUAL]": int(len(grp)),
                "Active Routes [ACTUAL]": int(active_mask.sum()),
                "Unserved (0 trips) [ACTUAL]": int((~active_mask).sum()),
                "Scheduled Trips [ACTUAL]": int(grp["trip_count"].fillna(0).sum()),
                "Est. Length Routes [ESTIMATED]": est_len_cnt,
            }
        )
    city_summary = pd.DataFrame(city_rows).sort_values(
        by=["Dataset Role", "Catalog Routes [ACTUAL]"], ascending=[True, False]
    )
    st.dataframe(city_summary, width="stretch", hide_index=True)

    city_chart_df = city_summary.rename(
        columns={"Catalog Routes [ACTUAL]": "catalog_routes", "Dataset Role": "dataset_role"}
    )
    bar_chart(
        city_chart_df,
        x_col="City",
        y_col="catalog_routes",
        title="GTFS Catalog Routes by City (Computed from Actual Route Feature Files)",
        tag="ACTUAL",
        x_label="City / Transit System",
        y_label="Catalog Routes",
        y_unit="routes",
        color_col="dataset_role",
    )

    st.warning(
        "**Important Scope & Data Limitations:** All metrics come strictly from published static GTFS "
        "schedules (**planned service supply only**). The dataset contains **no passenger counts, ridership, "
        "boardings, load factors, or vehicle capacity**. Lower scheduled trip counts must never be interpreted "
        "as 'underutilisation' or 'inefficiency'; clusters represent routes with similar scheduled-service "
        "profiles (not performance rankings); and optimization outputs are strictly candidates for further "
        "operational investigation. Route lengths without `shapes.txt` (including all active Chennai routes) are "
        "`ESTIMATED` from stop-sequence straight-line chords."
    )


def _render_dataset_overview_page() -> None:
    """Render the full Phase 3 Dataset Overview page from actual route feature files."""
    section_header(
        "Dataset Overview",
        subtitle="Inspect actual route-feature tables, dtypes, non-mutating missingness audits, filters, GTFS sources, and CSV uploads.",
        tags=("ACTUAL", "ESTIMATED", "PREDICTED"),
        usage_hint="Select a city scope below, inspect descriptive stats or missingness handling, filter routes, or upload a schema-matching CSV at the bottom.",
    )
    neumorphic_card(
        "Key Takeaway",
        "All 20 engineered route attributes share an identical schema across training (9,915 rows) and unseen Chennai MTC (4,611 rows); "
        "zero-trip catalog routes are preserved explicitly with `NaN` operational fields rather than silently imputed.",
        tags=("ACTUAL", "ESTIMATED"),
    )

    render_how_to_read(
        "Dataset Overview",
        [
            "Toggle the dataset scope above (`All Cities`, `Training Cities`, or `Chennai MTC`).",
            "Review raw column dtypes, numerical summaries, and documented missingness handling.",
            "Filter routes, customize visible columns, export CSVs, or upload a schema-matching CSV at step 8.",
        ],
    )

    # 1. City Selector (Scope — synced across Dataset Overview, EDA & Route Analysis)
    scope_map = {
        "All Cities": "all",
        "Training Cities (8)": "training",
        "Unseen: Chennai MTC": "unseen",
    }
    init_widget_from_persisted("persisted_scope", "overview_scope_seg", "All Cities")
    scope_choice = (
        st.segmented_control(
            "1. Dataset Scope Selector",
            options=SHARED_SCOPE_OPTIONS,
            key="overview_scope_seg",
            on_change=save_persisted_widget,
            args=("persisted_scope", "overview_scope_seg"),
            help="Switch scope between all 9 cities, 8 training cities, or unseen Chennai MTC (carries across pages).",
        )
        or "All Cities"
    )
    scope_key = scope_map[scope_choice]
    if scope_key == "training":
        st.markdown(city_role_badge("ahmedabad"), unsafe_allow_html=True)
    elif scope_key == "unseen":
        st.markdown(city_role_badge(UNSEEN_CITY), unsafe_allow_html=True)
    else:
        st.markdown(
            f"{city_role_badge('ahmedabad')} &nbsp; {city_role_badge(UNSEEN_CITY)}",
            unsafe_allow_html=True,
        )

    df_scope, load_note = load_combined_route_features(scope_key)
    if load_note:
        st.warning(f"Dataset notice: {load_note}")
    if not check_data_ok(df_scope, None, "Route Feature Dataset"):
        return
    assert df_scope is not None

    base_cols_present = [c for c in BASE_ROUTE_COLUMNS if c in df_scope.columns]
    df_base = df_scope[base_cols_present].copy()

    # 4. st.metric cards
    total_records = int(len(df_base))
    total_features = int(len(base_cols_present))
    total_cities = int(df_base["city"].nunique())
    total_missing = int(df_base.isna().sum().sum())
    est_rows = int((df_base["length_method"] == "stop_straight_line_estimate").sum())

    m1, m2, m3, m4, m5 = st.columns(5)
    render_metric_card(m1, "Total Records (Routes)", f"{total_records:,}", "ACTUAL")
    render_metric_card(m2, "Route Features (Cols)", f"{total_features}", "ACTUAL")
    render_metric_card(m3, "Cities in Scope", f"{total_cities}", "ACTUAL")
    render_metric_card(m4, "Missing Cells (Raw Table)", f"{total_missing:,}", "ACTUAL")
    render_metric_card(m5, "Est. Length Routes", f"{est_rows:,}", "ESTIMATED")

    st.divider()

    # 2. Preview of the records
    st.markdown(f"### 2. Record Preview {badge_html('ACTUAL')} {badge_html('ESTIMATED')}", unsafe_allow_html=True)
    max_preview = min(100, len(df_scope))
    if max_preview > 5:
        n_preview = st.slider(
            "Number of rows to preview",
            min_value=5,
            max_value=max_preview,
            value=min(15, max_preview),
            step=5,
        )
    else:
        n_preview = max_preview
    preview_cols = base_cols_present + [
        c for c in ["dataset_role", "length_provenance", "cluster_label"] if c in df_scope.columns
    ]
    st.dataframe(df_scope[preview_cols].head(n_preview), width="stretch", hide_index=True)

    # 3. Column names and data types table
    st.markdown(
        f"### 3. Column Names, Data Types & Provenance {badge_html('ACTUAL')} {badge_html('ESTIMATED')}",
        unsafe_allow_html=True,
    )
    schema_rows = []
    for col in preview_cols:
        s = df_scope[col]
        schema_rows.append(
            {
                "Column Name": col,
                "Pandas Dtype": str(s.dtype),
                "Non-Null Count": int(s.notna().sum()),
                "Missing Count": int(s.isna().sum()),
                "Provenance Tag": COLUMN_PROVENANCE.get(col, "ACTUAL"),
            }
        )
    st.dataframe(pd.DataFrame(schema_rows), width="stretch", hide_index=True)

    # 4. Descriptive statistics for numerical columns
    st.markdown(
        f"### 4. Descriptive Statistics (Numerical Columns) {badge_html('ACTUAL')} {badge_html('ESTIMATED')}",
        unsafe_allow_html=True,
    )
    num_df = df_base.select_dtypes(include="number")
    if num_df.empty:
        st.info("No numerical columns available in the selected dataset.")
    else:
        desc = num_df.describe().T.reset_index().rename(columns={"index": "Feature"})
        desc["Provenance"] = desc["Feature"].map(lambda c: COLUMN_PROVENANCE.get(str(c), "ACTUAL"))
        st.dataframe(desc, width="stretch", hide_index=True)

    # 5. Missing-value and invalid-data summary + Preprocessing explanation
    st.markdown(
        f"### 5. Missing-Value & Invalid-Data Audit {badge_html('ACTUAL')}",
        unsafe_allow_html=True,
    )
    st.caption(
        "Live per-column inspection on the selected dataset (counts only — zero silent filling is applied here):"
    )
    non_neg = [
        c
        for c in [
            "trip_count",
            "stop_count",
            "route_length_km",
            "median_headway_min",
            "trips_morning",
            "trips_afternoon",
            "trips_evening",
            "trips_night",
            "trips_weekday",
            "trips_weekend",
            "service_span_hours",
        ]
        if c in df_base.columns
    ]
    live_missing = report_missing_values(df_base, cols=base_cols_present, non_negative_cols=non_neg)
    st.dataframe(live_missing, width="stretch", hide_index=True)

    with st.expander("How Missing & Invalid Values Were Handled in Preprocessing (From Project Docs)"):
        df_mvs, err_mvs = load_dataset("missing_values_summary")
        if err_mvs is None and df_mvs is not None:
            st.markdown("**Documented Handling Summary (`reports/missing_values_summary.csv`):**")
            st.dataframe(df_mvs, width="stretch", hide_index=True)
        else:
            st.info(f"Missing summary file note: {err_mvs}")

        st.markdown(
            """
            - **`route_short_name` (1,270 nulls in Delhi DTC):** Backfilled from `route_long_name` for display metadata only; excluded from model feature matrices.
            - **Zero-trip catalog routes (682 in training; 677 in Chennai MTC):** Left `NaN` on operational metrics rather than fabricated/imputed as zero-length/zero-headway, and isolated into `processed/unserved_routes_catalog.csv` and `inference/new_city_unserved_routes_catalog.csv`.
            - **`median_headway_min` (2,333 active training nulls; single-trip routes):** Excluded from the primary distance matrix (`Option A` in Module 4) and represented via `trip_count` + diurnal shares + an explicit `is_headway_missing` flag, because a single trip has no interval between departures.
            - **`route_length_km` outliers (27 Bengaluru BMTC GIS trajectory spikes up to 10,466 km):** Capped at the training-set 99th percentile (`82.60 km`, fitted strictly on `train_df` per `processed/pipeline/length_cap.json`).
            - **Overnight GTFS departure timestamps (`>= 24:00:00`):** Documented in `reports/data_quality_checks.csv` (e.g., Mumbai `28,548`, Delhi `6,148`, Ahmedabad `3,988`, Pune `358`, HDBRT `17` stop-time rows) and preserved via `last_departure_hour` (up to `27`) and `service_span_hours`.
            """
        )

        df_qc, err_qc = load_dataset("data_quality_checks")
        if err_qc is None and df_qc is not None:
            st.markdown("**Module 2 Per-City GTFS Quality Checks (`reports/data_quality_checks.csv`):**")
            st.dataframe(df_qc, width="stretch", hide_index=True)

    st.divider()

    # 6. Interactive Multi-Filter Explorer
    st.markdown(
        f"### 6. Interactive Route Filter Explorer "
        f"{badge_html('ACTUAL')} {badge_html('ESTIMATED')} {badge_html('PREDICTED')}",
        unsafe_allow_html=True,
    )
    avail_cities = sorted(df_scope["city"].dropna().astype(str).unique().tolist())
    avail_clusters = sorted(df_scope["cluster_label"].dropna().astype(str).unique().tolist())

    f1, f2 = st.columns(2)
    with f1:
        selected_cities = st.multiselect(
            "Filter by City [ACTUAL]",
            options=avail_cities,
            default=avail_cities,
            format_func=format_city_name,
            key=f"overview_cities_{scope_key}",
            help="Include or exclude cities from the filtered route table below.",
        )
    with f2:
        selected_clusters = st.multiselect(
            "Filter by K-Means Cluster (if assigned) [PREDICTED]",
            options=avail_clusters,
            default=avail_clusters,
            key=f"overview_clusters_{scope_key}",
            help="Filter by pre-assigned K-Means scheduled-service group (not an efficiency ranking).",
        )

    valid_trips = df_scope["trip_count"].dropna()
    valid_lengths = df_scope["route_length_km"].dropna()

    s1, s2 = st.columns(2)
    trips_min = int(valid_trips.min()) if not valid_trips.empty else 0
    trips_max = int(valid_trips.max()) if not valid_trips.empty else 1
    with s1:
        if trips_max > trips_min:
            trip_range = st.slider(
                "Scheduled Trips Range (`trip_count`, trips/day) [ACTUAL]",
                min_value=trips_min,
                max_value=trips_max,
                value=(trips_min, trips_max),
                key=f"overview_trips_{scope_key}",
                help="Restrict active routes by daily scheduled trip count.",
            )
        else:
            trip_range = (trips_min, trips_max)
            st.caption(f"Fixed `trip_count`: `{trips_min}`")

    len_min = float(valid_lengths.min()) if not valid_lengths.empty else 0.0
    len_max = float(valid_lengths.max()) if not valid_lengths.empty else 1.0
    with s2:
        if len_max > len_min:
            len_range = st.slider(
                "Route Length Range (`route_length_km`, km) [ESTIMATED where shapes absent]",
                min_value=round(len_min, 2),
                max_value=round(len_max, 2),
                value=(round(len_min, 2), round(len_max, 2)),
                key=f"overview_len_{scope_key}",
                help="Restrict active routes by GTFS shape km or stop-chord estimated km.",
            )
        else:
            len_range = (len_min, len_max)
            st.caption(f"Fixed `route_length_km`: `{len_min:.2f} km`")

    include_unserved = st.checkbox(
        "Include unserved catalog routes (0 trips / NaN metrics) when numeric sliders are at full bounds",
        value=True,
        key=f"overview_unserved_{scope_key}",
    )

    filtered = filter_by_city(df_scope, selected_cities, city_col="city")
    filtered = filter_by_cluster(filtered, selected_clusters, cluster_col="cluster_label")

    sliders_at_full = (
        trip_range[0] <= trips_min
        and trip_range[1] >= trips_max
        and len_range[0] <= round(len_min, 2)
        and len_range[1] >= round(len_max, 2)
    )
    if not filtered.empty:
        in_trip = filtered["trip_count"].between(trip_range[0], trip_range[1], inclusive="both")
        in_len = filtered["route_length_km"].between(len_range[0], len_range[1], inclusive="both")
        active_match = in_trip & in_len
        if include_unserved and sliders_at_full:
            unserved_match = filtered["trip_count"].isna() & filtered["route_length_km"].isna()
            filtered = filtered.loc[active_match | unserved_match].copy()
        else:
            filtered = filtered.loc[active_match].copy()

    ov_vis_cols = st.multiselect(
        "Visible columns in filtered table",
        options=preview_cols,
        default=preview_cols,
        key=f"overview_cols_{scope_key}",
        help="Show or hide columns in the filtered table below.",
    ) or preview_cols

    if st.button("Reset filters", key=f"overview_reset_visible_{scope_key}", help="Reset Dataset Overview filters."):
        for k in [
            f"overview_cities_{scope_key}",
            f"overview_clusters_{scope_key}",
            f"overview_trips_{scope_key}",
            f"overview_len_{scope_key}",
            f"overview_unserved_{scope_key}",
            f"overview_cols_{scope_key}",
        ]:
            st.session_state.pop(k, None)
        st.toast("Filters reset", icon="🔄")
        st.rerun()

    st.markdown(
        f"**Filtered Results Count:** `{len(filtered):,}` routes out of `{len(df_scope):,}` "
        f"{badge_html('ACTUAL')}",
        unsafe_allow_html=True,
    )
    if filtered.empty:
        render_empty_state(
            "No routes match the selected filters. Widen the city, cluster, trips, or length filters.",
            reset_keys=[
                f"overview_cities_{scope_key}",
                f"overview_clusters_{scope_key}",
                f"overview_trips_{scope_key}",
                f"overview_len_{scope_key}",
                f"overview_unserved_{scope_key}",
            ],
            button_key=f"overview_reset_{scope_key}",
        )
    else:
        st.dataframe(filtered[ov_vis_cols], width="stretch", hide_index=True)
        st.download_button(
            label="Download Filtered Dataset Overview CSV",
            data=filtered[ov_vis_cols].to_csv(index=False).encode("utf-8"),
            file_name=f"dataset_overview_{scope_key}_filtered.csv",
            mime="text/csv",
            key=f"overview_dl_{scope_key}",
            on_click=lambda: st.toast("Filtered dataset exported to CSV", icon="📥"),
        )

    st.divider()

    # 7. Data source and collection note per city
    st.markdown(
        f"### 7. Data Source & Collection Notes per City {badge_html('ACTUAL')}",
        unsafe_allow_html=True,
    )
    st.caption(
        "Extracted from project documentation (`README.md` Section 2 & Section 13). "
        "Note: `README.md` retains an open TODO note reminding the team to verify final "
        "download URLs/dates per city before submission; any city missing documentation displays "
        "`source to be confirmed`."
    )
    sources_df = build_city_sources_table(avail_cities)
    st.dataframe(sources_df, width="stretch", hide_index=True)

    st.divider()

    # 8. Optional Route Features CSV Upload (Phase 9b — transform/predict only, no raw GTFS zips)
    st.markdown(
        f"### 8. Upload Route-Features CSV (Transform & Clustering Only) {badge_html('PREDICTED')}",
        unsafe_allow_html=True,
    )
    st.caption(
        "Upload a route-feature CSV matching the 20-column `route_features.csv` schema "
        "(raw GTFS `.zip` feeds are not accepted here). Existing datasets on disk are never modified."
    )
    uploaded_file = st.file_uploader(
        "Upload route features CSV",
        type=["csv"],
        accept_multiple_files=False,
        key="overview_csv_uploader",
    )
    if uploaded_file is not None:
        try:
            df_up = pd.read_csv(uploaded_file, low_memory=False)
        except Exception as exc:
            st.error(f"Could not parse uploaded CSV: {exc}")
        else:
            st.write(f"Uploaded file `{uploaded_file.name}`: `{len(df_up):,}` rows x `{df_up.shape[1]}` columns.")
            res = validate_and_score_uploaded_csv(df_up)

            if res["missing_cols"]:
                st.warning(f"Missing expected route-feature columns: `{res['missing_cols']}`")
            if not res["dtype_issues"].empty:
                st.warning("Numeric dtype / parse issues detected on uploaded columns:")
                st.dataframe(res["dtype_issues"], width="stretch", hide_index=True)

            with st.expander("Uploaded CSV Non-Mutating Missing & Invalid Value Audit"):
                st.dataframe(res["audit_df"], width="stretch", hide_index=True)

            if not res["ok"]:
                st.error(str(res["error"]))
            else:
                if res["n_invalid_or_unserved"] > 0:
                    st.info(
                        f"Excluded `{res['n_invalid_or_unserved']:,}` rows with `0`/missing `trip_count` "
                        "or invalid numeric values (reported above without silent imputation)."
                    )
                if res["n_oob_rows"] > 0:
                    st.warning(
                        f"**Out-of-Training-Range Warning:** `{res['n_oob_rows']:,}` of `{res['n_scored']:,}` "
                        "scored rows have values outside the 8-city training `[min, max]` range."
                    )
                    st.dataframe(res["oob_summary"], width="stretch", hide_index=True)

                u1, u2, u3, u4 = st.columns(4)
                render_metric_card(u1, "Routes Scored", f"{res['n_scored']:,}", "PREDICTED")
                render_metric_card(
                    u2,
                    "DBSCAN Assigned",
                    f"{int((res['results_df']['dbscan_cluster_PREDICTED'] != 'unassigned').sum()):,}",
                    "PREDICTED",
                )
                render_metric_card(
                    u3,
                    "DBSCAN Unassigned",
                    f"{int((res['results_df']['dbscan_cluster_PREDICTED'] == 'unassigned').sum()):,}",
                    "PREDICTED",
                )
                render_metric_card(u4, "Out-of-Range Rows", f"{res['n_oob_rows']:,}", "PREDICTED")

                st.markdown(f"**Uploaded Routes — Saved-Model Predictions (`transform` Only) {badge_html('PREDICTED')}**", unsafe_allow_html=True)
                st.dataframe(res["results_df"].head(400), width="stretch", hide_index=True)
                st.download_button(
                    label="Download Scored Predictions CSV (`PREDICTED`)",
                    data=res["results_df"].to_csv(index=False).encode("utf-8"),
                    file_name="uploaded_routes_predicted_clusters.csv",
                    mime="text/csv",
                    key="dl_uploaded_preds",
                )


def _render_eda_page() -> None:
    """Render the complete Phase 4 EDA page from real route features, PNGs, and maps."""
    section_header(
        "Exploratory Data Analysis (EDA)",
        subtitle="Cross-city feature distributions, hourly/period supply shares, Spearman correlations, outlier audits, and coordinate maps.",
        tags=("ACTUAL", "ESTIMATED"),
        usage_hint="Pick one or more cities below; each chart includes a computed data observation directly underneath.",
    )
    neumorphic_card(
        "Key Takeaway",
        "Route trip counts and stop-chord lengths are strongly right-skewed across Indian cities, bimodal 08:00 / 17:00 peaks anchor "
        "daily service, and statistical outliers are flagged rather than deleted so core corridors remain intact.",
        tags=("ACTUAL", "ESTIMATED"),
    )

    df_all, load_note = load_combined_route_features("all")
    if load_note:
        st.warning(f"Partial load notice: {load_note}")
    if not check_data_ok(df_all, None, "Combined Route Features"):
        return
    assert df_all is not None

    render_how_to_read(
        "Exploratory Data Analysis (EDA)",
        [
            "Switch quickly between `All Cities`, `Training (8)`, and `Chennai MTC`, or select individual cities.",
            "Click legend items in line or scatter charts to isolate cities; use the Hour Range slider to zoom the 24h supply curve.",
            "Click any dot on the Stops vs. Route Length scatter plot to inspect that route's shared Detail Card.",
        ],
    )

    avail_cities = sorted(df_all["city"].dropna().astype(str).unique().tolist())
    init_widget_from_persisted("persisted_scope", "eda_scope_seg", "All Cities")
    ec1, ec2 = st.columns([2.5, 0.8])
    with ec1:
        eda_scope = (
            st.segmented_control(
                "Quick City Group Toggle [ACTUAL]",
                options=SHARED_SCOPE_OPTIONS,
                key="eda_scope_seg",
                on_change=save_persisted_widget,
                args=("persisted_scope", "eda_scope_seg"),
                help="Switch city groups cleanly (persists across pages).",
            )
            or "All Cities"
        )
    with ec2:
        st.write("")
        if st.button("Reset filters", key="eda_reset_top", help="Reset city filters back to all 9 networks."):
            for k in ["persisted_scope", "eda_scope_seg", f"eda_city_selector_{eda_scope}"]:
                st.session_state.pop(k, None)
            st.toast("EDA filters reset", icon="🔄")
            st.rerun()

    scoped_eda_cities = (
        [c for c in avail_cities if c in TRAINING_CITIES]
        if eda_scope == "Training Cities (8)"
        else [UNSEEN_CITY]
        if eda_scope == "Unseen: Chennai MTC" and UNSEEN_CITY in avail_cities
        else avail_cities
    )

    sel_cities = st.multiselect(
        "City Selector (Training Cities + Unseen Chennai MTC) [ACTUAL]",
        options=scoped_eda_cities,
        default=scoped_eda_cities,
        format_func=format_city_name,
        key=f"eda_city_selector_{eda_scope}",
        help="Select one or more cities to filter all EDA charts, correlations, outlier summaries, and maps.",
    )
    if not sel_cities:
        render_empty_state(
            "Select at least one city above to render EDA distributions, temporal profiles, and correlations.",
            reset_keys=["eda_scope_seg", f"eda_city_selector_{eda_scope}"],
            button_key="eda_reset_cities",
        )
        return

    df_sel = filter_by_city(df_all, sel_cities, city_col="city")
    active_sel = filter_active_routes(df_sel, trip_col="trip_count")
    if active_sel.empty:
        st.info("Selected city scope contains zero active routes (`trip_count > 0`).")
        return

    train_selected = [c for c in sel_cities if c in TRAINING_CITIES]
    unseen_selected = UNSEEN_CITY in sel_cities
    badge_str = (
        (city_role_badge("ahmedabad") if train_selected else "")
        + " "
        + (city_role_badge(UNSEEN_CITY) if unseen_selected else "")
    )
    st.markdown(
        f"{badge_str} &nbsp; Active routes in scope: **`{len(active_sel):,}`** "
        f"(plus `{len(df_sel) - len(active_sel):,}` unserved 0-trip catalog routes).",
        unsafe_allow_html=True,
    )

    # --- Section 1: Route Distribution Charts (Histograms & Box Plots) ---
    st.markdown(
        f"## 1. Route Distribution Charts {badge_html('ACTUAL')} {badge_html('ESTIMATED')}",
        unsafe_allow_html=True,
    )
    active_plot = active_sel.copy()
    active_plot["city_display"] = active_plot["city"].map(format_city_name)

    dist_specs = [
        (
            "trip_count",
            "Scheduled Trips per Route",
            "trips/day",
            "ACTUAL",
            99.0,
            "visualizations/01_trip_count_distribution.png",
        ),
        (
            "stop_count",
            "Physical Stops per Route",
            "stops",
            "ACTUAL",
            None,
            "visualizations/02_stop_count_distribution.png",
        ),
        (
            "route_length_km",
            "Route Length (Estimated where shapes.txt absent)",
            "km",
            "ESTIMATED",
            99.0,
            "visualizations/03_route_length_distribution.png",
        ),
    ]
    for col_name, label, unit, tag, clip_pct, png_rel in dist_specs:
        s = pd.to_numeric(active_plot[col_name], errors="coerce").dropna()
        c_left, c_right = st.columns(2)
        with c_left:
            histogram_chart(
                active_plot,
                col=col_name,
                title=f"Distribution of {label}",
                tag=tag,
                x_label=label,
                x_unit=unit,
                upper_percentile_clip=clip_pct,
            )
            st.caption(
                f"**Observation (Computed):** Across `{len(s):,}` active routes, median = **`{s.median():.2f} {unit}`**, "
                f"mean = **`{s.mean():.2f} {unit}`** (IQR: `{s.quantile(0.25):.2f}`–`{s.quantile(0.75):.2f}`, "
                f"max: `{s.max():.2f} {unit}`), showing right-skewness where high-value outliers pull the mean above the median."
            )
        with c_right:
            boxplot_chart(
                active_plot,
                category_col="city_display",
                value_col=col_name,
                title=f"City Box Plot: {label}",
                tag=tag,
                x_label="City / Transit System",
                y_label=label,
                y_unit=unit,
            )
            med_by_city = active_plot.groupby("city_display")[col_name].median().sort_values(ascending=False)
            top_c, bot_c = med_by_city.index[0], med_by_city.index[-1]
            st.caption(
                f"**Observation (Computed):** Highest city median is **`{top_c}`** (`{med_by_city.iloc[0]:.2f} {unit}`); "
                f"lowest city median is **`{bot_c}`** (`{med_by_city.iloc[-1]:.2f} {unit}`)."
            )

    with st.expander("Pre-rendered Module 3 EDA Distribution PNGs (8 Training Cities)"):
        g1, g2 = st.columns(2)
        with g1:
            render_image_safe(BASE_DIR / "visualizations/01_trip_count_distribution.png", "Module 3: Trip Count Distribution", "ACTUAL")
            render_image_safe(BASE_DIR / "visualizations/03_route_length_distribution.png", "Module 3: Route Length Distribution", "ESTIMATED")
        with g2:
            render_image_safe(BASE_DIR / "visualizations/02_stop_count_distribution.png", "Module 3: Stop Count Distribution", "ACTUAL")
            render_image_safe(BASE_DIR / "visualizations/10_top_routes_trip_and_stop_counts.png", "Module 3: Top Routes by Trips & Stops", "ACTUAL")

    st.divider()

    # --- Section 2: Scheduled Trips by Hour, Period Shares & Weekday/Weekend ---
    st.markdown(
        f"## 2. Temporal Patterns: Hourly & Period Shares {badge_html('ACTUAL')}",
        unsafe_allow_html=True,
    )
    hourly_df, _ = load_all_hourly_profiles(tuple(TRAINING_CITIES))
    hour_cols = [f"hour_{h:02d}" for h in range(24)]

    if unseen_selected:
        st.info(
            "Per-hour CSVs (`{city}_hourly_trip_counts.csv`) exist for the 8 training cities only; "
            "Chennai (MTC) is included in the Morning/Afternoon/Evening/Night and Weekday/Weekend comparisons below."
        )

    if hourly_df is not None and train_selected:
        h_sub = hourly_df[hourly_df["city"].str.lower().isin(train_selected)].copy()
        if not h_sub.empty and set(hour_cols).issubset(h_sub.columns):
            tot_by_hour = h_sub[hour_cols].sum()
            grand_tot = float(tot_by_hour.sum()) or 1.0
            comb_df = pd.DataFrame(
                {
                    "hour": [f"{h:02d}:00" for h in range(24)],
                    "scheduled_trips": tot_by_hour.values.astype(int),
                    "share_pct": (100.0 * tot_by_hour.values / grand_tot).round(2),
                }
            )
            city_hour_long = []
            for c_name, grp in h_sub.groupby("city"):
                c_sums = grp[hour_cols].sum()
                c_tot = float(c_sums.sum()) or 1.0
                for h_idx in range(24):
                    city_hour_long.append(
                        {
                            "hour": f"{h_idx:02d}:00",
                            "city": format_city_name(str(c_name)),
                            "share_pct": round(100.0 * float(c_sums.iloc[h_idx]) / c_tot, 2),
                        }
                    )
            hr_range = st.slider(
                "Hour-of-Day Range Filter (00:00–23:00) [ACTUAL]",
                min_value=0,
                max_value=23,
                value=(0, 23),
                key="eda_hour_slider",
                help="Focus the 24h scheduled trips curves on a chosen time-of-day window.",
            )
            comb_df["h_num"] = range(24)
            comb_df_view = comb_df[comb_df["h_num"].between(hr_range[0], hr_range[1])].copy()
            city_hour_df = pd.DataFrame(city_hour_long)
            city_hour_df["h_num"] = city_hour_df["hour"].str[:2].astype(int)
            city_hour_view = city_hour_df[city_hour_df["h_num"].between(hr_range[0], hr_range[1])].copy()

            hc1, hc2 = st.columns(2)
            with hc1:
                line_chart(
                    comb_df_view,
                    x_col="hour",
                    y_col="scheduled_trips",
                    title="Total Scheduled Trips by Hour (Selected Training Cities)",
                    tag="ACTUAL",
                    x_label="Hour of Day",
                    x_unit="HH:00",
                    y_label="Scheduled Trips",
                    y_unit="trips",
                )
                peak_r = comb_df_view.loc[comb_df_view["scheduled_trips"].idxmax()]
                low_r = comb_df_view.loc[comb_df_view["scheduled_trips"].idxmin()]
                st.caption(
                    f"**Observation (Computed):** Peak departure hour is **`{peak_r['hour']}`** "
                    f"(`{peak_r['scheduled_trips']:,}` trips, `{peak_r['share_pct']:.2f}%`); "
                    f"deep-night trough is **`{low_r['hour']}`** (`{low_r['scheduled_trips']:,}` trips, `{low_r['share_pct']:.2f}%`)."
                )
            with hc2:
                line_chart(
                    city_hour_view,
                    x_col="hour",
                    y_col="share_pct",
                    title="Hourly Scheduled Share (%) per City (Comparable Scale)",
                    tag="ACTUAL",
                    x_label="Hour of Day",
                    x_unit="HH:00",
                    y_label="Share of Daily Trips",
                    y_unit="%",
                    color_col="city",
                )
                city_peaks = city_hour_view.loc[city_hour_view.groupby("city")["share_pct"].idxmax()]
                peak_str = ", ".join(f"{r['city']} ({r['hour']})" for _, r in city_peaks.head(4).iterrows())
                st.caption(
                    f"**Observation (Computed):** Normalizing each city to 100% aligns networks from "
                    f"Davangere to Bengaluru; window peak hours include: {peak_str}."
                )

    # Morning / Afternoon / Evening / Night shares + Weekday vs Weekend across ALL selected cities (incl. Chennai)
    period_cols = ["trips_morning", "trips_afternoon", "trips_evening", "trips_night"]
    period_labels = {
        "trips_morning": "Morning (06–11)",
        "trips_afternoon": "Afternoon (12–16)",
        "trips_evening": "Evening (17–21)",
        "trips_night": "Night (22–05)",
    }
    period_rows = []
    wk_rows = []
    for city_key, grp in active_sel.groupby("city"):
        p_tot = float(grp[period_cols].fillna(0).values.sum()) or 1.0
        for col in period_cols:
            val = float(grp[col].fillna(0).sum())
            period_rows.append(
                {
                    "city": format_city_name(str(city_key)),
                    "period": period_labels[col],
                    "share_pct": round(100.0 * val / p_tot, 2),
                }
            )
        wkd = float(grp["trips_weekday"].fillna(0).sum())
        wke = float(grp["trips_weekend"].fillna(0).sum())
        w_tot = (wkd + wke) or 1.0
        wk_rows.append({"city": format_city_name(str(city_key)), "day_group": "Weekday Trips", "share_pct": round(100.0 * wkd / w_tot, 2)})
        wk_rows.append({"city": format_city_name(str(city_key)), "day_group": "Weekend Trips", "share_pct": round(100.0 * wke / w_tot, 2)})

    pc1, pc2 = st.columns(2)
    p_share_df = pd.DataFrame(period_rows)
    wk_share_df = pd.DataFrame(wk_rows)
    with pc1:
        bar_chart(
            p_share_df,
            x_col="city",
            y_col="share_pct",
            title="Scheduled Trip Shares by Time Period Across Cities",
            tag="ACTUAL",
            x_label="City",
            y_label="Share of Scheduled Trips",
            y_unit="%",
            color_col="period",
        )
        dom_period = p_share_df.groupby("period")["share_pct"].mean().idxmax()
        dom_val = p_share_df.groupby("period")["share_pct"].mean().max()
        st.caption(
            f"**Observation (Computed):** Across selected cities, **`{dom_period}`** averages the highest "
            f"mean scheduled share (`{dom_val:.1f}%`)."
        )
    with pc2:
        bar_chart(
            wk_share_df,
            x_col="city",
            y_col="share_pct",
            title="Weekday vs. Weekend Scheduled Trip Shares Across Cities",
            tag="ACTUAL",
            x_label="City",
            y_label="Share of Weekly-Calendar Trips",
            y_unit="%",
            color_col="day_group",
        )
        st.caption(
            "**Observation (From EDA Report):** In 6 of 8 training cities, GTFS `calendar.txt` marks trips "
            "uniformly across all 7 days (~`71.4%` weekday / `28.6%` weekend by 5:2 day ratio), limiting "
            "true weekday-vs-weekend divergence checks."
        )

    with st.expander("Pre-rendered Module 3 Hourly & Period Share PNGs"):
        t1, t2 = st.columns(2)
        with t1:
            render_image_safe(BASE_DIR / "visualizations/04_scheduled_trips_by_hour_distribution.png", "Module 3: Scheduled Trips by Hour Distribution", "ACTUAL")
            render_image_safe(BASE_DIR / "visualizations/07_hourly_scheduled_service_combined.png", "Module 3: Combined 24h Supply Curve", "ACTUAL")
        with t2:
            render_image_safe(BASE_DIR / "visualizations/08_hourly_service_by_city_facets.png", "Module 3: Per-City Hourly Facets", "ACTUAL")
            render_image_safe(BASE_DIR / "visualizations/09_time_period_shares_by_city.png", "Module 3: Time Period Shares by City", "ACTUAL")

    st.divider()

    # --- Section 3: Additional Feature Distributions ---
    st.markdown(
        f"## 3. Feature Distributions & Operating Profiles {badge_html('ACTUAL')} {badge_html('ESTIMATED')}",
        unsafe_allow_html=True,
    )
    f1, f2 = st.columns(2)
    span_s = pd.to_numeric(active_plot["service_span_hours"], errors="coerce").dropna()
    head_s = pd.to_numeric(active_plot["median_headway_min"], errors="coerce").dropna()
    with f1:
        histogram_chart(
            active_plot,
            col="service_span_hours",
            title="Distribution of Daily Service Span",
            tag="ACTUAL",
            x_label="Service Span",
            x_unit="hours",
            bins=24,
        )
        st.caption(
            f"**Observation (Computed):** Median span = **`{span_s.median():.1f} hours`** "
            f"(mean `{span_s.mean():.1f} h`), showing bimodal full-day trunk routes (~14–16 h) vs. "
            "short/single-trip specials (`<= 1 h`)."
        )
    with f2:
        scatter_pool = active_plot.dropna(subset=["stop_count", "route_length_km"])
        scatter_sample = (
            scatter_pool.sample(n=2500, random_state=42)
            if len(scatter_pool) > 2500
            else scatter_pool
        )
        sc_ev = scatter_chart(
            scatter_sample,
            x_col="stop_count",
            y_col="route_length_km",
            title="Stops Served vs. Route Length (2,500 random routes across selected cities)",
            tag="ESTIMATED",
            x_label="Physical Stops Served",
            x_unit="stops",
            y_label="Route Length (Est. where shapes absent)",
            y_unit="km",
            color_col="city_display",
            tooltip_cols=["city_display", "route_id", "stop_count", "route_length_km", "trip_count"],
            selectable_key="eda_scatter_route_pick",
        )
        if sc_ev and getattr(sc_ev, "selection", None):
            picked = sc_ev.selection.get("pick", [])
            if picked and isinstance(picked, list):
                p_rid = picked[0].get("route_id")
                if p_rid:
                    matched_r = scatter_sample[scatter_sample["route_id"] == p_rid]
                    if not matched_r.empty:
                        render_route_detail_card(matched_r.iloc[0], key_prefix="eda_scatter_det", allow_dialog=False)
        st.caption(
            f"**Observation (Computed):** Across `{len(head_s):,}` multi-trip routes with defined headway, "
            f"median headway is **`{head_s.median():.1f} min`**; longer corridors generally serve proportionally more stops."
        )

    with st.expander("Pre-rendered Module 3 Feature & Categorical PNGs"):
        p1, p2 = st.columns(2)
        with p1:
            render_image_safe(BASE_DIR / "visualizations/05_service_span_hours_distribution.png", "Module 3: Service Span Distribution", "ACTUAL")
            render_image_safe(BASE_DIR / "visualizations/11_scatter_trips_vs_length_and_stops.png", "Module 3: Trips vs. Length & Stops Scatter", "ESTIMATED")
        with p2:
            render_image_safe(BASE_DIR / "visualizations/06_categorical_city_and_methods.png", "Module 3: Categorical City & Length Methods", "ACTUAL")
            render_image_safe(BASE_DIR / "visualizations/16_scatter_strongest_and_weakest_pairs.png", "Module 3: Strongest vs. Weakest Feature Pairs", "ACTUAL")

    st.divider()

    # --- Section 4: Correlation Heatmap (Numerical Model Features ONLY, Never IDs) ---
    st.markdown(
        f"## 4. Correlation Heatmap (Numerical Model Features Only) {badge_html('ACTUAL')} {badge_html('ESTIMATED')}",
        unsafe_allow_html=True,
    )
    model_df, err_mod = load_combined_model_features()
    if check_data_ok(model_df, err_mod, "Preprocessed Numerical Model Features"):
        assert model_df is not None
        sub_mod = filter_by_city(model_df, sel_cities, city_col="city")
        cont_num_cols = [
            "trip_count_log1p_scaled",
            "stop_count_scaled",
            "route_length_km_log1p_scaled",
            "service_span_hours_scaled",
            "first_departure_hour_scaled",
            "morning_trip_share_scaled",
            "evening_trip_share_scaled",
            "night_trip_share_scaled",
        ]
        present_num_cols = [c for c in cont_num_cols if c in sub_mod.columns]
        if len(sub_mod) < 3 or len(present_num_cols) < 2:
            st.info("Insufficient rows in the selected scope to compute feature correlations.")
        else:
            corr_spearman = sub_mod[present_num_cols].corr(method="spearman")
            hm1, hm2 = st.columns([1.2, 1])
            with hm1:
                heatmap_chart(
                    corr_spearman,
                    title="Spearman Rank Correlation — 8 Continuous Model Features (IDs Excluded)",
                    tag="ACTUAL",
                )
            with hm2:
                render_image_safe(
                    BASE_DIR / "visualizations/14_correlation_heatmap_overall.png",
                    "Module 3 Pre-rendered Overall Correlation Heatmap (Spearman & Pearson)",
                    "ACTUAL",
                )

            pairs = []
            cols_l = list(corr_spearman.columns)
            for i in range(len(cols_l)):
                for j in range(i + 1, len(cols_l)):
                    pairs.append((cols_l[i], cols_l[j], float(corr_spearman.iloc[i, j])))
            pairs.sort(key=lambda t: t[2], reverse=True)
            best_pos = pairs[0]
            best_neg = pairs[-1]
            st.markdown(
                f"**Plain-Language Explanation (Computed on `{len(sub_mod):,}` Active Routes, Zero IDs):**\n"
                f"- **What is measured:** Spearman rank correlation (ρ) measures monotonic relationships "
                f"from `-1.0` (move in opposite directions) to `+1.0` (move together), using only the 8 scaled numerical model inputs.\n"
                f"- **Strongest positive relationship:** `{best_pos[0]}` vs `{best_pos[1]}` (`rho = {best_pos[2]:+.2f}`): "
                f"higher values on one systematically align with higher values on the other (for example, longer routes tend to serve more physical stops).\n"
                f"- **Strongest inverse relationship:** `{best_neg[0]}` vs `{best_neg[1]}` (`rho = {best_neg[2]:+.2f}`): "
                f"routes heavier in one time-of-day share or earlier departure naturally have smaller shares elsewhere."
            )

    st.divider()

    # --- Section 5: Outlier & Data Quality Summary ---
    st.markdown(
        f"## 5. Outlier & Data-Quality Summary {badge_html('ACTUAL')} {badge_html('ESTIMATED')}",
        unsafe_allow_html=True,
    )
    df_flag, err_flag = load_dataset("train_route_features_flagged")
    oq1, oq2 = st.columns([1.15, 1])
    with oq1:
        if err_flag is None and df_flag is not None:
            sub_flag = filter_by_city(df_flag, [c for c in sel_cities if c in TRAINING_CITIES], city_col="city")
            flag_defs = [
                ("is_unserved_route", "Unserved Catalog Routes (0 trips)"),
                ("is_extreme_length_short", "Micro-Routes (< 0.5 km)"),
                ("is_extreme_length_long", "Extended Peri-Urban Loops (> 150 km)"),
                ("is_high_frequency_trunk", "High-Frequency Trunks (>= 100 trips/day)"),
                ("is_single_trip_special", "Single-Trip Special Services (1 trip/day)"),
            ]
            flag_rows = [
                {
                    "Quality / Outlier Indicator": lbl,
                    "Training Routes Flagged": int(sub_flag[col].fillna(False).astype(bool).sum())
                    if col in sub_flag.columns
                    else 0,
                }
                for col, lbl in flag_defs
            ]
            if "data_quality_classification" in sub_flag.columns:
                corrupt_cnt = int(
                    (sub_flag["data_quality_classification"] == "Data Error (Corrupted Raw Shape Trajectory)").sum()
                )
                flag_rows.insert(
                    1,
                    {
                        "Quality / Outlier Indicator": "Corrupted GIS Shape Spikes (BMTC > 200 km)",
                        "Training Routes Flagged": corrupt_cnt,
                    },
                )
            if unseen_selected:
                ch_only = df_sel[df_sel["city"].str.lower() == UNSEEN_CITY]
                flag_rows.append(
                    {
                        "Quality / Outlier Indicator": "Chennai Unserved Catalog Routes (0 trips)",
                        "Training Routes Flagged": int((ch_only["trip_count"].isna() | (ch_only["trip_count"] == 0)).sum()),
                    }
                )
            st.dataframe(pd.DataFrame(flag_rows), width="stretch", hide_index=True)
            st.caption(
                "**Observation (From Data Quality Report):** Statistical outliers are **flagged, not automatically deleted** — "
                "high-frequency station feeders and single-trip depot/night specials represent real operational schedules, "
                "whereas Bengaluru's 27 corrupted `shapes.txt` trajectories (`> 200 km`) were capped at `82.60 km` in preprocessing."
            )
    with oq2:
        render_image_safe(
            BASE_DIR / "visualizations/17_data_quality_outlier_boxplots.png",
            "Module 3 Pre-rendered Outlier & Data Quality Boxplots",
            "ACTUAL",
        )

    with st.expander("Pre-rendered Overlap & Low-Activity Screening Visuals"):
        ov1, ov2 = st.columns(2)
        with ov1:
            render_image_safe(BASE_DIR / "visualizations/12_route_overlap_distribution.png", "Module 3: Stop-Overlap Pair Distribution (Jaccard >= 0.70)", "ACTUAL")
        with ov2:
            render_image_safe(BASE_DIR / "visualizations/13_low_activity_candidates_breakdown.png", "Module 3: Low-Activity Candidate Breakdown", "ACTUAL")

    st.divider()

    # --- Section 6: Geographic Maps (Only Where Coordinates / Map Assets Exist) ---
    st.markdown(f"## 6. Geographic Maps & Stop Coordinates {badge_html('ACTUAL')}", unsafe_allow_html=True)
    if train_selected:
        render_html_map_safe(
            BASE_DIR / "visualizations/maps/01_india_transit_systems_overview.html",
            "India Transit Systems Overview Map (8 Training Cities)",
            tag="ACTUAL",
            height=420,
        )
        st.caption(
            "**Observation (From EDA Report):** 100% of all 37,649 physical stops across the 8 training feeds fall cleanly "
            "within India's bounding box; route trajectory `shapes.txt` files existed only in **Bengaluru** and **Pune**."
        )

    if "pune" in sel_cities:
        pm1, pm2 = st.columns(2)
        with pm1:
            render_html_map_safe(
                BASE_DIR / "visualizations/maps/02_pune_stop_connectivity_heatmap.html",
                "Pune Stop Connectivity Heatmap (PMPML)",
                tag="ACTUAL",
                height=420,
            )
        with pm2:
            render_html_map_safe(
                BASE_DIR / "visualizations/maps/03_pune_route_shapes_trajectories.html",
                "Pune Route Shapes Trajectories (shapes.txt Available)",
                tag="ACTUAL",
                height=420,
            )

    if unseen_selected:
        df_stops, err_stops = load_dataset("sim_baseline_stops")
        if check_data_ok(df_stops, err_stops, "Chennai Stop Coordinates"):
            assert df_stops is not None
            render_chennai_stop_map(df_stops, title="Chennai (MTC) Physical Stop Coordinates (5,580 Stops)", tag="ACTUAL")
            st.caption(
                f"**Observation (Computed):** Chennai GTFS contains `{len(df_stops):,}` geolocated stops "
                f"(`{(df_stops['is_served'] == True).sum():,}` served by active routes); `shapes.txt` is absent so route paths are not drawn."
            )

    cities_without_local_map = [c for c in sel_cities if c not in {"pune", "chennai"}]
    if cities_without_local_map:
        st.info(
            "Per-city stop-coordinate/shape HTML maps are not available in lightweight dashboard assets for: **"
            + ", ".join(format_city_name(c) for c in cities_without_local_map)
            + "**. Raw GTFS `stops.txt` / `shapes.txt` folders are excluded from runtime (`shapes.txt` was absent in 6 of 8 feeds), "
            "so no synthetic stop coordinates or straight-line route geometries are drawn here."
        )


def _render_metrics_comparison_page() -> None:
    """Render the complete Phase 8 Current vs. Simulated Metrics Comparison page."""
    section_header(
        "Metrics Comparison (Current vs. Simulated)",
        subtitle="Head-to-head comparison between Chennai MTC GTFS Baseline and isolated Module 6 what-if schedules.",
        tags=("ACTUAL", "SIMULATED", "ESTIMATED"),
        usage_hint="Select a simulated scenario below to compare KPIs, trips per hour, and stop coverage against the Baseline, then export CSVs at the bottom.",
    )
    st.markdown(city_role_badge(UNSEEN_CITY), unsafe_allow_html=True)
    render_how_to_read(
        "Metrics Comparison",
        [
            "Pick a simulated scenario from the dropdown (`Merge Only`, `Split Only`, `Frequency Only`, `Combined`).",
            "Compare baseline [`ACTUAL`] vs. simulated [`SIMULATED`] KPIs and hourly rates; route lengths remain [`ESTIMATED`].",
            "Inspect Section 4 to verify zero stop losses (`5,477 / 5,477` preserved) and export scenario CSVs below.",
        ],
    )
    neumorphic_card(
        "Key Takeaway",
        "Across all 4 simulated scenarios (Merge Only, Split Only, Frequency Only, Combined), <b>5,477 / 5,477 served stops</b> retain "
        "coverage with <b>0 stops losing any time period</b>; however, field ridership and capacity validation remains mandatory.",
        tags=("ACTUAL", "SIMULATED"),
    )

    df_sim, err_sim = load_dataset("current_vs_simulated")
    df_net, _ = load_dataset("sim_network_comparison")
    df_stop_cmp, err_sc = load_dataset("sim_stop_comparison")
    df_stops, _ = load_dataset("sim_baseline_stops")

    if not check_data_ok(df_sim, err_sim, "Current vs Simulated Comparison (results/current_vs_simulated.csv)"):
        return
    assert df_sim is not None

    baseline_rows = df_sim[df_sim["scenario"].astype(str).str.contains("Baseline", case=False, na=False)]
    sim_rows = df_sim[~df_sim["scenario"].astype(str).str.contains("Baseline", case=False, na=False)]
    if baseline_rows.empty or sim_rows.empty:
        st.info("Comparison table does not contain both a Baseline row and at least one Simulated scenario.")
        st.dataframe(df_sim, width="stretch", hide_index=True)
        return

    base = baseline_rows.iloc[0]
    scen_names = sim_rows["scenario"].tolist()

    # --- 1. Scenario Selector ---
    chosen_scen = st.selectbox(
        "1. Select Simulated Scenario to Compare vs. Baseline [ACTUAL]",
        options=scen_names,
        index=len(scen_names) - 1,  # Default to Combined [SIMULATED]
        key="mc_scenario",
    )
    scen = sim_rows[sim_rows["scenario"] == chosen_scen].iloc[0]

    # --- 2. Side-by-Side Metric Cards with Deltas ---
    st.markdown(
        f"## 2. Side-by-Side KPIs: `Baseline` {badge_html('ACTUAL')} vs. `{chosen_scen}` {badge_html('SIMULATED')}",
        unsafe_allow_html=True,
    )

    def _fmt_delta(abs_val: float, pct_val: float, unit: str = "", dec: int = 0) -> str:
        sign = "+" if abs_val > 0 else ""
        val_str = f"{sign}{abs_val:,.{dec}f}" if dec else f"{sign}{int(round(abs_val)):,}"
        return f"{val_str}{unit} ({pct_val:+.2f}%)"

    st.caption("**Network Supply & Distance Totals:**")
    r1a, r1b, r1c, r1d = st.columns(4)
    render_metric_card(r1a, "Total Routes (Baseline)", f"{int(base['total_routes']):,}", "ACTUAL")
    render_metric_card(
        r1b,
        "Total Routes (Scenario)",
        f"{int(scen['total_routes']):,}",
        "SIMULATED",
        delta=_fmt_delta(float(scen["total_routes_abs_change"]), float(scen["total_routes_pct_change"])),
    )
    render_metric_card(r1c, "Scheduled Trips (Baseline)", f"{int(base['total_scheduled_trips']):,}", "ACTUAL")
    render_metric_card(
        r1d,
        "Scheduled Trips (Scenario)",
        f"{int(scen['total_scheduled_trips']):,}",
        "SIMULATED",
        delta=_fmt_delta(
            float(scen["total_scheduled_trips_abs_change"]),
            float(scen["total_scheduled_trips_pct_change"]),
        ),
    )

    r2a, r2b, r2c, r2d = st.columns(4)
    render_metric_card(
        r2a,
        "Total Route Distance (Baseline)",
        f"{float(base['total_route_length_km_ESTIMATE']):,.2f} km",
        "ESTIMATED",
    )
    render_metric_card(
        r2b,
        "Total Route Distance (Scenario)",
        f"{float(scen['total_route_length_km_ESTIMATE']):,.2f} km",
        "SIMULATED",
        delta=_fmt_delta(
            float(scen["total_route_length_km_ESTIMATE_abs_change"]),
            float(scen["total_route_length_km_ESTIMATE_pct_change"]),
            unit=" km",
            dec=1,
        ),
    )
    render_metric_card(
        r2c,
        "Avg Route Length (Baseline)",
        f"{float(base['avg_route_length_km_ESTIMATE']):.2f} km",
        "ESTIMATED",
    )
    render_metric_card(
        r2d,
        "Avg Route Length (Scenario)",
        f"{float(scen['avg_route_length_km_ESTIMATE']):.2f} km",
        "SIMULATED",
        delta=_fmt_delta(
            float(scen["avg_route_length_km_ESTIMATE_abs_change"]),
            float(scen["avg_route_length_km_ESTIMATE_pct_change"]),
            unit=" km",
            dec=2,
        ),
    )

    st.caption("**Scheduled Trips per Hour (Overall 24h & Time Periods) and Stop Coverage:**")
    r3a, r3b, r3c, r3d = st.columns(4)
    render_metric_card(
        r3a,
        "Trips/Hour Overall (Baseline)",
        f"{float(base['trips_per_hour_overall_24h']):,.2f}",
        "ACTUAL",
    )
    render_metric_card(
        r3b,
        "Trips/Hour Overall (Scenario)",
        f"{float(scen['trips_per_hour_overall_24h']):,.2f}",
        "SIMULATED",
        delta=_fmt_delta(
            float(scen["trips_per_hour_overall_24h_abs_change"]),
            float(scen["trips_per_hour_overall_24h_pct_change"]),
            dec=2,
        ),
    )
    render_metric_card(
        r3c,
        "Stops Served (Baseline vs Scenario)",
        f"{int(base['distinct_stops_served']):,} -> {int(scen['distinct_stops_served']):,}",
        "ACTUAL",
        delta=f"{int(scen['distinct_stops_served_abs_change']):+d} stops ({float(scen['distinct_stops_served_pct_change']):+.2f}%)",
    )
    render_metric_card(
        r3d,
        "Stops Losing Service (All / Any Period)",
        f"{int(scen['stops_losing_all_service'])} / {int(scen['stops_losing_any_period'])}",
        "SIMULATED",
        delta="0 of 5,477 served stops lost",
    )

    # Period Trips-per-Hour KPI strip
    p1, p2, p3, p4 = st.columns(4)
    for col_ui, p_title, p_col in [
        (p1, "Morning Trips/Hr (7h)", "trips_per_hour_morning_7h"),
        (p2, "Afternoon Trips/Hr (5h)", "trips_per_hour_afternoon_5h"),
        (p3, "Evening Trips/Hr (4h)", "trips_per_hour_evening_4h"),
        (p4, "Night Trips/Hr (8h)", "trips_per_hour_night_8h"),
    ]:
        render_metric_card(
            col_ui,
            p_title,
            f"{float(base[p_col]):,.1f} -> {float(scen[p_col]):,.1f}",
            "SIMULATED",
            delta=_fmt_delta(float(scen[f"{p_col}_abs_change"]), float(scen[f"{p_col}_pct_change"]), dec=1),
        )

    st.divider()

    # --- 3. Comparison Tables & Grouped Bar Charts ---
    st.markdown(
        f"## 3. All-Scenario Comparison Tables & Charts "
        f"{badge_html('ACTUAL')} {badge_html('SIMULATED')} {badge_html('ESTIMATED')}",
        unsafe_allow_html=True,
    )
    st.dataframe(df_sim, width="stretch", hide_index=True)

    if df_net is not None and not df_net.empty:
        with st.expander("Median & Summary Network Metrics Table (simulation/SIMULATED_network_metrics_comparison.csv)"):
            st.dataframe(df_net, width="stretch", hide_index=True)

    # Grouped bar charts across all 5 scenarios
    df_plot = df_sim.copy()
    df_plot["scenario_type"] = df_plot["scenario"].map(
        lambda s: "Baseline (ACTUAL)" if "Baseline" in str(s) else "Simulated Scenario"
    )
    g1, g2 = st.columns(2)
    with g1:
        bar_chart(
            df_plot,
            "scenario",
            "total_routes",
            "Total Active Routes Across Scenarios",
            "SIMULATED",
            x_label="Scenario",
            y_label="Total Active Routes",
            y_unit="routes",
            color_col="scenario_type",
        )
        bar_chart(
            df_plot,
            "scenario",
            "mean_headway_min",
            "Mean Scheduled Headway Across Scenarios",
            "SIMULATED",
            x_label="Scenario",
            y_label="Mean Headway",
            y_unit="minutes",
            color_col="scenario_type",
        )
    with g2:
        bar_chart(
            df_plot,
            "scenario",
            "total_scheduled_trips",
            "Total Daily Scheduled Trips Across Scenarios",
            "SIMULATED",
            x_label="Scenario",
            y_label="Scheduled Trips",
            y_unit="trips/day",
            color_col="scenario_type",
        )
        bar_chart(
            df_plot,
            "scenario",
            "total_route_length_km_ESTIMATE",
            "Estimated Total Route Distance Across Scenarios",
            "ESTIMATED",
            x_label="Scenario",
            y_label="Total Route Distance",
            y_unit="km",
            color_col="scenario_type",
        )

    # Trips per Hour Baseline vs Selected Scenario Chart
    tph_specs = [
        ("Overall (24h)", "trips_per_hour_overall_24h"),
        ("Morning (7h)", "trips_per_hour_morning_7h"),
        ("Afternoon (5h)", "trips_per_hour_afternoon_5h"),
        ("Evening (4h)", "trips_per_hour_evening_4h"),
        ("Night (8h)", "trips_per_hour_night_8h"),
    ]
    tph_rows = []
    for p_lbl, p_col in tph_specs:
        tph_rows.append({"Window": p_lbl, "Version": "Baseline [ACTUAL]", "Trips per Hour": float(base[p_col])})
        tph_rows.append({"Window": p_lbl, "Version": chosen_scen, "Trips per Hour": float(scen[p_col])})

    bar_chart(
        pd.DataFrame(tph_rows),
        "Window",
        "Trips per Hour",
        f"Scheduled Trips per Hour: Baseline [ACTUAL] vs. {chosen_scen}",
        "SIMULATED",
        x_label="Time Window",
        y_label="Scheduled Trips per Hour",
        y_unit="trips/hour",
        color_col="Version",
    )

    with st.expander("Pre-rendered Module 6 Comparison Figures"):
        p1, p2, p3 = st.columns(3)
        with p1:
            render_image_safe(BASE_DIR / "visualizations/inference/phase7_simulation_network_comparison.png", "Module 6: Network Totals Comparison", "SIMULATED")
        with p2:
            render_image_safe(BASE_DIR / "visualizations/inference/phase8_main_metrics_comparison.png", "Module 6: Main Metrics Comparison", "SIMULATED")
        with p3:
            render_image_safe(BASE_DIR / "visualizations/inference/phase8_trips_per_hour_by_period.png", "Module 6: Trips/Hour by Period", "SIMULATED")

    st.divider()

    # --- 4. Stop & Period Coverage Check + Map ---
    st.markdown(
        f"## 4. Stop & Time-Period Coverage Check {badge_html('ACTUAL')} {badge_html('SIMULATED')}",
        unsafe_allow_html=True,
    )
    if check_data_ok(df_stop_cmp, err_sc, "Stop Coverage Comparison"):
        assert df_stop_cmp is not None
        st.dataframe(df_stop_cmp, width="stretch", hide_index=True)

        total_lost_all = int(df_stop_cmp["stops_lost_all_service"].sum())
        total_lost_per = int(
            df_stop_cmp[["stops_lost_AM", "stops_lost_PM", "stops_lost_EVE", "stops_lost_NIGHT"]].values.sum()
        )
        if total_lost_all == 0 and total_lost_per == 0:
            st.success(
                "**Zero-Service-Loss Verification:** Across all 4 simulated scenarios (`Merge Only`, `Split Only`, "
                "`Frequency Only`, `Combined`), **`0` stops** lost all service and **`0` stops** lost service in "
                "any individual period (`AM`, `PM`, `EVE`, `NIGHT`) — all **`5,477 / 5,477`** served stops retain coverage."
            )
        else:
            st.warning(f"Detected `{total_lost_all}` all-service stop losses and `{total_lost_per}` period losses.")

    m_left, m_right = st.columns([1.2, 1])
    with m_left:
        if df_stops is not None and not df_stops.empty:
            render_chennai_stop_map(
                df_stops,
                title="Chennai MTC Stop Coordinates (5,477 Served Stops Preserved; 103 Baseline Unserved)",
                tag="ACTUAL",
            )
    with m_right:
        render_image_safe(
            BASE_DIR / "visualizations/inference/phase8_affected_routes_geo_map.png",
            "Module 6 Pre-rendered Affected Routes Geographic Map",
            "SIMULATED",
        )

    st.divider()

    # --- 5. Written Interpretation Box ---
    st.markdown(f"## 5. Interpretation & Limitations {badge_html('ACTUAL')} {badge_html('SIMULATED')}", unsafe_allow_html=True)
    st.warning(
        "**Critical Interpretation Notice:**\n"
        "- A reduction in active route count (e.g., `-110` / `-2.80%` routes in `Merge Only`, `-85` / `-2.16%` in `Combined`) "
        "or scheduled trips (`-335` / `-0.71%` in `Merge Only`) does **not** automatically mean the transit network improved.\n"
        "- Although the static schedule check confirms **`5,477 / 5,477` served stops and `0` time-period losses** across all "
        "simulated scenarios (`total_stop_visits` changes from `1,360,443` Baseline to `1,349,899` Merge Only / `1,558,972` Combined), "
        "stop presence alone does not guarantee passenger accessibility.\n"
        "- **Passenger demand, origin-destination transfer flows, vehicle seating capacity, and corridor running-time data "
        "are NOT available in GTFS**, so ridership validation and operational feasibility audits remain mandatory before any change."
    )

    # --- 6. Download Buttons ---
    st.markdown(f"## 6. Export Comparison CSVs {badge_html('ACTUAL')} {badge_html('SIMULATED')}", unsafe_allow_html=True)
    d1, d2 = st.columns(2)
    with d1:
        st.download_button(
            label="Download Full Scenario Metrics CSV (`current_vs_simulated.csv`)",
            data=df_sim.to_csv(index=False).encode("utf-8"),
            file_name="chennai_current_vs_simulated_metrics.csv",
            mime="text/csv",
            key="dl_current_vs_sim",
            on_click=lambda: st.toast("Scenario metrics exported to CSV", icon="📥"),
        )
    with d2:
        if df_stop_cmp is not None and not df_stop_cmp.empty:
            st.download_button(
                label="Download Stop Coverage Comparison CSV (`SIMULATED_stop_coverage_comparison.csv`)",
                data=df_stop_cmp.to_csv(index=False).encode("utf-8"),
                file_name="chennai_stop_coverage_comparison.csv",
                mime="text/csv",
                key="dl_stop_cov",
                on_click=lambda: st.toast("Stop coverage exported to CSV", icon="📥"),
            )


def _render_about_page() -> None:
    """Render the complete Phase 9a About / Project Information page."""
    section_header(
        "About & Project Information",
        subtitle="End-to-end methodology, pinned runtime dependencies, documented GTFS sources, pipeline flow, and analytical limitations.",
        tags=("ACTUAL", "PREDICTED", "ESTIMATED", "SIMULATED"),
        usage_hint="Review the workflow diagram, governance rules, and full technical reports below.",
    )
    neumorphic_card(
        "Project Scope & Governance",
        "RouteRanker is an AI-powered static GTFS transit-supply analytics and decision-support platform covering "
        "<b>8 Indian training networks</b> (Modules 1–5), <b>1 unseen out-of-sample network (Chennai MTC)</b> (Module 6), "
        "and this modular read-only <b>Streamlit dashboard</b> (Module 7).",
        tags=("ACTUAL",),
    )
    render_how_to_read(
        "About & Limitations",
        [
            "Follow the 9-stage pipeline diagram from raw GTFS collection to read-only Streamlit exploration.",
            "Check Section 3 for the exact libraries pinned in `requirements.txt` vs. offline notebook dependencies.",
            "Review Section 5 carefully for data boundaries (zero ridership/capacity Telemetry) and target definitions.",
        ],
    )

    # --- 1. End-to-End Pipeline Diagram ---
    st.markdown(f"## 1. End-to-End Pipeline Diagram {badge_html('ACTUAL')}", unsafe_allow_html=True)
    pipeline_stages = [
        ("1. Data Collection", "5 GTFS tables across 8 train cities + Chennai MTC", "ACTUAL"),
        ("2. Feature Engineering", "20 route-level metrics (trips, stops, headway, span)", "ACTUAL / ESTIMATED"),
        ("3. EDA & Quality", "Distributions, hourly shares, overlaps, outlier flags", "ACTUAL"),
        ("4. Preprocessing", "82.60 km train cap, log1p, RobustScaler, OneHotEncoder", "PIPELINE"),
        ("5. Clustering", "K-Means (K=5) + DBSCAN (eps=1.0, min_samples=10)", "PREDICTED"),
        ("6. Classification", "RF & XGBoost on 11 non-leaking features (Val only)", "PREDICTED"),
        ("7. Unseen Inference", "Frozen pipeline + clustering transform on Chennai", "PREDICTED"),
        ("8. Optimization", ">=2-indicator screening (merge, split, frequency)", "ACTUAL + PREDICTED"),
        ("9. Dashboard", "Read-only Streamlit explorer & CSV simulation diffs", "SIMULATED"),
    ]
    st.markdown(
        "<div style='display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:8px 0 14px 0;'>"
        + " <span style='font-weight:700;color:#5B6482;'>&#8594;</span> ".join(
            f"<div class='rr-card' style='padding:10px 12px;margin-bottom:0;min-width:160px;max-width:205px;'>"
            f"<div style='font-weight:700;font-size:0.84rem;color:#2F3550;'>{t}</div>"
            f"<div style='font-size:0.78rem;color:#5B6482;margin-top:3px;'>{d}</div>"
            f"<div style='font-size:0.72rem;font-weight:700;color:#364FC7;margin-top:4px;'>[{tag}]</div>"
            f"</div>"
            for t, d, tag in pipeline_stages
        )
        + "</div>",
        unsafe_allow_html=True,
    )

    # --- 2. Methodology Breakdown ---
    st.markdown(f"## 2. Methodology by Module {badge_html('ACTUAL')}", unsafe_allow_html=True)
    meth_rows = [
        ("Data Collection (Module 1)", "Loaded `routes`, `trips`, `stop_times`, `stops`, `calendar` across 8 Indian feeds; zero ridership or live GPS added."),
        ("Feature Engineering (Module 2)", "Aggregated routes into 20 structural, temporal, and diurnal metrics (`src/feature_pipeline.py`), isolating 0-trip routes cleanly."),
        ("EDA (Module 3)", "Evaluated skewness, 24h normalized shares, Jaccard >= 0.70 stop overlaps, Spearman correlations, and outlier classifications without deletion."),
        ("Preprocessing (Module 4)", "Fitted train-only `length_cap.json` (82.60 km 99th pct), `log1p`, `RobustScaler`, and `OneHotEncoder` on 9,233 active training routes (7,386 train / 1,847 val)."),
        ("Clustering (Module 5)", "K-Means (`K=5`, `n_init=10`, `random_state=42`) & DBSCAN (`eps=1.0`, `min_samples=10`, 16 clusters + 478 noise routes = 5.18%)."),
        ("Classification (Module 5)", "Trained Random Forest (`76.45%` acc) & XGBoost (`77.10%` acc) on `scheduled_service_level` within-city tertiles after dropping `trip_count_log1p_scaled`."),
        ("Inference (Module 6)", "Applied frozen pipeline & clustering models (`transform`/`predict` only) to 3,934 active Chennai MTC routes (`758` uncertain K-Means; `523` DBSCAN unassigned)."),
        ("Optimization (Module 6)", "Flagged `440` `>=2`-indicator candidates; screened `169` merge, `25` split, and `287` frequency suggestions; simulated 4 isolated what-if schedules (`0` lost stops)."),
        ("Dashboard (Module 7)", "Modular read-only Streamlit UI (`app.py` + 7 `modules/`) with strict provenance tagging (`ACTUAL`, `PREDICTED`, `ESTIMATED`, `SIMULATED`)."),
    ]
    st.dataframe(pd.DataFrame(meth_rows, columns=["Stage", "Implementation Summary"]), width="stretch", hide_index=True)

    # --- 3. Technologies & Libraries Actually Used ---
    st.markdown(f"## 3. Technologies & Libraries Used {badge_html('ACTUAL')}", unsafe_allow_html=True)
    req_txt, req_err = load_text_safe("requirements.txt")
    t1, t2 = st.columns(2)
    with t1:
        st.markdown("**Dashboard Runtime Dependencies (from `requirements.txt`):**")
        if req_err or not req_txt:
            st.warning(f"Could not read `requirements.txt`: {req_err}")
        else:
            pkg_lines = [
                ln.strip()
                for ln in req_txt.splitlines()
                if ln.strip() and not ln.strip().startswith("#")
            ]
            parsed_pkgs = [
                {"Package": p.split("==")[0], "Pinned Version": p.split("==")[1] if "==" in p else "unpinned"}
                for p in pkg_lines
            ]
            st.dataframe(pd.DataFrame(parsed_pkgs), width="stretch", hide_index=True)
    with t2:
        st.markdown("**Offline Modeling & Visualization Libraries (Modules 1–6 Notebooks):**")
        offline_libs = pd.DataFrame(
            [
                {"Library": "scikit-learn", "Role": "RobustScaler, OneHotEncoder, KMeans, DBSCAN, RandomForest (offline)"},
                {"Library": "xgboost", "Role": "Module 5 gradient-boosted `scheduled_service_level` classifier"},
                {"Library": "seaborn / folium", "Role": "Module 3 EDA correlation plots & Pune/India HTML maps"},
                {"Library": "joblib", "Role": "Serialized pipeline & model artifacts (`.joblib`)"},
            ]
        )
        st.dataframe(offline_libs, width="stretch", hide_index=True)

    # --- 4. Data Sources ---
    st.markdown(f"## 4. GTFS Data Sources (From `README.md`) {badge_html('ACTUAL')}", unsafe_allow_html=True)
    st.dataframe(build_city_sources_table(TRAINING_CITIES + [UNSEEN_CITY]), width="stretch", hide_index=True)

    # --- 5. Prominent Limitations Section ---
    st.markdown(f"## 5. Prominent Limitations & Governance Rules {badge_html('ACTUAL')}", unsafe_allow_html=True)
    st.error(
        "**Key Analytical & Operational Limitations (Read Before Interpreting Any Metric):**\n"
        "- **Schedule Data Only — Zero Ridership Telemetry:** Feeds describe *planned bus supply* only. There are **no passenger counts, boarding/egress logs, occupancy rates, or travel demand**.\n"
        "- **Network Scope (8 Training + 1 Unseen):** Training covers **Ahmedabad, Bengaluru, Davangere, Delhi, HDBRT, Mumbai, Pune, and Rajkot**; unseen inference covers **Chennai (MTC)** only.\n"
        "- **Estimated Route Lengths:** Where GTFS `shapes.txt` is missing (6 of 8 training feeds and 100% of Chennai), distances (`route_length_km`) are straight-line stop-chord `ESTIMATED` values rather than actual road polylines.\n"
        "- **Training Bounds & Domain Shift:** Models were trained on 8 feeds only; unseen cities like Chennai exhibit tail/prevalence shift (e.g., `9.63% > 3 SD` on `night_trip_share_scaled` and `10.40%` `period_night`), so predictions carry explicit distance/uncertainty flags.\n"
        "- **Clusters Are Not Efficiency Ratings:** K-Means and DBSCAN clusters group routes with similar scheduled-service attributes; cluster IDs are **not** rankings or performance scores, and DBSCAN `noise`/`unassigned` routes are unusual patterns rather than errors.\n"
        "- **Suggestions Are Investigation Candidates Only:** Merge, split, and frequency adjustments highlight patterns requiring passenger demand, capacity, and field timetable checks — not operational decisions.\n"
        "- **Supervised Label Meaning (`scheduled_service_level`):** The Module 5 target label represents **within-city planned frequency tertiles (`Low` / `Medium` / `High Planned Service`) derived from scheduled `trip_count`** — NOT passenger demand, crowding, or route efficiency."
    )

    with st.expander("Technical Report Reader (Modules 3, 5 & 6)"):
        rep_map = {
            "Module 3 EDA Report": "report_eda",
            "Module 5 Clustering & Classification Report": "report_module5",
            "Module 6 Inference & Optimization Report": "report_module6",
        }
        sel_rep = st.selectbox("Choose Report", options=list(rep_map.keys()), key="about_rep_sel")
        rep_txt, rep_err = load_dataset(rep_map[sel_rep])
        if rep_err or not rep_txt:
            st.warning(f"Report unavailable: {rep_err}")
        else:
            st.markdown(rep_txt)


def main() -> None:
    """Configure the Streamlit shell, Soft-UI stylesheet, sidebar navigation, and page routing."""
    st.set_page_config(
        page_title="RouteRanker — Scheduled Transit Analytics",
        page_icon="🚌",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_neumorphic_css()

    with st.sidebar:
        render_sidebar_brand()
        if "nav_page" not in st.session_state or st.session_state["nav_page"] not in PAGE_KEYS:
            st.session_state["nav_page"] = resolve_page_key(st.session_state.get("nav_page"))
        selected_key = st.radio(
            "Navigation",
            options=PAGE_KEYS,
            format_func=nav_label,
            key="nav_page",
            help="Navigate across the 9 dashboard sections.",
        )
        selected_page = resolve_page_key(selected_key)
        st.divider()
        st.markdown(
            f"<div class='rr-card' style='padding:12px 14px;'>"
            f"<div style='font-weight:700;font-size:0.86rem;color:#2F3550;margin-bottom:6px;'>Dataset Roles</div>"
            f"{city_role_badge('ahmedabad')}<br/>"
            f"<span style='font-size:0.82rem;color:#5B6482;'>8 training cities (Modules 1–5)</span><br/><br/>"
            f"{city_role_badge(UNSEEN_CITY)}<br/>"
            f"<span style='font-size:0.82rem;color:#5B6482;'>Out-of-sample inference (Module 6)</span>"
            f"</div>",
            unsafe_allow_html=True,
        )

    render_provenance_legend()

    routes = {
        "home": _render_home_page,
        "dataset_overview": _render_dataset_overview_page,
        "eda": _render_eda_page,
        "route_analysis": render_route_analysis_page,
        "clustering": render_clustering_page,
        "predictions": render_predictions_page,
        "optimization": render_optimization_page,
        "metrics_comparison": _render_metrics_comparison_page,
        "about": _render_about_page,
    }
    with st.spinner("Loading RouteRanker view..."):
        routes[selected_page]()


if __name__ == "__main__":
    main()
