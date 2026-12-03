"""
Clustering Results page (Module 7 — Phase 5).

Visualizes saved K-Means (K=5) and DBSCAN (eps=1.0, min_samples=10) results across
the 8 training cities and out-of-sample inference outputs on unseen Chennai MTC.
All values originate from saved results/models without retraining.
"""

from __future__ import annotations

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

from modules.data_loader import (
    BASE_DIR,
    load_combined_model_features,
    load_dataset,
)
from modules.data_validation import (
    TRAINING_CITIES,
    UNSEEN_CITY,
    badge_html,
    check_data_ok,
    city_role_badge,
    format_city_name,
    render_metric_card,
)
from modules.ui_components import (
    neumorphic_card,
    render_empty_state,
    render_how_to_read,
    section_header,
)
from modules.visualizations import bar_chart, line_chart, render_image_safe, style_soft_altair


@st.cache_data(show_spinner=False)
def _compute_train_fitted_pca(
    x_train_df: pd.DataFrame, x_chennai_df: pd.DataFrame | None = None
) -> tuple[pd.DataFrame, pd.DataFrame | None, list[float]]:
    """
    Fit 2D PCA strictly on the training preprocessed feature matrix using NumPy SVD
    (read-only visualization projection, avoiding runtime sklearn C-extension imports)
    and project both training routes and optional Chennai routes.
    """
    feat_cols = [c for c in x_train_df.columns if c != "city"]
    tr_mat = x_train_df[feat_cols].to_numpy(dtype="float64")
    mu = tr_mat.mean(axis=0)
    tr_centered = tr_mat - mu
    _, s, vt = np.linalg.svd(tr_centered, full_matrices=False)
    comps = vt[:2].T
    total_var = float((s**2).sum()) or 1.0
    evr = [round(100.0 * float(s[0] ** 2) / total_var, 1), round(100.0 * float(s[1] ** 2) / total_var, 1)]

    tr_proj = pd.DataFrame(tr_centered @ comps, columns=["PC1", "PC2"])
    ch_proj = None
    if x_chennai_df is not None and not x_chennai_df.empty:
        ch_mat = x_chennai_df[feat_cols].to_numpy(dtype="float64") - mu
        ch_proj = pd.DataFrame(ch_mat @ comps, columns=["PC1", "PC2"])
    return tr_proj, ch_proj, evr


def _stratified_sample(df: pd.DataFrame, group_col: str, max_rows: int = 2500) -> pd.DataFrame:
    """Deterministically sample up to max_rows across groups so Altair stays fast."""
    if len(df) <= max_rows:
        return df.copy()
    frac = max_rows / len(df)
    parts = [
        grp.sample(n=max(1, int(round(len(grp) * frac))), random_state=42)
        for _, grp in df.groupby(group_col, sort=True)
    ]
    return pd.concat(parts, ignore_index=True).head(max_rows)


def _render_pca_scatter(
    df_pts: pd.DataFrame,
    color_col: str,
    title: str,
    tag: str,
    evr: list[float],
    tooltip_cols: list[str],
    selectable_key: str | None = None,
):
    """Render an interactive 2D PCA Altair scatter plot with legend toggle & optional click selection."""
    st.markdown(f"{badge_html(tag)} **{title}**", unsafe_allow_html=True)
    sampled = _stratified_sample(df_pts, color_col, max_rows=2800)
    leg = alt.selection_point(fields=[color_col], bind="legend")
    params = [leg]
    if selectable_key:
        pick_fields = [c for c in ["route_id", "city", color_col] if c in sampled.columns]
        params.append(alt.selection_point(name="pick", on="click", fields=pick_fields))
    chart = style_soft_altair(
        alt.Chart(sampled, title=f"{title} (stratified display of {len(sampled):,} of {len(df_pts):,} routes)")
        .mark_circle(size=44)
        .add_params(*params)
        .encode(
            x=alt.X("PC1:Q", title=f"Principal Component 1 ({evr[0]}% var)"),
            y=alt.Y("PC2:Q", title=f"Principal Component 2 ({evr[1]}% var)"),
            color=alt.Color(f"{color_col}:N", title=color_col),
            opacity=alt.condition(leg, alt.value(0.82), alt.value(0.12)),
            tooltip=[c for c in tooltip_cols if c in sampled.columns],
        )
        .interactive()
        .properties(height=390)
    )
    if selectable_key:
        ev = st.altair_chart(chart, width="stretch", key=selectable_key, on_select="rerun")
        st.caption("Interactive PCA: click a point to inspect its cluster/route, click legend to highlight, double-click to reset view.")
        return ev
    st.altair_chart(chart, width="stretch")
    return None


