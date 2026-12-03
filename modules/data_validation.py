"""
Data validation, non-mutating missing/invalid value reporting, filter helpers,
provenance badges, and city-role UI helpers for RouteRanker (Module 7).
"""

from __future__ import annotations

import html
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
import streamlit as st

from modules.data_loader import BASE_DIR, DATA_PATHS, load_dataset, load_joblib_safe
from modules.ui_components import (
    city_badge,
    esc,
    metric_card,
    provenance_legend_card,
    result_tag,
)

TRAINING_CITIES = [
    "ahmedabad",
    "bengaluru",
    "davangere",
    "delhi",
    "hdbrt",
    "mumbai",
    "pune",
    "rajkot",
]
UNSEEN_CITY = "chennai"

# Documented GTFS feed sources from README.md (Section 2 lines 66-75 & Section 13 line 387).
# Any city outside this table falls back explicitly to "source to be confirmed".
CITY_DATA_SOURCES: dict[str, dict[str, str]] = {
    "ahmedabad": {
        "role": "TRAINING CITY",
        "folder": "RAW DATASET/GTFS AHEMDABAD",
        "source": "FOSS UNITED (CROLA GTFS grant project)",
        "date": "16 Oct (README Module 1 log; exact feed URL/date noted TODO to confirm)",
        "notes": "Includes optional GTFS files; shapes present.",
    },
    "bengaluru": {
        "role": "TRAINING CITY",
        "folder": "RAW DATASET/GTFS BENGALURU",
        "source": "BMTC (Vonter / BMTC open GTFS feed)",
        "date": "16 Oct (README Module 1 log; exact feed URL/date noted TODO to confirm)",
        "notes": "27 corrupted shape trajectory spikes capped at 82.60 km in preprocessing.",
    },
    "davangere": {
        "role": "TRAINING CITY",
        "folder": "RAW DATASET/GTFS DAVANGARE",
        "source": "FOSS UNITED (CROLA GTFS grant project)",
        "date": "16 Oct (README Module 1 log; exact feed URL/date noted TODO to confirm)",
        "notes": "Smallest network (93 catalog routes); 3-column trips.txt.",
    },
    "delhi": {
        "role": "TRAINING CITY",
        "folder": "RAW DATASET/GTFS DELHI",
        "source": "DELHI TRANSIT FEED (Delhi Open Transit Data portal)",
        "date": "16 Oct (README Module 1 log; exact feed URL/date noted TODO to confirm)",
        "notes": "Uses .csv files instead of .txt; empty route_short_name backfilled from route_long_name for display.",
    },
    "hdbrt": {
        "role": "TRAINING CITY",
        "folder": "RAW DATASET/GTFS HDBRT",
        "source": "FOSS UNITED (CROLA GTFS grant project)",
        "date": "16 Oct (README Module 1 log; exact feed URL/date noted TODO to confirm)",
        "notes": "Hubli-Dharwad BRTS; 2 calendar entries.",
    },
    "mumbai": {
        "role": "TRAINING CITY",
        "folder": "RAW DATASET/GTFS MUMBAI",
        "source": "FOSS UNITED (CROLA GTFS grant project)",
        "date": "16 Oct (README Module 1 log; exact feed URL/date noted TODO to confirm)",
        "notes": "High overnight GTFS departures (>=24:00:00, preserved via service_span_hours).",
    },
    "pune": {
        "role": "TRAINING CITY",
        "folder": "RAW DATASET/GTFS PUNE",
        "source": "FOSS UNITED (CROLA GTFS grant project)",
        "date": "16 Oct (README Module 1 log; exact feed URL/date noted TODO to confirm)",
        "notes": "Includes 358 overnight trips >= 24:00:00.",
    },
    "rajkot": {
        "role": "TRAINING CITY",
        "folder": "RAW DATASET/GTFS RAJKOT",
        "source": "FOSS UNITED (CROLA GTFS grant project)",
        "date": "16 Oct (README Module 1 log; exact feed URL/date noted TODO to confirm)",
        "notes": "271 catalog routes.",
    },
    "chennai": {
        "role": "UNSEEN CITY (Chennai MTC)",
        "folder": "NEW CITY/GTFS",
        "source": "ChennaiGTFS (github.com/ungalsoththu/ChennaiGTFS — mtc-gtfs.zip)",
        "date": "21 Nov 2026 snapshot (Module 6)",
        "notes": "Out-of-sample test city; shapes.txt & frequencies.txt absent (all active route lengths are stop-chord ESTIMATED).",
    },
}

