"""
Route Optimization page (Module 7 — Phase 7).

Displays Module 6 Chennai MTC screening results strictly from saved inference
and simulation CSVs: multi-indicator flagged candidates (`indicator_count >= 2`),
route merging candidates, route splitting candidates, trip frequency adjustment
comparisons (ACTUAL vs. SIMULATED), and unsupported optimization categories.
"""

from __future__ import annotations

import pandas as pd
import pydeck as pdk
import streamlit as st

from modules.data_loader import BASE_DIR, load_dataset
from modules.data_validation import (
    UNSEEN_CITY,
    badge_html,
    check_data_ok,
    city_role_badge,
    render_metric_card,
)
from modules.ui_components import (
    neumorphic_card,
    render_empty_state,
    render_how_to_read,
    render_route_detail_card,
    safe_float,
    safe_str,
    section_header,
)
from modules.visualizations import bar_chart, render_image_safe


def _render_split_hub_map(stops_df: pd.DataFrame, hub_stop_id: str, hub_name: str) -> None:
    """Render Chennai stop network with the proposed split hub stop highlighted cleanly."""
    req = {"stop_id", "stop_lat", "stop_lon"}
    if stops_df is None or stops_df.empty or not req.issubset(stops_df.columns):
        st.info("Chennai stop coordinates unavailable to render split hub map.")
        return

    valid = stops_df.dropna(subset=["stop_lat", "stop_lon"]).copy()
    hub = valid[valid["stop_id"].astype(str) == str(hub_stop_id)]
    if hub.empty:
        st.info(f"Hub stop `{hub_stop_id}` coordinates not found in `baseline_stop_coverage.csv`.")
        return

    st.markdown(
        f"{badge_html('ACTUAL')} **Chennai Stops & Proposed Split Hub Highlighted: `{hub_name}` (`{hub_stop_id}`)**",
        unsafe_allow_html=True,
    )
    bg_layer = pdk.Layer(
        "ScatterplotLayer",
        data=valid,
        get_position="[stop_lon, stop_lat]",
        get_fill_color=[148, 163, 184, 90],
        get_radius=65,
        pickable=False,
    )
    hub_layer = pdk.Layer(
        "ScatterplotLayer",
        data=hub,
        get_position="[stop_lon, stop_lat]",
        get_fill_color=[220, 38, 38, 230],
        get_radius=360,
        pickable=True,
    )
    view = pdk.ViewState(
        latitude=float(hub.iloc[0]["stop_lat"]),
        longitude=float(hub.iloc[0]["stop_lon"]),
        zoom=11.5,
    )
    st.pydeck_chart(
        pdk.Deck(
            layers=[bg_layer, hub_layer],
            initial_view_state=view,
            tooltip={"html": "<b>{stop_name}</b><br/>Routes serving: {routes_serving}"},
        ),
        width="stretch",
    )


