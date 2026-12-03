"""
Route Analysis page (Module 7 — Phase 4).

Provides a searchable/sortable cross-city route table, single-route detail card
with hourly/period departure breakdown, multi-route comparison charts, and
Top/Bottom-N investigation rankings using strictly read-only GTFS feature tables.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from modules.data_loader import load_all_hourly_profiles, load_combined_route_features
from modules.data_validation import (
    TRAINING_CITIES,
    UNSEEN_CITY,
    badge_html,
    check_data_ok,
    city_role_badge,
    filter_active_routes,
    filter_by_city,
    format_city_name,
    render_metric_card,
)
from modules.ui_components import (
    SHARED_SCOPE_OPTIONS,
    init_widget_from_persisted,
    neumorphic_card,
    render_empty_state,
    render_how_to_read,
    render_route_detail_card,
    safe_float,
    safe_str,
    save_persisted_widget,
    section_header,
)
from modules.visualizations import bar_chart

ROUTE_TABLE_COLS = [
    "city",
    "route_id",
    "route_short_name",
    "route_long_name",
    "trip_count",
    "stop_count",
    "route_length_km",
    "length_provenance",
    "median_headway_min",
    "trips_morning",
    "trips_afternoon",
    "trips_evening",
    "trips_night",
    "service_span_hours",
    "operating_days",
    "cluster_label",
]

SORTABLE_FEATURES: dict[str, tuple[str, str, str]] = {
    "trip_count": ("Scheduled Trips (trips/day)", "trips/day", "ACTUAL"),
    "stop_count": ("Physical Stops Served", "stops", "ACTUAL"),
    "route_length_km": ("Route Length (km)", "km", "ESTIMATED"),
    "median_headway_min": ("Median Headway (min)", "min", "ACTUAL"),
    "service_span_hours": ("Service Span (hours)", "hours", "ACTUAL"),
    "trips_morning": ("Morning Trips (06:00–11:59)", "trips", "ACTUAL"),
    "trips_evening": ("Evening Trips (17:00–21:59)", "trips", "ACTUAL"),
    "trips_night": ("Night Trips (22:00–05:59)", "trips", "ACTUAL"),
}


def _route_display_label(row: pd.Series) -> str:
    """Create a readable unique route selector label."""
    city = format_city_name(safe_str(row.get("city"), ""))
    short = safe_str(row.get("route_short_name"), "")
    rid = safe_str(row.get("route_id"), "")
    long_name = safe_str(row.get("route_long_name"), "")
    title = short if short else rid
    if long_name and long_name != title:
        title = f"{title} — {long_name[:42]}"
    return f"{city} | {title} [{rid}]"


def _render_route_hourly_profile(route_row: pd.Series, hourly_df: pd.DataFrame | None) -> None:
    """Render true 24h departures for a training route, or 4-period ACTUAL chart fallback."""
    rid = str(route_row["route_id"])
    city = str(route_row["city"]).strip().lower()
    trips_val = route_row.get("trip_count")

    if pd.isna(trips_val) or float(trips_val) <= 0:
        st.info(
            "This route has **0 scheduled trips** in `trips.txt` (`unserved catalog route`), "
            "so no departure-by-hour curve exists."
        )
        return

    hour_cols = [f"hour_{h:02d}" for h in range(24)]
    matched = (
        hourly_df[(hourly_df["route_id"] == rid) & (hourly_df["city"].str.lower() == city)]
        if hourly_df is not None and {"route_id", "city"}.issubset(hourly_df.columns)
        else pd.DataFrame()
    )

    if not matched.empty and set(hour_cols).issubset(matched.columns):
        counts = pd.to_numeric(matched.iloc[0][hour_cols], errors="coerce").fillna(0).astype(int)
        chart_df = pd.DataFrame(
            {
                "hour_label": [f"{h:02d}:00" for h in range(24)],
                "scheduled_trips": counts.values,
            }
        )
        bar_chart(
            chart_df,
            x_col="hour_label",
            y_col="scheduled_trips",
            title=f"Scheduled Trips by Hour — {rid}",
            tag="ACTUAL",
            x_label="Hour of Day",
            x_unit="HH:00",
            y_label="Scheduled Trips",
            y_unit="trips/hour",
        )
        peak_idx = int(counts.values.argmax())
        st.caption(
            f"Observed peak hour: **{peak_idx:02d}:00** with **{int(counts.iloc[peak_idx])} "
            f"scheduled departures** out of **{int(counts.sum())}** total daily trips."
        )
        return

    period_map = [
        ("Morning", safe_float(route_row.get("trips_morning"), 0.0)),
        ("Afternoon", safe_float(route_row.get("trips_afternoon"), 0.0)),
        ("Evening", safe_float(route_row.get("trips_evening"), 0.0)),
        ("Night", safe_float(route_row.get("trips_night"), 0.0)),
    ]
    st.info(
        "Per-hour (`hour_00`–`hour_23`) counts are precomputed for the 8 training cities only. "
        "Showing actual GTFS time-period scheduled trip counts for this route."
    )
    p_df = pd.DataFrame(period_map, columns=["period", "scheduled_trips"])
    bar_chart(
        p_df,
        x_col="period",
        y_col="scheduled_trips",
        title=f"Scheduled Trips by Time Period — {rid}",
        tag="ACTUAL",
        x_label="Time Period",
        y_label="Scheduled Trips",
        y_unit="trips",
    )


def render_route_analysis_page() -> None:
    """Render the complete Phase 4 Route Analysis page."""
    section_header(
        "Route Analysis",
        subtitle="Search, sort, inspect single-route timetables, compare routes side by side, and inspect Top/Bottom-N extremes.",
        tags=("ACTUAL", "ESTIMATED", "PREDICTED"),
        usage_hint="Filter by city or keyword above, pick any route to view its 24h departure curve, or select multiple routes to compare.",
    )
    neumorphic_card(
        "Key Takeaway",
        "Across 13,167 active routes (9,233 training + 3,934 Chennai MTC), scheduled extremes span high-frequency "
        "short feeders (>400 trips/day) down to 1-trip depot/night specials. Extreme values flag routes for review "
        "rather than proving inefficiency.",
        tags=("ACTUAL", "ESTIMATED"),
    )
    render_how_to_read(
        "Route Analysis",
        [
            "Use the **Scope** and **Time Periods** segmented toggles plus the keyword search to narrow down specific corridors.",
            "Click columns in the table to sort or customize visible columns; export filtered routes to CSV anytime.",
            "Select a route (or click a Top-N bar) to open its shared **Route Detail Card** and hourly/period departure profile.",
        ],
    )

    df_all, load_note = load_combined_route_features("all")
    if load_note:
        st.warning(f"Partial load notice: {load_note}")
    if not check_data_ok(df_all, None, "Combined Route Features"):
        return
    assert df_all is not None

    hourly_df, hourly_note = load_all_hourly_profiles(tuple(TRAINING_CITIES))
    if hourly_note:
        st.caption(f"Hourly profile availability note: {hourly_note}")

    # --- 1. Searchable & Sortable Route Table ---
    st.markdown(
        f"### 1. Searchable & Sortable Route Table {badge_html('ACTUAL')} {badge_html('ESTIMATED')}",
        unsafe_allow_html=True,
    )
    avail_cities = sorted(df_all["city"].dropna().astype(str).unique().tolist())

    q_col1, q_col2, q_col3 = st.columns([1.7, 1.85, 0.65])
    with q_col1:
        init_widget_from_persisted("persisted_scope", "ra_scope_seg", "All Cities")
        scope_seg = (
            st.segmented_control(
                "Dataset Role Toggle [ACTUAL]",
                options=SHARED_SCOPE_OPTIONS,
                key="ra_scope_seg",
                on_change=save_persisted_widget,
                args=("persisted_scope", "ra_scope_seg"),
                help="Quickly switch between all 9 networks, 8 training cities, or unseen Chennai MTC (persists across pages).",
            )
            or "All Cities"
        )
    with q_col2:
        period_options = ["Morning", "Afternoon", "Evening", "Night"]
        st.session_state.setdefault("ra_periods_seg", list(period_options))
        sel_periods = st.segmented_control(
            "Operating Time Periods (`trips > 0`) [ACTUAL]",
            options=period_options,
            selection_mode="multi",
            key="ra_periods_seg",
            help="Show routes that schedule at least one trip in any selected time period.",
        )
    def _reset_ra_filters(cur_scope: str, default_periods: list[str]) -> None:
        for k in [f"ra_cities_{cur_scope}", "ra_active_only", "ra_cols_vis"]:
            st.session_state.pop(k, None)
        st.session_state["persisted_scope"] = "All Cities"
        st.session_state["ra_scope_seg"] = "All Cities"
        st.session_state["ra_periods_seg"] = list(default_periods)
        st.session_state["ra_search"] = ""
        st.toast("Filters reset", icon="🔄")

    with q_col3:
        st.write("")
        st.button(
            "Reset filters",
            key="ra_reset_top",
            on_click=_reset_ra_filters,
            args=(scope_seg, period_options),
            help="Reset city, search, period, and sort controls.",
        )

    scoped_cities = (
        [c for c in avail_cities if c in TRAINING_CITIES]
        if scope_seg == "Training Cities (8)"
        else [UNSEEN_CITY]
        if scope_seg == "Unseen: Chennai MTC" and UNSEEN_CITY in avail_cities
        else avail_cities
    )

    c1, c2, c3, c4 = st.columns([2, 2, 1.5, 1])
    with c1:
        sel_cities = st.multiselect(
            "Cities [ACTUAL]",
            options=scoped_cities,
            default=scoped_cities,
            format_func=format_city_name,
            key=f"ra_cities_{scope_seg}",
            help="Select specific cities within the active scope.",
        )
    with c2:
        search_q = (
            st.text_input(
                "Instant search (route ID, short name, or corridor)",
                placeholder="e.g. V-500D, BEST, chennai_101...",
                key="ra_search",
                help="Filters routes immediately as you type across route ID, short code, and corridor name.",
            )
            or ""
        ).strip()
    with c3:
        sort_col = st.selectbox(
            "Sort by metric",
            options=list(SORTABLE_FEATURES.keys()),
            format_func=lambda k: f"{k} [{SORTABLE_FEATURES[k][2]}]",
            key="ra_sort_col",
            help="Choose which scheduled feature sorts the table and rankings.",
        )
    with c4:
        sort_asc = st.radio("Order", ["Desc", "Asc"], horizontal=True, key="ra_sort_dir", help="Sort direction.") == "Asc"

    active_only = st.checkbox(
        "Show active scheduled routes only (`trip_count > 0`)",
        value=True,
        key="ra_active_only",
        help="Exclude zero-trip unserved catalog routes.",
    )

    filtered = filter_by_city(df_all, sel_cities, city_col="city")
    if active_only:
        filtered = filter_active_routes(filtered, trip_col="trip_count")
    if sel_periods and len(sel_periods) < 4 and not filtered.empty:
        p_col_map = {
            "Morning": "trips_morning",
            "Afternoon": "trips_afternoon",
            "Evening": "trips_evening",
            "Night": "trips_night",
        }
        p_mask = pd.Series(False, index=filtered.index)
        for p_lbl in sel_periods:
            col_n = p_col_map[p_lbl]
            if col_n in filtered.columns:
                p_mask = p_mask | (filtered[col_n].fillna(0) > 0)
        filtered = filtered.loc[p_mask].copy()
    elif sel_periods is not None and len(sel_periods) == 0:
        filtered = filtered.iloc[0:0].copy()

    if search_q and not filtered.empty:
        q_low = search_q.lower()
        match_mask = (
            filtered["route_id"].fillna("").astype(str).str.lower().str.contains(q_low, regex=False)
            | filtered["route_short_name"].fillna("").astype(str).str.lower().str.contains(q_low, regex=False)
            | filtered["route_long_name"].fillna("").astype(str).str.lower().str.contains(q_low, regex=False)
        )
        filtered = filtered.loc[match_mask].copy()

    if filtered.empty:
        render_empty_state(
            "No routes match the current city, period, status, or keyword filters.",
            reset_keys=["ra_scope_seg", "ra_periods_seg", f"ra_cities_{scope_seg}", "ra_search", "ra_active_only"],
            button_key="ra_reset_btn",
        )
        return

    filtered = filtered.sort_values(by=sort_col, ascending=sort_asc, na_position="last").reset_index(drop=True)
    cols_present = [c for c in ROUTE_TABLE_COLS if c in filtered.columns]

    vis_cols = st.multiselect(
        "Visible table columns",
        options=cols_present,
        default=cols_present,
        key="ra_cols_vis",
        help="Show or hide specific columns in the sortable route table below.",
    ) or cols_present

    st.caption(
        f"Showing `{len(filtered):,}` matching routes (table limited to top 500 sorted rows for "
        f"smooth scrolling; click any column header to re-sort)."
    )
    st.dataframe(filtered[vis_cols].head(500), width="stretch", hide_index=True)
    st.download_button(
        label="Download Filtered Routes CSV (`route_analysis_filtered.csv`)",
        data=filtered[vis_cols].to_csv(index=False).encode("utf-8"),
        file_name="route_analysis_filtered.csv",
        mime="text/csv",
        key="ra_dl_csv",
        on_click=lambda: st.toast("Filtered routes exported to CSV", icon="📥"),
    )

    st.divider()

    # --- 2. Single-Route Selector & Detail Card ---
    st.markdown(
        f"### 2. Route Detail Card & Departure Profile {badge_html('ACTUAL')} {badge_html('ESTIMATED')}",
        unsafe_allow_html=True,
    )
    select_df = filtered.head(400).copy()
    select_df["_label"] = select_df.apply(_route_display_label, axis=1)
    label_to_idx = dict(zip(select_df["_label"], select_df.index))
    if len(filtered) > 400:
        st.caption("Selector lists the top 400 matching routes; refine the search bar above to locate any specific route.")

    chosen_label = st.selectbox("Select a route to inspect", options=list(label_to_idx.keys()), key="ra_route_select")
    row = filtered.loc[label_to_idx[chosen_label]]

    len_method_str = safe_str(row.get("length_method"), "unknown")
    len_tag = "ACTUAL" if len_method_str == "shape" else "ESTIMATED"
    st.markdown(
        f"{city_role_badge(str(row['city']))} &nbsp; "
        f"{badge_html(len_tag, f'Length: {len_method_str}')} &nbsp; "
        f"**Route ID:** `{row['route_id']}` | **Cluster Group:** `{safe_str(row.get('cluster_label'), 'N/A')}`",
        unsafe_allow_html=True,
    )

    k1, k2, k3, k4, k5, k6 = st.columns(6)
    render_metric_card(
        k1,
        "Scheduled Trips",
        f"{int(row['trip_count']):,}" if pd.notna(row["trip_count"]) else "0 (Unserved)",
        "ACTUAL",
    )
    render_metric_card(
        k2,
        "Stops Served",
        f"{int(row['stop_count']):,}" if pd.notna(row["stop_count"]) else "N/A",
        "ACTUAL",
    )
    render_metric_card(
        k3,
        "Route Length",
        f"{float(row['route_length_km']):.2f} km" if pd.notna(row["route_length_km"]) else "N/A",
        len_tag,
    )
    render_metric_card(
        k4,
        "Median Headway",
        f"{float(row['median_headway_min']):.1f} min" if pd.notna(row["median_headway_min"]) else "N/A (single trip)",
        "ACTUAL",
    )
    render_metric_card(
        k5,
        "Service Span",
        f"{float(row['service_span_hours']):.1f} h" if pd.notna(row["service_span_hours"]) else "N/A",
        "ACTUAL",
    )
    render_metric_card(
        k6,
        "Operating Days",
        safe_str(row.get("operating_days"), "N/A"),
        "ACTUAL",
    )

    render_route_detail_card(row, key_prefix="ra_main_detail")
    _render_route_hourly_profile(row, hourly_df)

    st.divider()

    # --- 3. Multi-Route Comparison ---
    st.markdown(
        f"### 3. Multi-Route Comparison {badge_html('ACTUAL')} {badge_html('ESTIMATED')}",
        unsafe_allow_html=True,
    )
    default_multi = list(label_to_idx.keys())[: min(3, len(label_to_idx))]
    chosen_multi = st.multiselect(
        "Select routes to compare side-by-side (2–6 recommended)",
        options=list(label_to_idx.keys()),
        default=default_multi,
        key="ra_multi_routes",
    )
    if not chosen_multi:
        st.info("Select at least one route above to render multi-route comparisons.")
    else:
        comp_indices = [label_to_idx[lbl] for lbl in chosen_multi]
        comp_df = filtered.loc[comp_indices].copy()
        comp_df["route_tag"] = comp_df["city"].astype(str) + ":" + comp_df["route_short_name"].fillna(comp_df["route_id"]).astype(str)

        c_left, c_right = st.columns(2)
        with c_left:
            bar_chart(
                comp_df,
                x_col="route_tag",
                y_col="trip_count",
                title="Comparison: Scheduled Trips per Day",
                tag="ACTUAL",
                x_label="Route",
                y_label="Scheduled Trips",
                y_unit="trips/day",
                color_col="city",
            )
        with c_right:
            bar_chart(
                comp_df,
                x_col="route_tag",
                y_col="route_length_km",
                title="Comparison: Route Length (Estimated where shapes absent)",
                tag="ESTIMATED",
                x_label="Route",
                y_label="Route Length",
                y_unit="km",
                color_col="length_method",
            )

        c_left2, c_right2 = st.columns(2)
        with c_left2:
            bar_chart(
                comp_df,
                x_col="route_tag",
                y_col="stop_count",
                title="Comparison: Physical Stops Served",
                tag="ACTUAL",
                x_label="Route",
                y_label="Stops Served",
                y_unit="stops",
                color_col="city",
            )
        with c_right2:
            bar_chart(
                comp_df,
                x_col="route_tag",
                y_col="service_span_hours",
                title="Comparison: Daily Service Span",
                tag="ACTUAL",
                x_label="Route",
                y_label="Service Span",
                y_unit="hours",
                color_col="city",
            )

        st.dataframe(comp_df[cols_present], width="stretch", hide_index=True)

    st.divider()

    # --- 4. Top / Bottom-N Routes by Chosen Feature ---
    st.markdown(
        f"### 4. Top & Bottom-N Routes by Scheduled Feature {badge_html('ACTUAL')} {badge_html('ESTIMATED')}",
        unsafe_allow_html=True,
    )
    st.info(
        "**Interpretation Guardrail:** Differences identify routes for further investigation and do not prove inefficiency."
    )

    tb1, tb2 = st.columns([2, 1])
    with tb1:
        rank_metric = st.selectbox(
            "Feature to rank active routes",
            options=list(SORTABLE_FEATURES.keys()),
            format_func=lambda k: f"{SORTABLE_FEATURES[k][0]} [{SORTABLE_FEATURES[k][2]}]",
            key="ra_rank_metric",
        )
    with tb2:
        n_top = st.slider("N (number of routes)", min_value=5, max_value=25, value=10, step=5, key="ra_top_n")

    metric_label, metric_unit, metric_tag = SORTABLE_FEATURES[rank_metric]
    rank_pool = filter_active_routes(filtered, trip_col="trip_count").dropna(subset=[rank_metric]).copy()
    if rank_pool.empty:
        st.info(f"No active routes have non-null values for `{rank_metric}` in the current filter.")
    else:
        rank_pool["route_tag"] = rank_pool["city"].astype(str) + " | " + rank_pool["route_id"].astype(str)
        top_df = rank_pool.nlargest(n_top, rank_metric)
        bot_df = rank_pool.nsmallest(n_top, rank_metric)

        col_t, col_b = st.columns(2)
        with col_t:
            top_ev = bar_chart(
                top_df,
                x_col="route_tag",
                y_col=rank_metric,
                title=f"Top {len(top_df)} Active Routes by {metric_label}",
                tag=metric_tag,
                x_label="Route",
                y_label=metric_label,
                y_unit=metric_unit,
                color_col="city",
                selectable_key="ra_top_bar_pick",
            )
            if top_ev and getattr(top_ev, "selection", None):
                picked_list = top_ev.selection.get("pick", [])
                if picked_list and isinstance(picked_list, list):
                    picked_tag = picked_list[0].get("route_tag")
                    matched_top = top_df[top_df["route_tag"] == picked_tag]
                    if not matched_top.empty:
                        render_route_detail_card(matched_top.iloc[0], key_prefix="ra_bar_top", allow_dialog=False)
            st.dataframe(
                top_df[["city", "route_id", "route_short_name", rank_metric, "length_provenance"]],
                width="stretch",
                hide_index=True,
            )
        with col_b:
            bar_chart(
                bot_df,
                x_col="route_tag",
                y_col=rank_metric,
                title=f"Bottom {len(bot_df)} Active Routes by {metric_label}",
                tag=metric_tag,
                x_label="Route",
                y_label=metric_label,
                y_unit=metric_unit,
                color_col="city",
            )
            st.dataframe(
                bot_df[["city", "route_id", "route_short_name", rank_metric, "length_provenance"]],
                width="stretch",
                hide_index=True,
            )


def render_route_analysis_placeholder() -> None:
    """Backward-compatible alias pointing to the full Phase 4 Route Analysis page."""
    render_route_analysis_page()