def _render_kmeans_training_tab(
    df_feat: pd.DataFrame | None,
    pca_train: pd.DataFrame | None,
    evr: list[float],
) -> None:
    """Render K-Means K-selection, PCA, city composition, original-unit profiles & filter."""
    st.markdown(city_role_badge("ahmedabad"), unsafe_allow_html=True)

    # 1. K-Selection Evidence
    st.markdown(f"### 1. K-Selection Evidence (K = 2 to 10) {badge_html('PREDICTED')}", unsafe_allow_html=True)
    df_kcomp, err_kc = load_dataset("kmeans_k_comparison")
    if check_data_ok(df_kcomp, err_kc, "K-Means K Comparison (results/kmeans_k_comparison.csv)"):
        assert df_kcomp is not None
        c1, c2, c3 = st.columns(3)
        with c1:
            line_chart(
                df_kcomp, "K", "Inertia", "Elbow Curve (Inertia vs. K)", "PREDICTED",
                x_label="Number of Clusters (K)", y_label="Within-Cluster SSE (Inertia)",
            )
        with c2:
            line_chart(
                df_kcomp, "K", "Silhouette", "Silhouette Score vs. K", "PREDICTED",
                x_label="Number of Clusters (K)", y_label="Silhouette Score",
            )
        with c3:
            line_chart(
                df_kcomp, "K", "Davies_Bouldin", "Davies-Bouldin Index vs. K", "PREDICTED",
                x_label="Number of Clusters (K)", y_label="Davies-Bouldin Index",
            )
        st.dataframe(df_kcomp, width="stretch", hide_index=True)

    with st.expander("Pre-rendered Module 5 K-Selection Chart"):
        render_image_safe(
            BASE_DIR / "visualizations/models/kmeans_k_evaluation_metrics.png",
            "Module 5: K-Means K=2..10 Evaluation Metrics",
            "PREDICTED",
        )

    st.divider()

    # 2. Final Assignments (K = 5), PCA, Size & City Distribution
    df_ka, err_ka = load_dataset("kmeans_assignments")
    if not check_data_ok(df_ka, err_ka, "Training K-Means Assignments"):
        return
    assert df_ka is not None

    joined = df_ka.copy()
    if df_feat is not None:
        joined = joined.merge(
            df_feat[
                [
                    "city", "route_id", "route_short_name", "route_long_name",
                    "trip_count", "stop_count", "route_length_km", "length_method",
                    "median_headway_min", "service_span_hours",
                    "trips_morning", "trips_afternoon", "trips_evening", "trips_night",
                ]
            ],
            on=["city", "route_id"],
            how="left",
        )
    joined["cluster_str"] = joined["cluster"].map(lambda v: f"Cluster {int(v)}")

    st.markdown(f"### 2. Final Cluster Assignments (K = 5) & PCA Projection {badge_html('PREDICTED')}", unsafe_allow_html=True)
    p1, p2 = st.columns([1.2, 1])
    with p1:
        if pca_train is not None and len(pca_train) == len(df_ka):
            pca_df = pca_train.copy()
            pca_df["city"] = df_ka["city"].values
            pca_df["route_id"] = df_ka["route_id"].values
            pca_df["cluster"] = joined["cluster_str"].values
            pca_ev = _render_pca_scatter(
                pca_df,
                color_col="cluster",
                title="Training Routes PCA Projection Colored by K-Means Cluster",
                tag="PREDICTED",
                evr=evr,
                tooltip_cols=["city", "route_id", "cluster", "PC1", "PC2"],
                selectable_key="pca_km_train_pick",
            )
            if pca_ev and getattr(pca_ev, "selection", None):
                picked = pca_ev.selection.get("pick", [])
                if picked and isinstance(picked, list):
                    pt = picked[0]
                    st.info(
                        f"**Selected PCA Point:** Route `{pt.get('route_id', 'N/A')}` "
                        f"({pt.get('city', 'N/A')}) — `{pt.get('cluster', 'N/A')}`"
                    )
    with p2:
        render_image_safe(
            BASE_DIR / "visualizations/models/kmeans_pca_scatter.png",
            "Module 5 Pre-rendered K-Means PCA Scatter",
            "PREDICTED",
        )

    size_df = (
        joined.groupby("cluster_str", as_index=False)["route_id"]
        .count()
        .rename(columns={"cluster_str": "Cluster", "route_id": "Route Count"})
    )
    size_df["Share (%)"] = (100.0 * size_df["Route Count"] / len(joined)).round(2)

    city_comp = (
        joined.groupby(["city", "cluster_str"], as_index=False)["route_id"]
        .count()
        .rename(columns={"route_id": "route_count"})
    )
    city_comp["city_display"] = city_comp["city"].map(format_city_name)

    sc1, sc2 = st.columns(2)
    with sc1:
        bar_chart(
            size_df, "Cluster", "Route Count", "K-Means Cluster Sizes (8 Training Cities)",
            "PREDICTED", x_label="Cluster", y_label="Active Routes", y_unit="routes",
        )
    with sc2:
        bar_chart(
            city_comp, "city_display", "route_count", "Per-City K-Means Cluster Composition",
            "PREDICTED", x_label="City", y_label="Active Routes", y_unit="routes", color_col="cluster_str",
        )

    with st.expander("Pre-rendered Cluster Size, City Composition & Feature Boxplots"):
        cp1, cp2 = st.columns(2)
        with cp1:
            render_image_safe(BASE_DIR / "visualizations/models/kmeans_cluster_by_city_composition.png", "Module 5: Cluster Composition by City", "PREDICTED")
        with cp2:
            render_image_safe(BASE_DIR / "visualizations/models/kmeans_cluster_profiles_bar.png", "Module 5: K-Means Cluster Profiles Bar", "PREDICTED")

    st.divider()

    # 3. Original-Unit Cluster Profiles + Cluster Filter
    st.markdown(
        f"### 3. Cluster Profiles (Original Units) & Interactive Filter "
        f"{badge_html('ACTUAL')} {badge_html('ESTIMATED')} {badge_html('PREDICTED')}",
        unsafe_allow_html=True,
    )
    orig_cols = [
        "trip_count", "stop_count", "route_length_km", "median_headway_min",
        "service_span_hours", "trips_morning", "trips_evening", "trips_night",
    ]
    present_orig = [c for c in orig_cols if c in joined.columns]
    if present_orig:
        prof = joined.groupby("cluster_str", as_index=False)[present_orig].median().round(2)
        prof = prof.merge(size_df[["Cluster", "Route Count", "Share (%)"]], left_on="cluster_str", right_on="Cluster").drop(columns=["Cluster"])
        st.caption("Table reports **median** values in original GTFS units (`route_length_km` mixes `ACTUAL` shape and `ESTIMATED` stop-chord km):")
        st.dataframe(prof, width="stretch", hide_index=True)

    avail_clusters = sorted(joined["cluster_str"].unique().tolist())
    cf1, cf2 = st.columns([3, 1])
    with cf1:
        sel_clusters = st.multiselect(
            "Filter by K-Means Cluster(s) [PREDICTED]",
            options=avail_clusters,
            default=avail_clusters,
            key="cl_km_filter",
            help="Select one or more K-Means scheduled-service groups to inspect and compare.",
        )
    with cf2:
        st.write("")
        if st.button("Reset filters", key="cl_km_reset_top", help="Restore all K-Means clusters."):
            st.session_state.pop("cl_km_filter", None)
            st.toast("Cluster filters reset", icon="🔄")
            st.rerun()
    if not sel_clusters:
        render_empty_state(
            "No K-Means clusters are selected. Choose at least one cluster or reset filters.",
            reset_keys=["cl_km_filter"],
            button_key="cl_km_reset",
        )
        return

    sub_km = joined[joined["cluster_str"].isin(sel_clusters)].copy()
    if present_orig:
        metric_pick = st.selectbox(
            "Compare selected clusters by original-unit metric",
            options=present_orig,
            key="cl_km_metric",
        )
        m_tag = "ESTIMATED" if metric_pick == "route_length_km" else "ACTUAL"
        comp_stats = sub_km.groupby("cluster_str", as_index=False)[metric_pick].agg(["mean", "median"]).reset_index()
        comp_stats["median"] = comp_stats["median"].round(2)
        comp_stats["mean"] = comp_stats["mean"].round(2)
        c_bar1, c_bar2 = st.columns(2)
        with c_bar1:
            bar_chart(
                comp_stats, "cluster_str", "median", f"Cluster Median {metric_pick} (Original Units)",
                m_tag, x_label="Cluster", y_label=f"Median {metric_pick}",
            )
        with c_bar2:
            bar_chart(
                comp_stats, "cluster_str", "mean", f"Cluster Mean {metric_pick} (Original Units)",
                m_tag, x_label="Cluster", y_label=f"Mean {metric_pick}",
            )

    st.caption(f"Routes in selected cluster(s): `{len(sub_km):,}` (showing up to 400 rows):")
    show_cols = [c for c in ["city", "route_id", "route_short_name", "cluster_str", "trip_count", "stop_count", "route_length_km", "length_method", "median_headway_min", "service_span_hours"] if c in sub_km.columns]
    st.dataframe(sub_km[show_cols].head(400), width="stretch", hide_index=True)
    st.download_button(
        label="Download Selected Cluster Routes CSV",
        data=sub_km[show_cols].to_csv(index=False).encode("utf-8"),
        file_name="training_kmeans_selected_clusters.csv",
        mime="text/csv",
        key="cl_km_dl",
        on_click=lambda: st.toast("Cluster routes exported to CSV", icon="📥"),
    )


