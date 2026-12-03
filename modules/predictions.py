"""
Model Predictions page (Module 7 — Phase 6).

Presents Module 5 Random Forest & XGBoost evaluation results on the 8-city
validation split (N = 1,847), explicit target-label definition & leakage audit,
live saved-model inspection (when permitted by the host OS runtime) alongside
saved pre-rendered confusion matrices/feature importances, a compact Chennai MTC
unsupervised prediction summary (K-Means & DBSCAN), and the explicit Module 6
notice explaining why RF/XGBoost were not run on Chennai.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from modules.data_loader import (
    BASE_DIR,
    load_dataset,
    load_joblib_safe,
)
from modules.data_validation import (
    UNSEEN_CITY,
    badge_html,
    check_data_ok,
    city_role_badge,
    render_metric_card,
)
from modules.ui_components import (
    neumorphic_card,
    render_how_to_read,
    render_route_detail_card,
    section_header,
)
from modules.visualizations import bar_chart, heatmap_chart, render_image_safe

CLASS_LABELS = ["Low Planned Service", "Medium Planned Service", "High Planned Service"]


@st.cache_data(show_spinner=False)
def _compute_actual_val_labels() -> tuple[pd.DataFrame | None, str | None]:
    """
    Reconstruct the documented Module 5 ACTUAL target labels (`scheduled_service_level`)
    on the saved 8-city validation split (`route_lookup_val.csv` + `route_features.csv`)
    using within-city trip_count tertiles (33.3rd and 66.7th percentiles).
    """
    df_feat, e1 = load_dataset("train_route_features")
    df_lk_val, e2 = load_dataset("train_lookup_val")
    if e1 or e2 or df_feat is None or df_lk_val is None:
        return None, e1 or e2 or "Missing route features or validation lookup."

    active = df_feat[df_feat["trip_count"] > 0].copy()
    q33 = active.groupby("city")["trip_count"].transform(lambda s: s.quantile(0.333))
    q67 = active.groupby("city")["trip_count"].transform(lambda s: s.quantile(0.667))

    conds = [
        active["trip_count"] <= q33,
        (active["trip_count"] > q33) & (active["trip_count"] <= q67),
        active["trip_count"] > q67,
    ]
    active["actual_service_code"] = np.select(conds, [0, 1, 2], default=1)
    active["actual_service_level"] = active["actual_service_code"].map(
        {0: CLASS_LABELS[0], 1: CLASS_LABELS[1], 2: CLASS_LABELS[2]}
    )

    cols_keep = [
        "city",
        "route_id",
        "route_short_name",
        "route_long_name",
        "trip_count",
        "stop_count",
        "route_length_km",
        "length_method",
        "service_span_hours",
        "first_departure_hour",
        "actual_service_code",
        "actual_service_level",
    ]
    merged = df_lk_val[["route_id", "city"]].merge(
        active[cols_keep], on=["city", "route_id"], how="left"
    )
    return merged, None


def _try_live_saved_model_inference() -> tuple[dict | None, str]:
    """
    Check for optional pre-exported validation predictions (`results/classification_val_predictions.csv`)
    or live scoring support. Avoids blocking the UI thread on `joblib.load` when
    `xgboost` is absent or host Application Control blocks `sklearn`/`scipy` DLLs.
    Never invents predictions.
    """
    import importlib.util
    from modules.data_loader import load_csv_safe

    # 1. Optional pre-exported prediction artifacts (never fabricated)
    df_preds, err_p = load_csv_safe("results/classification_val_predictions.csv")
    if err_p is None and df_preds is not None and not df_preds.empty:
        needed = {"rf_pred", "xgb_pred", "rf_conf", "xgb_conf"}
        if needed.issubset(df_preds.columns):
            return {
                "from_csv": True,
                "features": [],
                "rf_pred": df_preds["rf_pred"].to_numpy(),
                "xgb_pred": df_preds["xgb_pred"].to_numpy(),
                "rf_prob": df_preds[[c for c in df_preds.columns if c.startswith("rf_p")]].to_numpy()
                if any(c.startswith("rf_p") for c in df_preds.columns)
                else df_preds[["rf_conf"]].to_numpy(),
                "xgb_prob": df_preds[[c for c in df_preds.columns if c.startswith("xgb_p")]].to_numpy()
                if any(c.startswith("xgb_p") for c in df_preds.columns)
                else df_preds[["xgb_conf"]].to_numpy(),
                "rf_imp": None,
                "xgb_imp": None,
            }, "OK"

    # 2. Check package/DLL availability safely before unpickling models
    if importlib.util.find_spec("xgboost") is None:
        return None, (
            "`xgboost` is not installed in this dashboard Python runtime, and Windows Application "
            "Control blocks `scikit-learn`/`scipy` C-extension DLLs (`_argkmin_classmode` / `_flapack`), "
            "so live unpickling of `models/random_forest_model.joblib` and `models/xgboost_model.joblib` "
            "is unavailable in this environment."
        )

    x_val, err_x = load_csv_safe("processed/X_val.csv")
    if err_x or x_val is None:
        return None, f"Validation feature matrix unavailable: {err_x}"

    x_val_clf = (
        x_val.drop(columns=["trip_count_log1p_scaled"]).copy()
        if "trip_count_log1p_scaled" in x_val.columns
        else x_val.copy()
    )

    rf_model, rf_err = load_joblib_safe("models/random_forest_model.joblib")
    xgb_model, xgb_err = load_joblib_safe("models/xgboost_model.joblib")
    if rf_model is None or xgb_model is None:
        return None, f"Saved model load skipped ({rf_err or xgb_err})."

    try:
        return {
            "features": list(x_val_clf.columns),
            "rf_pred": rf_model.predict(x_val_clf),
            "rf_prob": rf_model.predict_proba(x_val_clf),
            "xgb_pred": xgb_model.predict(x_val_clf),
            "xgb_prob": xgb_model.predict_proba(x_val_clf),
            "rf_imp": getattr(rf_model, "feature_importances_", None),
            "xgb_imp": getattr(xgb_model, "feature_importances_", None),
        }, "OK"
    except Exception as exc:
        return None, f"Saved model inference failed cleanly: {type(exc).__name__}: {exc}"


def render_predictions_page() -> None:
    """Render the complete Phase 6 Model Predictions page."""
    section_header(
        "Model Predictions",
        subtitle="Module 5 supervised classification (8-city validation split, N = 1,847) and out-of-sample Chennai MTC clustering summary.",
        tags=("ACTUAL", "PREDICTED"),
        usage_hint="Review the target-label leakage audit first, compare RF vs. XGBoost validation metrics, or inspect any held-out validation route below.",
    )
    neumorphic_card(
        "Key Takeaway",
        "After removing `trip_count_log1p_scaled` to prevent target leakage, XGBoost achieves <b>77.10%</b> accuracy (Macro F1: <b>0.7507</b>) "
        "vs. Random Forest at <b>76.45%</b> accuracy (Macro F1: <b>0.7454</b>) on within-city planned-service tertiles. RF/XGBoost were intentionally "
        "omitted on unseen Chennai MTC (Option A).",
        tags=("PREDICTED",),
    )
    render_how_to_read(
        "Model Predictions",
        [
            "Check the Target Definition & Leakage Audit card first to confirm what `scheduled_service_level` measures.",
            "Review Module 5 RF vs. XGBoost validation metrics (N = 1,847 held-out training-city routes) and select any route below.",
            "Review the compact Chennai clustering summary (RF/XGBoost were intentionally omitted on Chennai per Option A).",
        ],
    )

    # --- 1. Target Label Definition & Leakage Audit Box ---
    st.markdown(
        """
        <div class="rr-card" style="border-left: 5px solid #8F4500;">
          <div class="rr-card-title" style="color:#8F4500;">
            SUPERVISED TARGET DEFINITION &amp; LEAKAGE AUDIT (MODULE 5)
          </div>
          <div class="rr-card-body">
            <b>Exact Target Label (<code>scheduled_service_level</code>):</b>
            <i>&ldquo;scheduled-service level (low/medium/high) defined by percentile of scheduled trip count within each city&rdquo;</i>
            (within-city tertiles: <b>Low Planned Service</b> &le; P<sub>33.3</sub> [40.7%],
            <b>Medium Planned Service</b> P<sub>33.3</sub>&ndash;P<sub>66.7</sub> [28.6%],
            <b>High Planned Service</b> &gt; P<sub>66.7</sub> [30.7%]).<br/>
            <b>Scope Notice:</b> This label describes <b>planned scheduled-service tier</b> from static GTFS timetables —
            <b>NOT</b> passenger demand, ridership, load factors, or overcrowding.<br/>
            <b>Leakage Risk Audit:</b> During Module 5, <code>trip_count_log1p_scaled</code> (Pearson <i>r</i> = 0.814 with raw
            <code>trip_count</code>) was permanently dropped so predictions use only <b>11 remaining features</b>
            (length, stops, span, first departure hour, diurnal shares/period). However, structural timetable correlation
            still exists between total daily span and trip count, and evaluation uses a random stratified 80/20 split
            (7,386 train / 1,847 validation) within the same 8 cities rather than a held-out city split.
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # --- 2. Out-of-Sample Evaluation Results (8 Training Cities Held-Out Validation Set) ---
    st.markdown(
        f"## 1. Module 5 Supervised Evaluation (8 Training Cities, N = 1,847 Held-Out Validation Routes) "
        f"{badge_html('PREDICTED')}",
        unsafe_allow_html=True,
    )
    st.markdown(city_role_badge("ahmedabad"), unsafe_allow_html=True)

    df_cls, err_cls = load_dataset("classification_comparison")
    if check_data_ok(df_cls, err_cls, "Classification Model Comparison (results/classification_model_comparison.csv)"):
        assert df_cls is not None
        cols = st.columns(2)
        for idx, (_, mrow) in enumerate(df_cls.iterrows()):
            with cols[idx % 2]:
                st.markdown(f"**{mrow['Model']}** {badge_html('PREDICTED')}", unsafe_allow_html=True)
                m1, m2, m3, m4 = st.columns(4)
                render_metric_card(m1, "Accuracy", f"{100.0 * float(mrow['Accuracy']):.2f}%", "PREDICTED")
                render_metric_card(m2, "Precision (Macro)", f"{100.0 * float(mrow['Macro Precision']):.2f}%", "PREDICTED")
                render_metric_card(m3, "Recall (Macro)", f"{100.0 * float(mrow['Macro Recall']):.2f}%", "PREDICTED")
                render_metric_card(m4, "Macro F1", f"{float(mrow['Macro F1']):.4f}", "PREDICTED")

        st.dataframe(df_cls, width="stretch", hide_index=True)

        melted_cls = df_cls.melt(
            id_vars=["Model"],
            value_vars=[
                "Accuracy",
                "Macro Precision",
                "Macro Recall",
                "Macro F1",
                "F1 (Low Planned)",
                "F1 (Medium Planned)",
                "F1 (High Planned)",
            ],
            var_name="Metric",
            value_name="Score",
        )
        bar_chart(
            melted_cls,
            x_col="Metric",
            y_col="Score",
            title="Random Forest vs. XGBoost Held-Out Validation Metrics (N = 1,847)",
            tag="PREDICTED",
            x_label="Evaluation Metric",
            y_label="Score",
            y_unit="0–1 scale",
            color_col="Model",
        )

    # Attempt live inference from saved .joblib models (zero retraining, zero fake fallback)
    live_res, live_msg = _try_live_saved_model_inference()

    st.markdown(
        f"### Confusion Matrices & Feature Importances {badge_html('PREDICTED')}",
        unsafe_allow_html=True,
    )
    if live_res is None:
        st.warning(
            f"**Interactive Live `predict_proba` & Per-Route Model Comparison Unavailable Here:** {live_msg}\n\n"
            "Per-route validation prediction CSVs were not saved to `results/` in Module 5, so no fake or hardcoded "
            "predictions are generated. Displaying the saved Module 5 evaluation figure (`classification_confusion_and_importance.png`) below:"
        )
        render_image_safe(
            BASE_DIR / "visualizations/models/classification_confusion_and_importance.png",
            "Module 5 Saved Normalized Confusion Matrices & Feature Importances (RF vs. XGBoost, N = 1,847)",
            "PREDICTED",
        )
        st.caption(
            "**From Saved Module 5 Report:** `service_span_hours_scaled` accounts for >35% of feature importance in both "
            "Random Forest (MDI) and XGBoost (Gain), followed by `first_departure_hour_scaled`, `stop_count_scaled`, "
            "and `route_length_km_log1p_scaled`. Medium Planned Service has lower F1 (`0.62`) because mid-tier routes "
            "bridge Low and High frequency schedules."
        )
    else:
        # Interactive live confusion matrices & feature importances when runtime supports sklearn + xgboost
        df_val_labels, _ = _compute_actual_val_labels()
        if df_val_labels is not None:
            y_true = df_val_labels["actual_service_code"].to_numpy()
            cm1, cm2 = st.columns(2)
            for col_ui, name, preds in [
                (cm1, "Random Forest Confusion Matrix (Row %)", live_res["rf_pred"]),
                (cm2, "XGBoost Confusion Matrix (Row %)", live_res["xgb_pred"]),
            ]:
                with col_ui:
                    ct = pd.crosstab(
                        pd.Series(y_true).map(dict(enumerate(CLASS_LABELS))),
                        pd.Series(preds).map(dict(enumerate(CLASS_LABELS))),
                        normalize="index",
                    ).round(3)
                    heatmap_chart(ct, title=name, tag="PREDICTED", x_label="Predicted Label", y_label="Actual Label")

            imp_df = pd.DataFrame(
                {
                    "Feature": live_res["features"],
                    "Random Forest (MDI)": live_res["rf_imp"],
                    "XGBoost (Gain)": live_res["xgb_imp"],
                }
            ).sort_values("XGBoost (Gain)", ascending=False)
            fi1, fi2 = st.columns(2)
            with fi1:
                bar_chart(imp_df, "Feature", "Random Forest (MDI)", "RF Feature Importances", "PREDICTED", x_label="Feature", y_label="Importance")
            with fi2:
                bar_chart(imp_df, "Feature", "XGBoost (Gain)", "XGBoost Feature Importances", "PREDICTED", x_label="Feature", y_label="Importance")

    st.divider()

    # --- 3 & 4. Route-Level Validation Selector & Agreement Table ---
    st.markdown(
        f"## 2. Held-Out Validation Route Inspector & Model Agreement "
        f"{badge_html('ACTUAL')} {badge_html('PREDICTED')}",
        unsafe_allow_html=True,
    )
    df_val, err_val = _compute_actual_val_labels()
    if check_data_ok(df_val, err_val, "Held-Out Validation Routes"):
        assert df_val is not None
        val_view = df_val.copy()

        if live_res is not None and len(live_res["rf_pred"]) == len(val_view):
            val_view["rf_pred_label"] = [CLASS_LABELS[int(i)] for i in live_res["rf_pred"]]
            val_view["rf_confidence_pct"] = (100.0 * live_res["rf_prob"].max(axis=1)).round(1)
            val_view["xgb_pred_label"] = [CLASS_LABELS[int(i)] for i in live_res["xgb_pred"]]
            val_view["xgb_confidence_pct"] = (100.0 * live_res["xgb_prob"].max(axis=1)).round(1)
            val_view["models_agree"] = val_view["rf_pred_label"] == val_view["xgb_pred_label"]
            val_view["rf_correct"] = val_view["rf_pred_label"] == val_view["actual_service_level"]
            val_view["xgb_correct"] = val_view["xgb_pred_label"] == val_view["actual_service_level"]

            agree_pct = 100.0 * float(val_view["models_agree"].mean())
            a1, a2, a3 = st.columns(3)
            render_metric_card(a1, "Validation Routes", f"{len(val_view):,}", "ACTUAL")
            render_metric_card(a2, "RF vs XGBoost Agreement", f"{agree_pct:.2f}%", "PREDICTED")
            render_metric_card(a3, "Disagreements", f"{int((~val_view['models_agree']).sum()):,}", "PREDICTED")

            agree_ct = pd.crosstab(val_view["rf_pred_label"], val_view["xgb_pred_label"], margins=True)
            st.markdown("**Model Agreement Cross-Tabulation (`RF` rows vs `XGBoost` columns):**")
            st.dataframe(agree_ct, width="stretch")

        route_opts = [
            f"{r['city']} | {r['route_id']} (Actual: {r['actual_service_level']})"
            for _, r in val_view.head(500).iterrows()
        ]
        chosen = st.selectbox(
            "Select a held-out validation route (top 500 shown)",
            options=route_opts,
            key="pred_val_route",
        )
        idx_sel = route_opts.index(chosen)
        sel_r = val_view.iloc[idx_sel]

        r1, r2, r3, r4 = st.columns(4)
        render_metric_card(r1, "True Within-City Tier", str(sel_r["actual_service_level"]), "ACTUAL")
        render_metric_card(r2, "Daily Scheduled Trips", f"{int(sel_r['trip_count']):,}", "ACTUAL")
        if live_res is not None:
            render_metric_card(
                r3,
                "RF Prediction",
                f"{sel_r['rf_pred_label']}",
                "PREDICTED",
                delta=f"{sel_r['rf_confidence_pct']:.1f}% conf | {'Correct' if sel_r['rf_correct'] else 'Incorrect'}",
            )
            render_metric_card(
                r4,
                "XGBoost Prediction",
                f"{sel_r['xgb_pred_label']}",
                "PREDICTED",
                delta=f"{sel_r['xgb_confidence_pct']:.1f}% conf | {'Correct' if sel_r['xgb_correct'] else 'Incorrect'}",
            )
        else:
            render_metric_card(r3, "RF Prediction", "Unavailable in OS runtime", "PREDICTED")
            render_metric_card(r4, "XGBoost Prediction", "Unavailable in OS runtime", "PREDICTED")

        render_route_detail_card(sel_r, key_prefix="pred_val_detail")

    st.divider()

    # --- 5. Unseen City (Chennai MTC) Compact Unsupervised Summary ---
    st.markdown(
        f"## 3. Unseen City (Chennai MTC): Clustering Summary {badge_html('PREDICTED')}",
        unsafe_allow_html=True,
    )
    st.markdown(city_role_badge(UNSEEN_CITY), unsafe_allow_html=True)

    df_ck, err_ck = load_dataset("chennai_kmeans")
    df_cd, err_cd = load_dataset("chennai_dbscan")
    if check_data_ok(df_ck, err_ck, "Chennai K-Means Output") and check_data_ok(df_cd, err_cd, "Chennai DBSCAN Output"):
        assert df_ck is not None and df_cd is not None
        n_ch = len(df_ck)
        n_uncert = int(df_ck["flag_assignment_less_certain"].fillna(False).astype(bool).sum())
        n_unass = int(df_cd["is_unassigned_MODEL_PREDICTION"].fillna(False).astype(bool).sum())

        ch1, ch2, ch3, ch4 = st.columns(4)
        render_metric_card(ch1, "Chennai Active Routes", f"{n_ch:,}", "ACTUAL")
        render_metric_card(ch2, "K-Means Clustered", f"{n_ch:,}", "PREDICTED", delta=f"{n_uncert:,} less certain")
        render_metric_card(ch3, "DBSCAN Assigned", f"{n_ch - n_unass:,}", "PREDICTED", delta=f"{100.0 * (n_ch - n_unass) / n_ch:.2f}%")
        render_metric_card(ch4, "DBSCAN Unassigned", f"{n_unass:,}", "PREDICTED", delta=f"{100.0 * n_unass / n_ch:.2f}%")

        st.info(
            "Use the **Clustering Results** page in the sidebar (`Unseen City (Chennai MTC)` tab) for "
            "PCA overlays, feature-shift checks, centroid distances, and unassigned route inspections."
        )

    st.divider()

    # --- 6. Chennai Supervised Classification Notice & Options ---
    st.markdown(
        f"## 4. Chennai & Supervised Classification (RF / XGBoost) {badge_html('ACTUAL')} {badge_html('PREDICTED')}",
        unsafe_allow_html=True,
    )
    st.warning(
        "**Notice:** Random Forest and XGBoost were **NOT run on Chennai MTC** during Module 6 out-of-sample inference. "
        "Only frozen **K-Means** (`K=5`) and **DBSCAN** (`eps=1.0`) models were applied to Chennai."
    )
    st.markdown(
        """
        **Scope Decision Recorded (Option A — Leave RF & XGBoost Out of Chennai Inference):**
        1. The supervised target `scheduled_service_level` is defined by *within-city* trip percentiles across the 8 training cities; applying a within-city tier classifier to an unseen network mixes city-scale differences into an uncalibrated target.
        2. Saved distribution diagnostics show tail/prevalence shift in Chennai (`9.63% > 3 SD` on `night_trip_share_scaled`, `10.40%` `period_night` vs. `3.0%` training) and `100%` stop-chord `ESTIMATED` route lengths due to missing `shapes.txt`.
        3. Out-of-sample Chennai coverage is handled cleanly by frozen **K-Means** and **DBSCAN** models with explicit centroid-distance uncertainty and `unassigned` flags.
        """
    )


def render_predictions_placeholder() -> None:
    """Backward-compatible alias pointing to the Phase 6 Model Predictions page."""
    render_predictions_page()