COLUMN_PROVENANCE: dict[str, str] = {
    "city": "ACTUAL",
    "route_id": "ACTUAL",
    "original_route_id": "ACTUAL",
    "route_short_name": "ACTUAL",
    "route_long_name": "ACTUAL",
    "trip_count": "ACTUAL",
    "stop_count": "ACTUAL",
    "route_length_km": "ESTIMATED (shape ACTUAL where shapes.txt exists; stop-chord ESTIMATED otherwise)",
    "length_method": "ACTUAL",
    "median_headway_min": "ACTUAL (derived from scheduled GTFS stop_times)",
    "trips_morning": "ACTUAL",
    "trips_afternoon": "ACTUAL",
    "trips_evening": "ACTUAL",
    "trips_night": "ACTUAL",
    "trips_weekday": "ACTUAL",
    "trips_weekend": "ACTUAL",
    "first_departure_hour": "ACTUAL",
    "last_departure_hour": "ACTUAL",
    "service_span_hours": "ACTUAL (derived from scheduled GTFS stop_times)",
    "operating_days": "ACTUAL",
    "dataset_role": "ACTUAL",
    "cluster_label": "PREDICTED",
    "length_provenance": "ACTUAL / ESTIMATED",
}


def format_city_name(city: str) -> str:
    """Format city identifier cleanly for display (preserving uppercase acronyms like HDBRT)."""
    c = str(city).strip().lower()
    if c == "hdbrt":
        return "HDBRT"
    if c == "chennai":
        return "Chennai (MTC)"
    return c.title()


def build_city_sources_table(cities: Iterable[str]) -> pd.DataFrame:
    """Build per-city data source documentation table, using 'source to be confirmed' if missing."""
    rows = []
    for c in sorted({str(x).strip().lower() for x in cities}):
        info = CITY_DATA_SOURCES.get(c)
        if info is None:
            rows.append(
                {
                    "City": format_city_name(c),
                    "Dataset Role": "UNKNOWN",
                    "GTFS Folder": "source to be confirmed",
                    "Documented Source": "source to be confirmed",
                    "Snapshot / Download Date": "source to be confirmed",
                    "Collection Notes": "Not documented in README.md",
                }
            )
        else:
            rows.append(
                {
                    "City": format_city_name(c),
                    "Dataset Role": info["role"],
                    "GTFS Folder": info["folder"],
                    "Documented Source": info["source"],
                    "Snapshot / Download Date": info["date"],
                    "Collection Notes": info["notes"],
                }
            )
    return pd.DataFrame(rows)

PROVENANCE_META = {
    "ACTUAL": {
        "color": "#1D6FA5",
        "bg": "#E8F3FA",
        "border": "#7BB8DE",
        "desc": "Directly observed from published GTFS schedules, stops, or trip counts.",
    },
    "PREDICTED": {
        "color": "#6B3FA0",
        "bg": "#F2ECFA",
        "border": "#B89CE0",
        "desc": "Model output (K-Means, DBSCAN, or Module 5 RF/XGBoost validation).",
    },
    "ESTIMATED": {
        "color": "#B85D00",
        "bg": "#FFF3E0",
        "border": "#F0B265",
        "desc": "Approximated where GTFS shapes.txt is absent (stop-chord distance km).",
    },
    "SIMULATED": {
        "color": "#0E7C66",
        "bg": "#E5F6F2",
        "border": "#6EC7B4",
        "desc": "What-if scenario computed on isolated copies of scheduled routes.",
    },
}