def _render_dbscan_training_tab(
    df_feat: pd.DataFrame | None,
    pca_train: pd.DataFrame | None,
    evr: list[float],
) -> None:
    """Render DBSCAN 27-run grid, chosen model metrics, PCA noise view, and noise table."""
    st.markdown(city_role_badge("ahmedabad"), unsafe_allow_html=True)

    st.markdown(f"### 1. DBSCAN Parameter Grid Search (27 Runs) {badge_html('PREDICTED')}", unsafe_allow_html=True)
    df_grid, err_g = load_dataset("dbscan_parameter_grid")
    if check_data_ok(df_grid, err_g, "DBSCAN Parameter Grid"):
        assert df_grid is not None
        df_grid_plot = df_grid.copy()
        df_grid_plot["min_samples_str"] = "min_samples=" + df_grid_plot["min_samples"].astype(str)
        g1, g2 = st.columns(2)
        with g1:
            line_chart(
                df_grid_plot, "eps", "noise_percent", "DBSCAN Noise % vs. eps across min_samples",
                "PREDICTED", x_label="Neighborhood Radius (eps)", y_label="Noise Routes", y_unit="%",
                color_col="min_samples_str",
            )
        with g2:
            line_chart(
                df_grid_plot, "eps", "n_clusters", "DBSCAN Dense Cluster Count vs. eps",
                "PREDICTED", x_label="Neighborhood Radius (eps)", y_label="Dense Clusters Found", y_unit="clusters",
                color_col="min_samples_str",
            )
        st.dataframe(df_grid, width="stretch", hide_index=True)

    with st.expander("Pre-rendered Module 5 DBSCAN Parameter & K-Distance Charts"):
        d1, d2 = st.columns(2)
        with d1:
            render_image_safe(BASE_DIR / "visualizations/models/dbscan_k_distance_plot.png", "Module 5: DBSCAN k-Distance Knee Plot", "PREDICTED")
        with d2:
            render_image_safe(BASE_DIR / "visualizations/models/dbscan_parameter_grid_curves.png", "Module 5: DBSCAN Grid Sensitivity Curves", "PREDICTED")

    st.divider()

    df_db, err_db = load_dataset("dbscan_assignments")
    if not check_data_ok(df_db, err_db, "Training DBSCAN Assignments"):
        return
    assert df_db is not None

    n_total = len(df_db)
    n_noise = int((df_db["dbscan_cluster"] == -1).sum())
    noise_pct = 100.0 * n_noise / n_total
    n_clusters_found = int(df_db.loc[df_db["dbscan_cluster"] >= 0, "dbscan_cluster"].nunique())

    st.markdown(f"### 2. Chosen Model (`eps = 1.0`, `min_samples = 10`) & Noise Analysis {badge_html('PREDICTED')}", unsafe_allow_html=True)
    m1, m2, m3, m4 = st.columns(4)
    render_metric_card(m1, "Chosen Parameters", "eps=1.0 | min_samples=10", "PREDICTED")
    render_metric_card(m2, "Dense Clusters Found", f"{n_clusters_found}", "PREDICTED")
    render_metric_card(m3, "Noise Routes (-1)", f"{n_noise:,}", "PREDICTED")
    render_metric_card(m4, "Noise Share", f"{noise_pct:.2f}%", "PREDICTED")

    st.info("**Interpretation Note:** noise = unusual scheduled-service pattern, not necessarily an incorrect route.")

    cnt_df = (
        df_db.groupby("dbscan_cluster", as_index=False)["route_id"]
        .count()
        .rename(columns={"dbscan_cluster": "DBSCAN Label", "route_id": "Route Count"})
        .sort_values("DBSCAN Label")
    )
    cnt_df["Label Type"] = cnt_df["DBSCAN Label"].map(lambda c: "Noise (-1)" if c == -1 else f"Cluster {c}")
    bar_chart(
        cnt_df, "Label Type", "Route Count", "DBSCAN Cluster & Noise Route Counts (Training Cities)",
        "PREDICTED", x_label="DBSCAN Cluster / Noise", y_label="Active Routes", y_unit="routes",
    )

    p1, p2 = st.columns([1.2, 1])
    with p1:
        if pca_train is not None and len(pca_train) == len(df_db):
            pca_db = pca_train.copy()
            pca_db["city"] = df_db["city"].values
            pca_db["route_id"] = df_db["route_id"].values
            pca_db["dbscan_group"] = df_db["dbscan_cluster"].map(lambda c: "Noise (-1)" if c == -1 else f"Cluster {int(c)}")
            _render_pca_scatter(
                pca_db,
                color_col="dbscan_group",
                title="Training Routes PCA Projection (Noise -1 Highlighted)",
                tag="PREDICTED",
                evr=evr,
                tooltip_cols=["city", "route_id", "dbscan_group", "PC1", "PC2"],
            )
    with p2:
        render_image_safe(BASE_DIR / "visualizations/models/dbscan_pca_scatter.png", "Module 5 Pre-rendered DBSCAN PCA Scatter", "PREDICTED")

    noise_routes = df_db[df_db["dbscan_cluster"] == -1].copy()
    if df_feat is not None:
        noise_routes = noise_routes.merge(
            df_feat[["city", "route_id", "route_short_name", "trip_count", "stop_count", "route_length_km", "length_method", "median_headway_min", "service_span_hours", "trips_night"]],
            on=["city", "route_id"],
            how="left",
        )
    st.markdown(f"**Noise Routes (`dbscan_cluster == -1`) Feature Table (`{len(noise_routes):,}` routes):**")
    st.dataframe(noise_routes.head(400), width="stretch", hide_index=True)