def render_optimization_page() -> None:
    """Render the complete Phase 7 Route Optimization page."""
    section_header(
        "Route Optimization (Chennai MTC)",
        subtitle="Multi-indicator candidate triage (`>=2` indicators) and merge/split/frequency screening outputs from Module 6.",
        tags=("ACTUAL", "PREDICTED", "ESTIMATED", "SIMULATED"),
        usage_hint="Filter the 440 flagged investigation routes below, then inspect Merge, Split, or Frequency tabs for candidate details.",
    )
    st.markdown(city_role_badge(UNSEEN_CITY), unsafe_allow_html=True)
    neumorphic_card(
        "Key Takeaway",
        "440 Chennai MTC routes (11.18% of 3,934 active) trigger at least 2 of 5 independent indicators and are marked as "
        "<b>candidate for further investigation</b>. Screening produces 481 suggestions (169 merge pairs, 25 split routes, 287 frequency reviews).",
        tags=("ACTUAL", "PREDICTED"),
    )
    render_how_to_read(
        "Route Optimization",
        [
            "Filter the 440 flagged routes by indicator count, K-Means cluster, DBSCAN status, or keyword search.",
            "Inspect any flagged route or merge pair via the shared **Route Detail Card** (with pop-out dialog support).",
            "Treat every suggestion as an investigation hypothesis requiring demand and vehicle-capacity checks.",
        ],
    )

    # Mandatory prominent notice
    st.warning(
        "**Important Investigation Notice:** These are proposed or simulated changes for investigation. "
        "They are not confirmed improvements and need validation with ridership and operational data."
    )

    df_ev, _ = load_dataset("chennai_all_evidence")
    df_cand, err_cand = load_dataset("chennai_candidates")
    df_sug, err_sug = load_dataset("chennai_suggestions")
    df_unsup, _ = load_dataset("chennai_unsupported_categories")

    # --- 1. Overview ---
    st.markdown(
        f"## 1. Optimization & Candidate Screening Overview {badge_html('ACTUAL')} {badge_html('PREDICTED')}",
        unsafe_allow_html=True,
    )
    if check_data_ok(df_cand, err_cand, "Chennai Candidates") and check_data_ok(df_sug, err_sug, "Optimization Suggestions"):
        assert df_cand is not None and df_sug is not None
        type_counts = df_sug["type"].value_counts().to_dict()
        n_merge = int(type_counts.get("merge", 0))
        n_split = int(type_counts.get("split", 0))
        n_freq = int(type_counts.get("frequency", 0))
        n_active = len(df_ev) if df_ev is not None else 0

        c1, c2, c3, c4, c5 = st.columns(5)
        render_metric_card(
            c1,
            "Flagged Candidates",
            f"{len(df_cand):,}",
            "PREDICTED",
            delta=f"{100.0 * len(df_cand) / n_active:.2f}% of {n_active:,}" if n_active else None,
        )
        render_metric_card(c2, "Total Suggestions", f"{len(df_sug):,}", "ACTUAL + PREDICTED")
        render_metric_card(c3, "Merge Candidates", f"{n_merge:,}", "ACTUAL + PREDICTED")
        render_metric_card(c4, "Split Candidates", f"{n_split:,}", "ACTUAL + ESTIMATED")
        render_metric_card(c5, "Frequency Candidates", f"{n_freq:,}", "ACTUAL + PREDICTED")

        st.info(
            "**Candidate Flagging Rule:** A route is flagged as `candidate for further investigation` only when "
            "**more than one independent indicator (`indicator_count >= 2` of 5)** triggers simultaneously across: "
            "(1) `DBSCAN_unassigned`, (2) `Far_from_centroid_P95`, (3) `Extreme_trips_vs_peers` (< P10 or > P90 of cluster), "
            "(4) `Long_headway` (> peer P90), and (5) `Unusual_length_or_DQ_flag` (< 0.5 km or > peer P90)."
        )

        ind_dist = (
            df_cand.groupby("indicator_count", as_index=False)["route_id"]
            .count()
            .rename(columns={"indicator_count": "Triggered Indicators", "route_id": "Candidate Routes"})
        )
        ov1, ov2 = st.columns(2)
        with ov1:
            bar_chart(
                ind_dist,
                "Triggered Indicators",
                "Candidate Routes",
                "Flagged Candidates by Indicator Count (>= 2 Rule)",
                "PREDICTED",
                x_label="Independent Indicators Triggered",
                y_label="Flagged Routes",
                y_unit="routes",
            )
        with ov2:
            if df_unsup is not None and not df_unsup.empty:
                st.markdown("**Explicitly Excluded / Unsupported Categories (Missing Required Telemetry):**")
                st.dataframe(df_unsup, width="stretch", hide_index=True)

    st.divider()

    # --- 2. Flagged Routes Evidence Table ---
    st.markdown(
        f"## 2. Flagged Routes & Multi-Indicator Evidence {badge_html('ACTUAL')} {badge_html('PREDICTED')} {badge_html('ESTIMATED')}",
        unsafe_allow_html=True,
    )
    if df_cand is not None and not df_cand.empty:
        f1, f2, f3, f4 = st.columns(4)
        with f1:
            min_ind = st.slider(
                "Minimum Indicators Triggered",
                min_value=int(df_cand["indicator_count"].min()),
                max_value=int(df_cand["indicator_count"].max()),
                value=int(df_cand["indicator_count"].min()),
                key="opt_min_ind",
            )
        with f2:
            km_opts = sorted(df_cand["kmeans_cluster_MODEL_PREDICTION"].dropna().unique().tolist())
            sel_km = st.multiselect("K-Means Cluster", options=km_opts, default=km_opts, key="opt_km_filt")
        with f3:
            db_opts = ["Assigned to Cluster", "Unassigned"]
            sel_db = st.multiselect("DBSCAN Status", options=db_opts, default=db_opts, key="opt_db_filt")
        with f4:
            cand_q = st.text_input("Search route ID / corridor", value="", key="opt_cand_q", help="Filter flagged routes by route ID, code, or corridor.").strip().lower()

        if st.button("Reset filters", key="opt_cand_reset_top", help="Reset all flagged-route filter controls."):
            for k in ["opt_min_ind", "opt_km_filt", "opt_db_filt", "opt_cand_q", "opt_cand_cols"]:
                st.session_state.pop(k, None)
            st.toast("Filters reset", icon="🔄")
            st.rerun()

        cand_f = df_cand[
            (df_cand["indicator_count"] >= min_ind)
            & (df_cand["kmeans_cluster_MODEL_PREDICTION"].isin(sel_km))
        ].copy()
        cand_f["_db_lbl"] = cand_f["is_unassigned_MODEL_PREDICTION"].map(
            lambda x: "Unassigned" if bool(x) else "Assigned to Cluster"
        )
        cand_f = cand_f[cand_f["_db_lbl"].isin(sel_db)].copy()
        if cand_q and not cand_f.empty:
            cand_f = cand_f[
                cand_f["route_id"].astype(str).str.lower().str.contains(cand_q, regex=False)
                | cand_f["route_short_name"].fillna("").astype(str).str.lower().str.contains(cand_q, regex=False)
                | cand_f["route_long_name"].fillna("").astype(str).str.lower().str.contains(cand_q, regex=False)
            ]

        if cand_f.empty:
            render_empty_state(
                "No flagged routes match the selected filters.",
                reset_keys=["opt_min_ind", "opt_km_filt", "opt_db_filt", "opt_cand_q"],
                button_key="opt_cand_reset",
            )
        else:
            ev_cols = [
                "candidate_rank",
                "route_id",
                "route_short_name",
                "route_long_name",
                "kmeans_cluster_MODEL_PREDICTION",
                "dist_to_centroid_MODEL_PREDICTION",
                "dbscan_cluster_MODEL_PREDICTION",
                "trip_count",
                "peer_trips_p10",
                "peer_trips_p90",
                "median_headway_min",
                "route_length_km_ESTIMATE",
                "dq_flag_too_short_lt_0_5km",
                "dq_flag_zero_headway",
                "indicator_count",
                "triggered_indicators",
            ]
            ev_present = [c for c in ev_cols if c in cand_f.columns]
            vis_cand = st.multiselect(
                "Visible evidence columns",
                options=ev_present,
                default=ev_present,
                key="opt_cand_cols",
                help="Show or hide evidence columns in the flagged-routes table.",
            ) or ev_present
            st.caption(f"Showing `{len(cand_f):,}` of `{len(df_cand):,}` flagged investigation routes:")
            st.dataframe(cand_f[vis_cand], width="stretch", hide_index=True)
            st.download_button(
                label="Download Flagged Investigation Candidates CSV",
                data=cand_f[vis_cand].to_csv(index=False).encode("utf-8"),
                file_name="chennai_flagged_candidates_filtered.csv",
                mime="text/csv",
                key="opt_dl_cand",
                on_click=lambda: st.toast("Flagged candidates exported to CSV", icon="📥"),
            )

            inspect_opts = [
                f"{r['route_id']} ({r.get('route_short_name', '')}) — {int(r['indicator_count'])} indicators"
                for _, r in cand_f.head(200).iterrows()
            ]
            chosen_cand = st.selectbox(
                "Inspect Flagged Route Detail Card (top 200 shown)",
                options=inspect_opts,
                key="opt_cand_detail_sel",
            )
            render_route_detail_card(
                cand_f.iloc[inspect_opts.index(chosen_cand)],
                key_prefix="opt_cand_detail",
            )

    st.divider()

    # Tabs for the 3 Optimization Screening Categories
    tab_m, tab_s, tab_f = st.tabs(
        [
            "Route Merging (Pairs)",
            "Route Splitting",
            "Trip Frequency Adjustment (ACTUAL vs SIMULATED)",
        ]
    )

    # --- 3. Route Merging ---
    with tab_m:
        st.markdown(
            f"### Route Merging Candidates {badge_html('ACTUAL')} {badge_html('PREDICTED')} {badge_html('ESTIMATED')} {badge_html('SIMULATED')}",
            unsafe_allow_html=True,
        )
        df_m, err_m = load_dataset("chennai_merge_detail")
        df_cl, _ = load_dataset("sim_change_log")
        if check_data_ok(df_m, err_m, "Merge Candidates Detail"):
            assert df_m is not None
            merge_df = df_m.copy()
            merge_df["combined_len_km_ESTIMATE"] = (
                merge_df["len_km_1_ESTIMATE"].fillna(0) + merge_df["len_km_2_ESTIMATE"].fillna(0)
            ).round(2)

            if df_ev is not None and {"route_id", "first_departure_hour", "last_departure_hour", "service_span_hours"}.issubset(df_ev.columns):
                hrs = df_ev[["route_id", "first_departure_hour", "last_departure_hour", "service_span_hours"]].copy()
                hrs["op_hours"] = hrs.apply(
                    lambda r: f"{int(r['first_departure_hour']):02d}:00–{int(r['last_departure_hour']):02d}:00 ({r['service_span_hours']:.1f}h)"
                    if pd.notna(r["first_departure_hour"]) and pd.notna(r["last_departure_hour"])
                    else "N/A",
                    axis=1,
                )
                h_map = dict(zip(hrs["route_id"], hrs["op_hours"]))
                merge_df["op_hours_1"] = merge_df["route_id_1"].map(h_map).fillna("N/A")
                merge_df["op_hours_2"] = merge_df["route_id_2"].map(h_map).fillna("N/A")

            m_cl_opts = sorted(merge_df["kmeans_cluster_PRED"].dropna().unique().tolist())
            mc1, mc2 = st.columns(2)
            with mc1:
                sel_m_cl = st.multiselect("Filter pairs by K-Means Cluster", options=m_cl_opts, default=m_cl_opts, key="opt_m_cl")
            with mc2:
                min_jac = st.slider("Minimum Stop-Overlap Jaccard", min_value=0.70, max_value=1.0, value=0.70, step=0.05, key="opt_m_jac")

            m_filt = merge_df[
                (merge_df["kmeans_cluster_PRED"].isin(sel_m_cl))
                & (merge_df["jaccard_similarity"] >= min_jac)
            ].copy()

            if m_filt.empty:
                render_empty_state(
                    "No merge candidate pairs match the selected cluster and Jaccard threshold.",
                    reset_keys=["opt_m_cl", "opt_m_jac"],
                    button_key="opt_m_reset",
                )
            else:
                st.caption(f"Candidate overlapping route pairs (`{len(m_filt):,}` shown):")
                st.dataframe(m_filt, width="stretch", hide_index=True)

                pair_labels = [
                    f"{r['route_id_1']} ({r['short_name_1']}) + {r['route_id_2']} ({r['short_name_2']}) | Jaccard={r['jaccard_similarity']:.2f}"
                    for _, r in m_filt.iterrows()
                ]
                chosen_pair = st.selectbox("Inspect Merge Candidate Pair", options=pair_labels, key="opt_m_pair")
                prow = m_filt.iloc[pair_labels.index(chosen_pair)]

                pm1, pm2, pm3, pm4 = st.columns(4)
                render_metric_card(
                    pm1,
                    "Shared Stops (Jaccard)",
                    f"{int(prow['shared_stops'])} stops ({prow['jaccard_similarity']:.2f})",
                    "ACTUAL",
                    delta=f"Route1: {int(prow['stops_1'])} | Route2: {int(prow['stops_2'])}",
                )
                render_metric_card(
                    pm2,
                    "Combined Est. Length",
                    f"{prow['combined_len_km_ESTIMATE']:.2f} km",
                    "ESTIMATED",
                    delta=f"{prow['len_km_1_ESTIMATE']:.1f} + {prow['len_km_2_ESTIMATE']:.1f} km",
                )
                render_metric_card(
                    pm3,
                    "Operating Hours (R1 | R2)",
                    f"{safe_str(prow.get('op_hours_1'), 'N/A').split(' ')[0]} | {safe_str(prow.get('op_hours_2'), 'N/A').split(' ')[0]}",
                    "ACTUAL",
                )
                render_metric_card(
                    pm4,
                    "Trips (R1 + R2)",
                    f"{int(prow['trips_1_ACTUAL'])} + {int(prow['trips_2_ACTUAL'])}",
                    "ACTUAL",
                    delta=f"Cluster {int(prow['kmeans_cluster_PRED'])}",
                )

                if df_cl is not None:
                    sim_match = df_cl[
                        (df_cl["change_type"] == "merge")
                        & (
                            df_cl["source_route_id"].astype(str).str.contains(str(prow["route_id_1"]), regex=False)
                            | df_cl["source_route_id"].astype(str).str.contains(str(prow["route_id_2"]), regex=False)
                        )
                    ]
                    if not sim_match.empty:
                        st.markdown(f"**Simulation Log Entry (`SIMULATED`):** `{sim_match.iloc[0]['rule_applied']}`")

                if df_ev is not None:
                    r1_ev = df_ev[df_ev["route_id"].astype(str) == str(prow["route_id_1"])]
                    if not r1_ev.empty:
                        render_route_detail_card(r1_ev.iloc[0], key_prefix="opt_merge_r1")

                st.info(
                    "**Pair Stop Coordinates Note:** Exact per-route stop-sequence lists (`stop_id` order) live inside raw "
                    "`NEW CITY/GTFS/stop_times.txt` (`1.36M` rows, excluded from dashboard runtime), so individual pair stop maps "
                    "cannot be plotted without raw GTFS computation."
                )

            with st.expander("Pre-rendered Merge & Split Topology Diagram"):
                render_image_safe(BASE_DIR / "visualizations/inference/phase6_merge_and_split_topology.png", "Module 6: Merge & Split Topology Overview", "ACTUAL")

            st.markdown(
                """
                **Pre-Decision Checklist (Mandatory Before Operational Merging):**
                - **Passenger Demand & OD Flows:** Verify ridership volume and origin-destination matrices on non-shared terminal segments.
                - **Vehicle Capacity & Load Factors:** Confirm combined headways will not create onboard overloading on peak departures.
                - **End-to-End Travel Time & Signal Delays:** Check actual GPS/AVL running times and layover turnarounds.
                - **Branch & Regulatory Requirements:** Confirm slightly divergent spurs are not serving distinct civic destinations or depot pull-out obligations.
                """
            )

    # --- 4. Route Splitting ---
    with tab_s:
        st.markdown(
            f"### Route Splitting Candidates {badge_html('ACTUAL')} {badge_html('ESTIMATED')} {badge_html('PREDICTED')}",
            unsafe_allow_html=True,
        )
        df_sp, err_sp = load_dataset("chennai_split_detail")
        df_stops, _ = load_dataset("sim_baseline_stops")
        if err_sp is not None:
            st.warning(f"Split candidates file error: {err_sp}")
        elif df_sp is None or df_sp.empty:
            st.info("No route splitting candidates are present in the saved Module 6 output (`split_candidates_detail.csv` is empty).")
        else:
            st.caption(
                f"Identified **`{len(df_sp):,}`** long-corridor routes (`route_length_km_ESTIMATE` & high `stop_count_ACTUAL`) "
                "passing through high-connectivity interchange hubs (`split_hub_stop_name`):"
            )
            st.dataframe(df_sp, width="stretch", hide_index=True)

            sp_opts = [
                f"{r['route_id']} ({r['short_name']}) — {r['route_length_km_ESTIMATE']:.1f} km [ESTIMATED], {int(r['stop_count_ACTUAL'])} stops -> Hub: {r['split_hub_stop_name']}"
                for _, r in df_sp.iterrows()
            ]
            chosen_sp = st.selectbox("Inspect Split Candidate Route", options=sp_opts, key="opt_sp_sel")
            srow = df_sp.iloc[sp_opts.index(chosen_sp)]

            sp1, sp2, sp3, sp4 = st.columns(4)
            render_metric_card(sp1, "Route Length", f"{srow['route_length_km_ESTIMATE']:.2f} km", "ESTIMATED")
            render_metric_card(sp2, "Physical Stops", f"{int(srow['stop_count_ACTUAL'])} stops", "ACTUAL")
            render_metric_card(sp3, "Hub Position", f"Stop {srow['split_hub_seq_pos']}", "ACTUAL")
            render_metric_card(
                sp4,
                "Intersecting Routes at Hub",
                f"{int(srow['split_hub_intersecting_routes'])}",
                "ACTUAL",
                delta=str(srow["split_hub_stop_name"]),
            )

            _render_split_hub_map(df_stops, str(srow["split_hub_stop_id"]), str(srow["split_hub_stop_name"]))

            st.info(
                "**Route Splitting Limitations:** Static GTFS schedules do **not** capture end-to-end passenger journeys, "
                "through-rider vs. local-rider splits, fare-collection transfer penalties, or terminal layover bay space at the split hub."
            )

    # --- 5. Trip Frequency Adjustment (ACTUAL vs SIMULATED) ---
    with tab_f:
        st.markdown(
            f"### Trip Frequency Adjustment Candidates {badge_html('ACTUAL')} {badge_html('SIMULATED')}",
            unsafe_allow_html=True,
        )
        df_fr, err_fr = load_dataset("chennai_frequency_detail")
        df_base, err_b = load_dataset("sim_baseline_features")
        df_simf, err_sf = load_dataset("sim_routes_frequency")

        if not check_data_ok(df_fr, err_fr, "Frequency Candidates Detail"):
            return
        assert df_fr is not None

        if df_base is None or df_simf is None:
            st.warning(f"Simulation comparison route files unavailable ({err_b or err_sf}). Showing candidate details only.")
            st.dataframe(df_fr, width="stretch", hide_index=True)
            return

        base_sub = df_base[
            ["route_id", "trip_count", "median_headway_min", "trips_morning", "trips_afternoon", "trips_evening", "trips_night"]
        ].rename(
            columns={
                "trip_count": "trips_ACTUAL",
                "median_headway_min": "headway_ACTUAL",
                "trips_morning": "morning_ACTUAL",
                "trips_afternoon": "afternoon_ACTUAL",
                "trips_evening": "evening_ACTUAL",
                "trips_night": "night_ACTUAL",
            }
        )
        sim_sub = df_simf[
            ["route_id", "trip_count", "median_headway_min", "trips_morning", "trips_afternoon", "trips_evening", "trips_night"]
        ].rename(
            columns={
                "trip_count": "trips_SIMULATED",
                "median_headway_min": "headway_SIMULATED",
                "trips_morning": "morning_SIMULATED",
                "trips_afternoon": "afternoon_SIMULATED",
                "trips_evening": "evening_SIMULATED",
                "trips_night": "night_SIMULATED",
            }
        )

        freq_comp = df_fr.merge(base_sub, on="route_id", how="left").merge(sim_sub, on="route_id", how="left")
        st.caption(
            f"Showing **`{len(freq_comp):,}`** frequency adjustment candidates comparing **Baseline [`ACTUAL`]** "
            "vs. **Frequency Scenario [`SIMULATED`]** side by side:"
        )
        disp_cols = [
            "route_id",
            "short_name",
            "long_name",
            "kmeans_cluster_PRED",
            "trips_ACTUAL",
            "trips_SIMULATED",
            "headway_ACTUAL",
            "headway_SIMULATED",
            "morning_ACTUAL",
            "morning_SIMULATED",
            "afternoon_ACTUAL",
            "afternoon_SIMULATED",
            "evening_ACTUAL",
            "evening_SIMULATED",
            "night_ACTUAL",
            "night_SIMULATED",
            "peer_trips_median",
        ]
        st.dataframe(freq_comp[[c for c in disp_cols if c in freq_comp.columns]], width="stretch", hide_index=True)

        fr_opts = [
            f"{r['route_id']} ({r['short_name']}) — {int(r['trips_ACTUAL'])} -> {int(r['trips_SIMULATED'])} trips"
            if pd.notna(r["trips_ACTUAL"]) and pd.notna(r["trips_SIMULATED"])
            else f"{r['route_id']} ({r['short_name']})"
            for _, r in freq_comp.iterrows()
        ]
        chosen_fr = st.selectbox("Inspect Route Baseline (ACTUAL) vs Proposed (SIMULATED)", options=fr_opts, key="opt_fr_sel")
        frow = freq_comp.iloc[fr_opts.index(chosen_fr)]

        fc1, fc2, fc3, fc4 = st.columns(4)
        render_metric_card(fc1, "Trips (Existing)", f"{int(frow['trips_ACTUAL']):,}" if pd.notna(frow["trips_ACTUAL"]) else "N/A", "ACTUAL")
        render_metric_card(fc2, "Trips (Proposed)", f"{int(frow['trips_SIMULATED']):,}" if pd.notna(frow["trips_SIMULATED"]) else "N/A", "SIMULATED")
        render_metric_card(fc3, "Headway (Existing)", f"{float(frow['headway_ACTUAL']):.1f} min" if pd.notna(frow["headway_ACTUAL"]) else "N/A", "ACTUAL")
        render_metric_card(fc4, "Headway (Proposed)", f"{float(frow['headway_SIMULATED']):.1f} min" if pd.notna(frow["headway_SIMULATED"]) else "N/A", "SIMULATED")

        period_chart_rows = []
        for p_name, p_key in [("Morning", "morning"), ("Afternoon", "afternoon"), ("Evening", "evening"), ("Night", "night")]:
            period_chart_rows.append(
                {
                    "Period": p_name,
                    "Version": "Existing (ACTUAL)",
                    "Trips": safe_float(frow.get(f"{p_key}_ACTUAL"), 0.0),
                }
            )
            period_chart_rows.append(
                {
                    "Period": p_name,
                    "Version": "Proposed (SIMULATED)",
                    "Trips": safe_float(frow.get(f"{p_key}_SIMULATED"), 0.0),
                }
            )
        bar_chart(
            pd.DataFrame(period_chart_rows),
            "Period",
            "Trips",
            f"Existing [ACTUAL] vs Proposed [SIMULATED] Trips by Period — {frow['route_id']}",
            "SIMULATED",
            x_label="Time Period",
            y_label="Scheduled Trips",
            y_unit="trips",
            color_col="Version",
        )

        with st.expander("Pre-rendered Frequency Peer Comparison Chart"):
            render_image_safe(BASE_DIR / "visualizations/inference/phase6_frequency_peer_comparison.png", "Module 6: Frequency Candidates vs. Cluster Peers", "PREDICTED")


def render_optimization_placeholder() -> None:
    """Backward-compatible alias pointing to the full Phase 7 Route Optimization page."""
    render_optimization_page()