def badge_html(tag: str, custom_label: str | None = None) -> str:
    """Delegate pill badge rendering to the centralized Neumorphic component helper."""
    return result_tag(tag, custom_label=custom_label)


def city_role_badge(city_name: str) -> str:
    """Delegate TRAINING vs UNSEEN city badge rendering to the Neumorphic component helper."""
    return city_badge(city_name)


def render_provenance_legend() -> None:
    """Render the shared Soft-UI provenance legend & schedule-only guardrail."""
    provenance_legend_card()


def render_metric_card(
    col, label: str, value: str, tag: str, delta: str | None = None, help_text: str | None = None
) -> None:
    """Render a raised KPI metric card with an explicit result-type badge and tooltip."""
    metric_card(col, label=label, value=value, delta=delta, result_type=tag, help_text=help_text)


def check_data_ok(df: pd.DataFrame | None, err: str | None, friendly_name: str) -> bool:
    """Display a friendly warning instead of crashing when a file is missing or empty."""
    if err is not None:
        st.warning(f"**{friendly_name}** could not be loaded: {err}")
        return False
    if df is None or df.empty:
        st.info(f"**{friendly_name}** has 0 rows matching the current selection.")
        return False
    return True


def require_columns(df: pd.DataFrame, required_cols: list[str], friendly_name: str) -> bool:
    """Verify required columns exist in a DataFrame; warn clearly if any are missing."""
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        st.warning(f"**{friendly_name}** is missing required columns: `{missing}`")
        return False
    return True


def report_missing_values(
    df: pd.DataFrame,
    cols: list[str] | None = None,
    non_negative_cols: list[str] | None = None,
) -> pd.DataFrame:
    """
    Inspect missing (NaN/None/blank string) and invalid numeric (inf/negative) counts
    WITHOUT modifying or silently filling any value in `df`.
    """
    target_cols = [c for c in (cols or list(df.columns)) if c in df.columns]
    non_neg_set = set(non_negative_cols or [])
    rows = []
    n_rows = len(df)
    for col in target_cols:
        series = df[col]
        null_cnt = int(series.isna().sum())
        blank_cnt = 0
        inf_cnt = 0
        neg_cnt = 0

        if pd.api.types.is_numeric_dtype(series):
            vals = series.to_numpy(dtype="float64", na_value=np.nan)
            inf_cnt = int(np.isinf(vals).sum())
            if col in non_neg_set:
                finite_mask = np.isfinite(vals)
                neg_cnt = int((vals[finite_mask] < 0).sum())
        else:
            non_na = series.dropna().astype(str).str.strip()
            blank_cnt = int((non_na == "").sum())

        total_flagged = null_cnt + blank_cnt + inf_cnt + neg_cnt
        pct = round(100.0 * total_flagged / n_rows, 2) if n_rows else 0.0
        rows.append(
            {
                "Column": col,
                "Dtype": str(series.dtype),
                "Null Count": null_cnt,
                "Blank String Count": blank_cnt,
                "Inf Count": inf_cnt,
                "Negative Count": neg_cnt,
                "Total Flagged": total_flagged,
                "Flagged %": pct,
            }
        )
    return pd.DataFrame(rows)


def audit_dataset(
    df: pd.DataFrame | None,
    err: str | None,
    required_cols: list[str],
    friendly_name: str,
    non_negative_cols: list[str] | None = None,
) -> tuple[bool, pd.DataFrame]:
    """
    Validate load success, required columns, and non-mutating missing/invalid counts.
    Returns (is_valid, audit_report_dataframe).
    """
    if not check_data_ok(df, err, friendly_name):
        return False, pd.DataFrame()
    assert df is not None
    schema_ok = require_columns(df, required_cols, friendly_name)
    report = report_missing_values(df, cols=required_cols, non_negative_cols=non_negative_cols)
    return schema_ok, report