def _render_chennai_unseen_tab(
    pca_train: pd.DataFrame | None,
    pca_chennai: pd.DataFrame | None,
    evr: list[float],
) -> None:
    """Render Module 6 unseen Chennai MTC clustering inference & distribution checks."""
    st.markdown(city_role_badge(UNSEEN_CITY), unsafe_allow_html=True)

    # 1. Range & Distribution Shift Check Warning
    st.markdown(
        f"### 1. Feature Range & Distribution Shift Check (Train vs. Chennai) "
        f"{badge_html('ACTUAL')} {badge_html('ESTIMATED')}",
        unsafe_allow_html=True,
    )
    df_shift, err_sh = load_dataset("chennai_dist_comparison")
    if check_data_ok(df_shift, err_sh, "Feature Distribution Comparison"):
        assert df_shift is not None
        flagged_shift = df_shift[df_shift["flag"] != "In Range"]
        out_mm = int((df_shift["out_minmax_pct"] > 0).sum())
        if not flagged_shift.empty or out_mm > 0:
            shift_list = ", ".join(
                f"`{r['feature']}` ({r['beyond_3sd_pct']:.2f}% >3 SD / {r['flag']})"
                for _, r in flagged_shift.iterrows()
            )
            st.warning(
                f"**Range & Tail-Shift Warning (From Saved Check):** While `{out_mm}` features exceed the raw "
                f"training `[min, max]` envelope (`0.00%` out of min/max), **{len(flagged_shift)} of 12** "
                f"preprocessed features show significant tail/prevalence shift relative to the 8 training cities: {shift_list}."
            )
        st.dataframe(df_shift, width="stretch", hide_index=True)
        with st.expander("Pre-rendered Feature Distribution Shift Chart"):
            render_image_safe(BASE_DIR / "visualizations/inference/phase2_feature_distribution_comparison.png", "Module 6: Train vs. Chennai Feature Distribution Comparison", "ACTUAL")

    st.divider()

    # 2. Chennai K-Means & DBSCAN Predictions
    df_ck, err_ck = load_dataset("chennai_kmeans")
    df_cd, err_cd = load_dataset("chennai_dbscan")
    df_ka, _ = load_dataset("kmeans_assignments")

    st.markdown(f"### 2. Chennai K-Means & DBSCAN Inference Outputs {badge_html('PREDICTED')}", unsafe_allow_html=True)
    if check_data_ok(df_ck, err_ck, "Chennai K-Means Assignments") and check_data_ok(df_cd, err_cd, "Chennai DBSCAN Assignments"):
        assert df_ck is not None and df_cd is not None
        n_ch = len(df_ck)
        n_uncert = int(df_ck["flag_assignment_less_certain"].fillna(False).astype(bool).sum())
        n_unassigned = int(df_cd["is_unassigned_MODEL_PREDICTION"].fillna(False).astype(bool).sum())
        n_assigned_db = n_ch - n_unassigned

        c1, c2, c3, c4 = st.columns(4)
        render_metric_card(c1, "Chennai Active Routes", f"{n_ch:,}", "ACTUAL")
        render_metric_card(
            c2, "K-Means Less Certain", f"{n_uncert:,}", "PREDICTED",
            delta=f"{100.0 * n_uncert / n_ch:.2f}% (far/equidistant)",
        )
        render_metric_card(
            c3, "DBSCAN Assigned", f"{n_assigned_db:,}", "PREDICTED",
            delta=f"{100.0 * n_assigned_db / n_ch:.2f}% within eps=1.0",
        )
        render_metric_card(
            c4, "DBSCAN Unassigned", f"{n_unassigned:,}", "PREDICTED",
            delta=f"{100.0 * n_unassigned / n_ch:.2f}% (> eps=1.0)",
        )

        # PCA View: Training routes faded + Chennai routes highlighted
        st.markdown(f"#### PCA Projection: Training Routes Faded vs. Chennai MTC Highlighted {badge_html('PREDICTED')}", unsafe_allow_html=True)
        if pca_train is not None and pca_chennai is not None and len(pca_chennai) == len(df_ck):
            tr_bg = pca_train.sample(n=min(1800, len(pca_train)), random_state=42).copy()
            tr_bg["source"] = "Training Cities (Faded Baseline)"
            ch_fg = pca_chennai.copy()
            ch_fg["cluster"] = df_ck["kmeans_cluster_MODEL_PREDICTION"].map(lambda c: f"Chennai Cluster {int(c)}")
            ch_fg["route_id"] = df_ck["route_id"].values
            ch_fg["dbscan_status"] = df_cd["dbscan_cluster_MODEL_PREDICTION"].values
            ch_fg["certainty"] = df_ck["assignment_certainty_label"].values
            ch_fg_samp = _stratified_sample(ch_fg, "cluster", max_rows=2000)

            bg_layer = (
                alt.Chart(tr_bg)
                .mark_circle(size=24, opacity=0.14, color="#94A3B8")
                .encode(
                    x=alt.X("PC1:Q", title=f"Principal Component 1 ({evr[0]}% var)"),
                    y=alt.Y("PC2:Q", title=f"Principal Component 2 ({evr[1]}% var)"),
                )
            )
            ch_leg = alt.selection_point(fields=["cluster"], bind="legend")
            ch_pick = alt.selection_point(
                name="pick",
                on="click",
                fields=["route_id", "cluster", "dbscan_status", "certainty"],
            )
            fg_layer = (
                alt.Chart(ch_fg_samp)
                .mark_circle(size=46)
                .add_params(ch_leg, ch_pick)
                .encode(
                    x="PC1:Q",
                    y="PC2:Q",
                    color=alt.Color("cluster:N", title="Chennai K-Means Cluster [PREDICTED]"),
                    opacity=alt.condition(ch_leg, alt.value(0.85), alt.value(0.12)),
                    tooltip=["route_id", "cluster", "dbscan_status", "certainty", "PC1", "PC2"],
                )
            )
            ch_pca_ev = st.altair_chart(
                style_soft_altair(
                    (bg_layer + fg_layer).interactive().properties(
                        title="Out-of-Sample PCA View: Training Space (Gray Background) vs. Chennai (Highlighted)",
                        height=410,
                    )
                ),
                width="stretch",
                key="pca_km_ch_pick",
                on_select="rerun",
            )
            st.caption("Interactive PCA: click a Chennai point to inspect its cluster/DBSCAN status, click legend to filter, double-click to reset view.")
            if ch_pca_ev and getattr(ch_pca_ev, "selection", None):
                picked_ch = ch_pca_ev.selection.get("pick", [])
                if picked_ch and isinstance(picked_ch, list):
                    pt = picked_ch[0]
                    st.info(
                        f"**Selected Chennai Route:** `{pt.get('route_id', 'N/A')}` | "
                        f"`{pt.get('cluster', 'N/A')}` | DBSCAN: `{pt.get('dbscan_status', 'N/A')}` "
                        f"({pt.get('certainty', 'standard')})"
                    )

        # Cluster Distribution Comparison (Training vs Chennai)
        if df_ka is not None:
            tr_dist = (
                df_ka.groupby("cluster", as_index=False)["route_id"].count()
                .rename(columns={"route_id": "train_count"})
            )
            tr_dist["Training Share (%)"] = (100.0 * tr_dist["train_count"] / len(df_ka)).round(2)

            ch_dist = (
                df_ck.groupby("kmeans_cluster_MODEL_PREDICTION", as_index=False)["route_id"].count()
                .rename(columns={"kmeans_cluster_MODEL_PREDICTION": "cluster", "route_id": "chennai_count"})
            )
            ch_dist["Chennai Share (%)"] = (100.0 * ch_dist["chennai_count"] / len(df_ck)).round(2)

            comp_cl = tr_dist.merge(ch_dist, on="cluster", how="outer").fillna(0).sort_values("cluster")
            comp_cl["Cluster"] = comp_cl["cluster"].map(lambda c: f"Cluster {int(c)}")

            melted_comp = comp_cl.melt(
                id_vars=["Cluster"],
                value_vars=["Training Share (%)", "Chennai Share (%)"],
                var_name="Dataset",
                value_name="Share (%)",
            )
            bar_chart(
                melted_comp, "Cluster", "Share (%)",
                "K-Means Cluster Distribution: 8 Training Cities vs. Unseen Chennai MTC",
                "PREDICTED", x_label="K-Means Cluster", y_label="Share of Active Routes",
                y_unit="%", color_col="Dataset",
            )
            st.dataframe(
                comp_cl[["Cluster", "train_count", "Training Share (%)", "chennai_count", "Chennai Share (%)"]],
                width="stretch", hide_index=True,
            )

        # Tables for K-Means and DBSCAN inference on Chennai
        st.markdown(f"#### Chennai Route-Level Model Inference Tables {badge_html('PREDICTED')}", unsafe_allow_html=True)
        t1, t2 = st.columns(2)
        with t1:
            only_uncert = st.checkbox("Show only `flag_assignment_less_certain` K-Means routes", value=False, key="ch_km_uncert")
            ck_view = df_ck[df_ck["flag_assignment_less_certain"].astype(bool)] if only_uncert else df_ck
            st.caption(f"Chennai K-Means rows: `{len(ck_view):,}`")
            st.dataframe(ck_view.head(400), width="stretch", hide_index=True)
        with t2:
            only_unass = st.checkbox("Show only DBSCAN `unassigned` routes", value=False, key="ch_db_unass")
            cd_view = df_cd[df_cd["is_unassigned_MODEL_PREDICTION"].astype(bool)] if only_unass else df_cd
            st.caption(f"Chennai DBSCAN rows: `{len(cd_view):,}`")
            st.dataframe(cd_view.head(400), width="stretch", hide_index=True)

    with st.expander("Pre-rendered Module 6 Chennai PCA & Diagnostic Charts"):
        i1, i2 = st.columns(2)
        with i1:
            render_image_safe(BASE_DIR / "visualizations/inference/phase3_kmeans_pca_scatter.png", "Module 6: Chennai K-Means PCA Scatter", "PREDICTED")
            render_image_safe(BASE_DIR / "visualizations/inference/phase3_kmeans_centroid_distance_hist.png", "Module 6: Centroid Distance Histogram", "PREDICTED")
        with i2:
            render_image_safe(BASE_DIR / "visualizations/inference/phase4_dbscan_pca_scatter.png", "Module 6: Chennai DBSCAN PCA Scatter", "PREDICTED")
            render_image_safe(BASE_DIR / "visualizations/inference/phase4_dbscan_unassigned_feature_profile.png", "Module 6: DBSCAN Unassigned Profile", "PREDICTED")