def filter_by_city(
    df: pd.DataFrame | None,
    cities: Iterable[str] | str | None,
    city_col: str = "city",
) -> pd.DataFrame:
    """Safely filter a DataFrame by selected city name(s) without mutating the source."""
    if df is None or df.empty or city_col not in df.columns or cities is None:
        return pd.DataFrame() if df is None else df.iloc[0:0].copy() if cities is not None else df.copy()
    selected = [cities] if isinstance(cities, str) else list(cities)
    selected_norm = {str(c).strip().lower() for c in selected}
    if not selected_norm:
        return df.iloc[0:0].copy()
    mask = df[city_col].astype(str).str.strip().str.lower().isin(selected_norm)
    return df.loc[mask].copy()


def filter_by_cluster(
    df: pd.DataFrame | None,
    clusters: Iterable[object] | object | None,
    cluster_col: str = "cluster_id",
) -> pd.DataFrame:
    """Safely filter a DataFrame by selected cluster ID(s) without mutating the source."""
    if df is None or df.empty or cluster_col not in df.columns or clusters is None:
        return pd.DataFrame() if df is None else df.iloc[0:0].copy() if clusters is not None else df.copy()
    selected = [clusters] if not isinstance(clusters, (list, tuple, set)) else list(clusters)
    selected_str = {str(c).strip() for c in selected}
    if not selected_str:
        return df.iloc[0:0].copy()
    mask = df[cluster_col].astype(str).str.strip().isin(selected_str)
    return df.loc[mask].copy()


def filter_active_routes(df: pd.DataFrame | None, trip_col: str = "trip_count") -> pd.DataFrame:
    """Return active routes (`trip_count > 0`) cleanly, preserving unserved separation."""
    if df is None or df.empty:
        return pd.DataFrame() if df is None else df.copy()
    if trip_col not in df.columns:
        return df.copy()
    trips = pd.to_numeric(df[trip_col], errors="coerce")
    return df.loc[trips > 0].copy()


def startup_asset_health(base_dir: Path = BASE_DIR) -> pd.DataFrame:
    """Check presence and sizes of every registered lightweight asset in DATA_PATHS."""
    rows = []
    for key, meta in DATA_PATHS.items():
        rel = meta["path"]
        p = base_dir / rel
        exists = p.exists()
        kb = round(p.stat().st_size / 1024.0, 1) if exists else 0.0
        rows.append(
            {
                "Key": key,
                "Asset": meta["label"],
                "Path": rel,
                "Status": "Available" if exists else "Missing",
                "Size (KB)": kb,
                "Provenance": meta["provenance"],
            }
        )
    return pd.DataFrame(rows)