def render_clustering_page() -> None:
    """Render the complete Phase 5 Clustering Results page."""
    section_header(
        "Clustering Results",
        subtitle="Saved K-Means (K=5) and DBSCAN (eps=1.0, min_samples=10) structure across 8 training cities and unseen Chennai MTC.",
        tags=("PREDICTED", "ACTUAL", "ESTIMATED"),
        usage_hint="Switch between the three tabs to compare training K-Means groups, DBSCAN noise routes, and out-of-sample Chennai assignments.",
    )
    neumorphic_card(
        "Key Takeaway",
        "K-Means partitions the 9,233 active training routes into 5 scheduled-service archetypes, while DBSCAN identifies "
        "16 dense sub-clusters plus 478 noise routes (5.18%). Applied frozen to Chennai MTC (3,934 routes), 19.27% of K-Means "
        "assignments carry uncertainty flags and 13.29% sit beyond DBSCAN eps=1.0 (`unassigned`).",
        tags=("PREDICTED",),
    )
    render_how_to_read(
        "Clustering Results",
        [
            "Switch across the 3 tabs to inspect Training K-Means (`K=5`), Training DBSCAN (`eps=1.0`), and Unseen Chennai MTC.",
            "Click legend items in any chart to isolate clusters, or click points in the PCA scatter to inspect specific routes.",
            "Compare clusters strictly as similar scheduled-service archetypes — never as efficiency rankings.",
        ],
    )
    st.info(
        "**Important Scope Note:** A cluster is a group of routes with similar scheduled-service features. "
        "It is not an efficiency rating, and cluster numbers are not performance rankings."
    )

    df_feat, _ = load_dataset("train_route_features")
    x_tr, err_xtr = load_dataset("train_X_all")
    x_ch, _ = load_dataset("chennai_model_input")

    pca_train = None
    pca_chennai = None
    evr = [0.0, 0.0]
    if err_xtr is None and x_tr is not None:
        pca_train, pca_chennai, evr = _compute_train_fitted_pca(x_tr, x_ch)

    tab_km, tab_db, tab_ch = st.tabs(
        [
            "K-Means (8 Training Cities)",
            "DBSCAN (8 Training Cities)",
            "Unseen City (Chennai MTC)",
        ]
    )
    with tab_km:
        _render_kmeans_training_tab(df_feat, pca_train, evr)
    with tab_db:
        _render_dbscan_training_tab(df_feat, pca_train, evr)
    with tab_ch:
        _render_chennai_unseen_tab(pca_train, pca_chennai, evr)

    with st.expander("Algorithm Comparison Summary (K-Means vs. DBSCAN — results/algorithm_comparison.csv)"):
        df_alg, err_alg = load_dataset("algorithm_comparison")
        if check_data_ok(df_alg, err_alg, "Algorithm Comparison"):
            assert df_alg is not None
            st.dataframe(df_alg, width="stretch", hide_index=True)
            render_image_safe(
                BASE_DIR / "visualizations/models/kmeans_vs_dbscan_comparison.png",
                "Module 5: K-Means vs. DBSCAN Cross-Tab Comparison",
                "PREDICTED",
            )


def render_clustering_placeholder() -> None:
    """Backward-compatible alias pointing to the full Phase 5 Clustering Results page."""
    render_clustering_page()