EXPECTED_UPLOAD_COLUMNS: list[str] = [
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

NUMERIC_MODEL_REQUIRED_COLS: list[str] = [
    "trip_count",
    "stop_count",
    "route_length_km",
    "trips_morning",
    "trips_afternoon",
    "trips_evening",
    "trips_night",
    "first_departure_hour",
    "service_span_hours",
]


def validate_and_score_uploaded_csv(df_up: pd.DataFrame) -> dict[str, object]:
    """
    Validate an uploaded route-features CSV against the project's 20-column schema,
    report missing/invalid cells without mutating data, apply the SAVED preprocessing
    pipeline (`transform` only, never `fit`), check training [min, max] bounds, and
    assign K-Means + DBSCAN predictions using the saved models.
    """
    missing_cols = [c for c in EXPECTED_UPLOAD_COLUMNS if c not in df_up.columns]
    missing_model_cols = [c for c in ["city", "route_id", *NUMERIC_MODEL_REQUIRED_COLS] if c not in df_up.columns]

    present_expected = [c for c in EXPECTED_UPLOAD_COLUMNS if c in df_up.columns]
    audit_df = report_missing_values(
        df_up,
        cols=present_expected,
        non_negative_cols=[
            c for c in NUMERIC_MODEL_REQUIRED_COLS + ["median_headway_min", "trips_weekday", "trips_weekend"]
            if c != "first_departure_hour" and c in df_up.columns
        ],
    )

    # Check non-numeric string corruption on numeric columns
    dtype_issues: list[dict[str, object]] = []
    coerced: dict[str, pd.Series] = {}
    for col in [c for c in NUMERIC_MODEL_REQUIRED_COLS if c in df_up.columns]:
        s_num = pd.to_numeric(df_up[col], errors="coerce")
        bad_parse = int((df_up[col].notna() & s_num.isna()).sum())
        coerced[col] = s_num
        if bad_parse > 0 or not pd.api.types.is_numeric_dtype(df_up[col]):
            dtype_issues.append(
                {
                    "Column": col,
                    "Uploaded Dtype": str(df_up[col].dtype),
                    "Non-Numeric Values": bad_parse,
                }
            )

    if missing_model_cols:
        return {
            "ok": False,
            "missing_cols": missing_cols,
            "missing_model_cols": missing_model_cols,
            "audit_df": audit_df,
            "dtype_issues": pd.DataFrame(dtype_issues),
            "error": (
                f"Uploaded CSV is missing required columns needed by the saved pipeline: "
                f"`{missing_model_cols}`"
            ),
        }

    # Build finite active mask cleanly (never silently impute missing/unserved rows)
    active_mask = coerced["trip_count"].notna() & (coerced["trip_count"] > 0)
    for col in NUMERIC_MODEL_REQUIRED_COLS:
        s = coerced[col]
        col_valid = s.notna() & np.isfinite(s.to_numpy(dtype="float64", na_value=np.nan))
        if col != "first_departure_hour":
            col_valid = col_valid & (s >= 0)
        active_mask = active_mask & col_valid

    n_total = len(df_up)
    n_invalid_or_unserved = int((~active_mask).sum())
    if int(active_mask.sum()) == 0:
        return {
            "ok": False,
            "missing_cols": missing_cols,
            "missing_model_cols": [],
            "audit_df": audit_df,
            "dtype_issues": pd.DataFrame(dtype_issues),
            "n_invalid_or_unserved": n_invalid_or_unserved,
            "error": "No valid active rows (`trip_count > 0` with finite numeric model inputs) found to score.",
        }

    # Load frozen pipeline & saved models (transform/predict ONLY)
    cap_cfg, cap_err = load_dataset("pipeline_length_cap")
    x_train_ref, xref_err = load_dataset("train_X_all")
    scaler, sc_err = load_joblib_safe(DATA_PATHS["pipeline_scaler"]["path"])
    encoder, ohe_err = load_joblib_safe(DATA_PATHS["pipeline_encoder"]["path"])
    km_model, km_err = load_joblib_safe(DATA_PATHS["model_kmeans"]["path"])
    db_model, db_err = load_joblib_safe(DATA_PATHS["model_dbscan"]["path"])

    for label, err, obj in [
        ("length_cap.json", cap_err, cap_cfg),
        ("X_all.csv", xref_err, x_train_ref),
        ("feature_scaler.joblib", sc_err, scaler),
        ("one_hot_encoder.joblib", ohe_err, encoder),
        ("kmeans_model.joblib", km_err, km_model),
        ("dbscan_model.joblib", db_err, db_model),
    ]:
        if err is not None or obj is None:
            return {
                "ok": False,
                "missing_cols": missing_cols,
                "missing_model_cols": [],
                "audit_df": audit_df,
                "dtype_issues": pd.DataFrame(dtype_issues),
                "error": f"Saved artifact unavailable (`{label}`): {err}",
            }

    cap_val = float(cap_cfg["fitted_length_cap_km"])
    act_df = df_up.loc[active_mask].copy().reset_index(drop=True)
    for col in NUMERIC_MODEL_REQUIRED_COLS:
        act_df[col] = coerced[col].loc[active_mask].to_numpy(dtype="float64")

    act_df["trip_count_log1p"] = np.log1p(act_df["trip_count"])
    act_df["route_length_km_log1p"] = np.log1p(np.minimum(act_df["route_length_km"], cap_val))
    act_df["morning_trip_share"] = act_df["trips_morning"] / act_df["trip_count"]
    act_df["evening_trip_share"] = act_df["trips_evening"] / act_df["trip_count"]
    act_df["night_trip_share"] = act_df["trips_night"] / act_df["trip_count"]

    pcols = ["trips_morning", "trips_afternoon", "trips_evening", "trips_night"]
    pmap = {
        "trips_morning": "morning",
        "trips_afternoon": "afternoon",
        "trips_evening": "evening",
        "trips_night": "night",
    }
    act_df["dominant_time_period"] = act_df[pcols].idxmax(axis=1).map(pmap)

    scaler_cols = list(scaler.feature_names_in_)
    scaled_arr = scaler.transform(act_df[scaler_cols])
    enc_arr = encoder.transform(act_df[["dominant_time_period"]])
    if hasattr(enc_arr, "toarray"):
        enc_arr = enc_arr.toarray()

    x_mat = np.hstack([scaled_arr, enc_arr])
    feat_names = list(x_train_ref.columns)
    x_df = pd.DataFrame(x_mat, columns=feat_names)

    # Check uploaded transformed features against training [min, max] envelope
    train_mins = x_train_ref[feat_names].min()
    train_maxs = x_train_ref[feat_names].max()
    oob_mask_mat = (x_df < train_mins) | (x_df > train_maxs)
    row_oob = oob_mask_mat.any(axis=1)
    oob_feat_summary = [
        {
            "Feature": f,
            "Train Min": round(float(train_mins[f]), 3),
            "Train Max": round(float(train_maxs[f]), 3),
            "Uploaded Min": round(float(x_df[f].min()), 3),
            "Uploaded Max": round(float(x_df[f].max()), 3),
            "Rows Out of Range": int(oob_mask_mat[f].sum()),
        }
        for f in feat_names
        if int(oob_mask_mat[f].sum()) > 0
    ]

    # Saved K-Means predictions & Euclidean distances to centers
    km_preds = km_model.predict(x_df)
    centers = km_model.cluster_centers_
    km_dists = np.linalg.norm(x_mat - centers[km_preds], axis=1)

    # Saved DBSCAN predictions via nearest core point within eps (chunked for low memory)
    core_pts = db_model.components_
    core_labels = db_model.labels_[db_model.core_sample_indices_]
    eps_val = float(db_model.eps)

    db_dists = np.empty(len(x_mat), dtype="float64")
    db_labels_out: list[str] = []
    batch = 256
    for start in range(0, len(x_mat), batch):
        blk = x_mat[start : start + batch]
        d_blk = np.sqrt(((blk[:, None, :] - core_pts[None, :, :]) ** 2).sum(axis=2))
        min_idx = d_blk.argmin(axis=1)
        min_d = d_blk[np.arange(len(blk)), min_idx]
        db_dists[start : start + batch] = min_d
        for d_val, c_idx in zip(min_d, min_idx):
            db_labels_out.append(str(int(core_labels[c_idx])) if d_val <= eps_val else "unassigned")

    results_df = pd.DataFrame(
        {
            "city": act_df["city"].astype(str),
            "route_id": act_df["route_id"].astype(str),
            "trip_count": act_df["trip_count"],
            "stop_count": act_df["stop_count"],
            "route_length_km": act_df["route_length_km"],
            "kmeans_cluster_PREDICTED": km_preds.astype(int),
            "kmeans_centroid_dist_PREDICTED": np.round(km_dists, 4),
            "dbscan_cluster_PREDICTED": db_labels_out,
            "dbscan_core_dist_PREDICTED": np.round(db_dists, 4),
            "out_of_training_range": row_oob.to_numpy(),
        }
    )

    return {
        "ok": True,
        "missing_cols": missing_cols,
        "missing_model_cols": [],
        "audit_df": audit_df,
        "dtype_issues": pd.DataFrame(dtype_issues),
        "n_total": n_total,
        "n_scored": len(results_df),
        "n_invalid_or_unserved": n_invalid_or_unserved,
        "oob_summary": pd.DataFrame(oob_feat_summary),
        "n_oob_rows": int(row_oob.sum()),
        "results_df": results_df,
    }
