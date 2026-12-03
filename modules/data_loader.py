"""
Central path configuration and cached read-only loaders for RouteRanker (Module 7).

All project datasets, model artifacts, evaluation summaries, reports, and
pre-rendered visuals are addressed through the single `DATA_PATHS` dictionary.
Nothing in this module modifies existing files or runs heavy raw GTFS ETL.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
import streamlit as st

BASE_DIR = Path(".")

# Central registry of every lightweight project asset the 9 sections consume.
DATA_PATHS: dict[str, dict[str, str]] = {
    # --- Processed training datasets (8 cities) ---
    "train_route_features": {
        "path": "processed/route_features.csv",
        "label": "Training Route Features (8 cities)",
        "provenance": "ACTUAL + ESTIMATED",
    },
    "train_route_features_flagged": {
        "path": "processed/route_features_flagged.csv",
        "label": "Training Route Features Flagged (8 cities)",
        "provenance": "ACTUAL + ESTIMATED",
    },
    "train_unserved_catalog": {
        "path": "processed/unserved_routes_catalog.csv",
        "label": "Unserved Training Routes Catalog (0 trips)",
        "provenance": "ACTUAL",
    },
    "train_lookup_all": {
        "path": "processed/route_lookup_all.csv",
        "label": "Active Training Route Lookup (9,233 routes)",
        "provenance": "ACTUAL",
    },
    "train_lookup_train": {
        "path": "processed/route_lookup_train.csv",
        "label": "Module 5 Train Split Lookup (7,386 routes)",
        "provenance": "ACTUAL",
    },
    "train_lookup_val": {
        "path": "processed/route_lookup_val.csv",
        "label": "Module 5 Validation Split Lookup (1,847 routes)",
        "provenance": "ACTUAL",
    },
    "train_X_all": {
        "path": "processed/X_all.csv",
        "label": "Preprocessed Feature Matrix (All 9,233 active routes)",
        "provenance": "ACTUAL + ESTIMATED",
    },
    # --- Pipeline & serialized models ---
    "pipeline_feature_list": {
        "path": "processed/pipeline/feature_list.json",
        "label": "Saved 12-Feature Pipeline Schema",
        "provenance": "PIPELINE",
    },
    "pipeline_length_cap": {
        "path": "processed/pipeline/length_cap.json",
        "label": "Saved Route Length Cap Config",
        "provenance": "PIPELINE",
    },
    "pipeline_scaler": {
        "path": "processed/pipeline/feature_scaler.joblib",
        "label": "Saved RobustScaler (Train-Fitted Only)",
        "provenance": "PIPELINE",
    },
    "pipeline_encoder": {
        "path": "processed/pipeline/one_hot_encoder.joblib",
        "label": "Saved OneHotEncoder (dominant_time_period)",
        "provenance": "PIPELINE",
    },
    "model_kmeans": {
        "path": "models/kmeans_model.joblib",
        "label": "Saved K-Means Clustering Model (k=5)",
        "provenance": "PREDICTED",
    },
    "model_dbscan": {
        "path": "models/dbscan_model.joblib",
        "label": "Saved DBSCAN Density Model",
        "provenance": "PREDICTED",
    },
    "model_rf": {
        "path": "models/random_forest_model.joblib",
        "label": "Saved Random Forest Classifier (Module 5)",
        "provenance": "PREDICTED",
    },
    "model_xgb": {
        "path": "models/xgboost_model.joblib",
        "label": "Saved XGBoost Classifier (Module 5)",
        "provenance": "PREDICTED",
    },
    # --- Module 3 EDA / Quality / Comparison Reports ---
    "data_quality_checks": {
        "path": "reports/data_quality_checks.csv",
        "label": "Per-City GTFS Quality Checks",
        "provenance": "ACTUAL",
    },
    "missing_values_summary": {
        "path": "reports/missing_values_summary.csv",
        "label": "Module 3 Missing Values Summary",
        "provenance": "ACTUAL",
    },
    "route_comparison_summary": {
        "path": "reports/route_comparison_summary.csv",
        "label": "Route Comparison Summary Table",
        "provenance": "ACTUAL + ESTIMATED",
    },
    "candidate_low_activity": {
        "path": "reports/candidate_low_activity_routes.csv",
        "label": "Training Low-Activity Candidate Routes",
        "provenance": "ACTUAL",
    },
    "candidate_overlapping": {
        "path": "reports/candidate_overlapping_routes.csv",
        "label": "Training Overlapping Route Pairs",
        "provenance": "ACTUAL",
    },
    # --- Module 5 Clustering & Classification Results ---
    "kmeans_k_comparison": {
        "path": "results/kmeans_k_comparison.csv",
        "label": "K-Means Hyperparameter Sweep (k=2..10)",
        "provenance": "PREDICTED",
    },
    "kmeans_assignments": {
        "path": "results/kmeans_cluster_assignments.csv",
        "label": "Training K-Means Cluster Assignments",
        "provenance": "PREDICTED",
    },
    "dbscan_parameter_grid": {
        "path": "results/dbscan_parameter_grid.csv",
        "label": "DBSCAN Grid Search Summary (27 configs)",
        "provenance": "PREDICTED",
    },
    "dbscan_assignments": {
        "path": "results/dbscan_cluster_assignments.csv",
        "label": "Training DBSCAN Core/Noise Assignments",
        "provenance": "PREDICTED",
    },
    "algorithm_comparison": {
        "path": "results/algorithm_comparison.csv",
        "label": "Clustering Algorithm Comparison",
        "provenance": "PREDICTED",
    },
    "classification_comparison": {
        "path": "results/classification_model_comparison.csv",
        "label": "Module 5 RF vs XGBoost Validation Comparison",
        "provenance": "PREDICTED",
    },
    # --- Module 6 Unseen City (Chennai MTC) Inference ---
    "chennai_route_features": {
        "path": "inference/new_city_route_features.csv",
        "label": "Chennai MTC Route Features (4,611 routes)",
        "provenance": "ACTUAL + ESTIMATED",
    },
    "chennai_unserved_catalog": {
        "path": "inference/new_city_unserved_routes_catalog.csv",
        "label": "Chennai MTC Unserved Routes (677 routes)",
        "provenance": "ACTUAL",
    },
    "chennai_model_input": {
        "path": "inference/new_city_model_input.csv",
        "label": "Chennai MTC Preprocessed Model Matrix (3,934 rows)",
        "provenance": "ACTUAL + ESTIMATED",
    },
    "chennai_route_lookup": {
        "path": "inference/new_city_route_lookup.csv",
        "label": "Chennai MTC Active Route Lookup",
        "provenance": "ACTUAL",
    },
    "chennai_dist_comparison": {
        "path": "inference/phase2_feature_distribution_comparison.csv",
        "label": "Train vs Chennai Feature Range & Drift Check",
        "provenance": "ACTUAL + ESTIMATED",
    },
    "chennai_kmeans": {
        "path": "inference/new_city_kmeans_assignments.csv",
        "label": "Chennai K-Means Cluster Assignments",
        "provenance": "PREDICTED",
    },
    "chennai_dbscan": {
        "path": "inference/new_city_dbscan_assignments.csv",
        "label": "Chennai DBSCAN Distance-Rule Assignments",
        "provenance": "PREDICTED",
    },
    "chennai_all_evidence": {
        "path": "inference/new_city_all_routes_evidence.csv",
        "label": "Chennai Combined Features + Clusters Evidence",
        "provenance": "ACTUAL + PREDICTED",
    },
    "chennai_candidates": {
        "path": "inference/new_city_candidates.csv",
        "label": "Chennai Flagged Investigation Candidates",
        "provenance": "ACTUAL + PREDICTED",
    },
    "chennai_suggestions": {
        "path": "inference/optimization_suggestions.csv",
        "label": "Chennai Candidate Optimization Suggestions",
        "provenance": "ACTUAL + PREDICTED",
    },
    "chennai_merge_detail": {
        "path": "inference/merge_candidates_detail.csv",
        "label": "Chennai Merge Candidate Pair Details",
        "provenance": "ACTUAL + PREDICTED",
    },
    "chennai_split_detail": {
        "path": "inference/split_candidates_detail.csv",
        "label": "Chennai Split Candidate Route Details",
        "provenance": "ACTUAL + PREDICTED",
    },
    "chennai_frequency_detail": {
        "path": "inference/frequency_candidates_detail.csv",
        "label": "Chennai Frequency Candidate Route Details",
        "provenance": "ACTUAL + PREDICTED",
    },
    "chennai_unsupported_categories": {
        "path": "inference/unsupported_optimization_categories.csv",
        "label": "Unsupported Categories (Demand/Capacity Missing)",
        "provenance": "ACTUAL",
    },
    # --- Module 6 Simulation & Scenario Comparison ---
    "sim_baseline_features": {
        "path": "simulation/baseline_route_features.csv",
        "label": "Chennai Simulation Baseline Route Table",
        "provenance": "ACTUAL + ESTIMATED",
    },
    "sim_baseline_stops": {
        "path": "simulation/baseline_stop_coverage.csv",
        "label": "Chennai Baseline Stop Coverage & Coordinates",
        "provenance": "ACTUAL",
    },
    "sim_routes_merge": {
        "path": "simulation/SIMULATED_routes_merge.csv",
        "label": "Simulated Route Table (Merge Only)",
        "provenance": "SIMULATED",
    },
    "sim_routes_split": {
        "path": "simulation/SIMULATED_routes_split.csv",
        "label": "Simulated Route Table (Split Only)",
        "provenance": "SIMULATED",
    },
    "sim_routes_frequency": {
        "path": "simulation/SIMULATED_routes_frequency.csv",
        "label": "Simulated Route Table (Frequency Adjustment)",
        "provenance": "SIMULATED",
    },
    "sim_routes_combined": {
        "path": "simulation/SIMULATED_routes_combined.csv",
        "label": "Simulated Route Table (Combined Scenario)",
        "provenance": "SIMULATED",
    },
    "sim_change_log": {
        "path": "simulation/SIMULATED_change_log.csv",
        "label": "Simulation Route Change Log (822 actions)",
        "provenance": "SIMULATED",
    },
    "sim_stop_comparison": {
        "path": "simulation/SIMULATED_stop_coverage_comparison.csv",
        "label": "Current vs Simulated Stop Coverage Summary",
        "provenance": "ACTUAL + SIMULATED",
    },
    "sim_network_comparison": {
        "path": "simulation/SIMULATED_network_metrics_comparison.csv",
        "label": "Current vs Simulated Network Metrics",
        "provenance": "ACTUAL + SIMULATED",
    },
    "current_vs_simulated": {
        "path": "results/current_vs_simulated.csv",
        "label": "Detailed Current vs Simulated Metrics Matrix",
        "provenance": "ACTUAL + SIMULATED",
    },
    # --- Markdown documentation reports ---
    "report_eda": {
        "path": "reports/exploratory_analysis_report.md",
        "label": "Module 3 Exploratory Data Analysis Report",
        "provenance": "ACTUAL",
    },
    "report_eda_quality": {
        "path": "reports/eda_data_quality_summary.md",
        "label": "Module 3 Data Quality & Outlier Investigation Report",
        "provenance": "ACTUAL + ESTIMATED",
    },
    "report_module5": {
        "path": "reports/module5_model_report.md",
        "label": "Module 5 Model Training & Validation Report",
        "provenance": "PREDICTED",
    },
    "report_module6": {
        "path": "reports/inference_and_optimization_report.md",
        "label": "Module 6 Inference & Optimization Report",
        "provenance": "ACTUAL + PREDICTED + SIMULATED",
    },
}

STRING_DTYPES: dict[str, str] = {
    "city": "string",
    "route_id": "string",
    "original_route_id": "string",
    "route_short_name": "string",
    "route_long_name": "string",
    "length_method": "string",
    "operating_days": "string",
    "route_id_1": "string",
    "route_id_2": "string",
    "stop_id": "string",
    "stop_name": "string",
    "source_route_id": "string",
    "target_route_id": "string",
    "dbscan_cluster_MODEL_PREDICTION": "string",
}


def get_asset_path(key: str) -> tuple[Path | None, str | None]:
    """Resolve a logical asset key from DATA_PATHS to a Path object."""
    entry = DATA_PATHS.get(key)
    if entry is None:
        return None, f"Unknown asset key in DATA_PATHS: `{key}`"
    return BASE_DIR / entry["path"], None


@st.cache_data(show_spinner=False)
def load_csv_safe(rel_path: str) -> tuple[pd.DataFrame | None, str | None]:
    """Safely load a CSV file as a cached DataFrame while preserving string IDs."""
    p = BASE_DIR / rel_path
    if not p.exists():
        return None, f"Missing required CSV file: `{rel_path}`"
    try:
        header = pd.read_csv(p, nrows=0).columns.tolist()
        dtype_map = {k: v for k, v in STRING_DTYPES.items() if k in header}
        df = pd.read_csv(p, dtype=dtype_map, low_memory=False)
        return df, None
    except Exception as exc:
        return None, f"Failed to read `{rel_path}`: {exc}"


@st.cache_data(show_spinner=False)
def load_json_safe(rel_path: str) -> tuple[dict[str, Any] | list[Any] | None, str | None]:
    """Safely load a JSON configuration/metadata file."""
    p = BASE_DIR / rel_path
    if not p.exists():
        return None, f"Missing required JSON file: `{rel_path}`"
    try:
        with open(p, "r", encoding="utf-8") as f:
            return json.load(f), None
    except Exception as exc:
        return None, f"Failed to parse `{rel_path}`: {exc}"


@st.cache_data(show_spinner=False)
def load_text_safe(rel_path: str) -> tuple[str | None, str | None]:
    """Safely load a UTF-8 markdown or text report."""
    p = BASE_DIR / rel_path
    if not p.exists():
        return None, f"Missing required text file: `{rel_path}`"
    try:
        return p.read_text(encoding="utf-8"), None
    except Exception as exc:
        return None, f"Failed to read `{rel_path}`: {exc}"


def load_dataset(key: str) -> tuple[Any, str | None]:
    """Load any configured CSV, JSON, or Markdown asset using its DATA_PATHS key."""
    entry = DATA_PATHS.get(key)
    if entry is None:
        return None, f"Asset key `{key}` is not registered in modules.data_loader.DATA_PATHS."
    rel_path = entry["path"]
    suffix = Path(rel_path).suffix.lower()
    if suffix == ".csv":
        return load_csv_safe(rel_path)
    if suffix == ".json":
        return load_json_safe(rel_path)
    if suffix in {".md", ".txt"}:
        return load_text_safe(rel_path)
    if suffix == ".joblib":
        return load_joblib_safe(rel_path)
    return None, f"Unsupported file extension `{suffix}` for `{rel_path}`"


@st.cache_data(show_spinner=False)
def load_all_hourly_profiles(cities: tuple[str, ...]) -> tuple[pd.DataFrame | None, str | None]:
    """Load and concatenate processed/{city}_hourly_trip_counts.csv for training cities."""
    frames: list[pd.DataFrame] = []
    missing: list[str] = []
    for city in cities:
        df, err = load_csv_safe(f"processed/{city}_hourly_trip_counts.csv")
        if err is None and df is not None:
            frames.append(df)
        else:
            missing.append(city)
    if not frames:
        return None, f"No hourly trip count files found for cities: {', '.join(cities)}"
    combined = pd.concat(frames, ignore_index=True)
    note = f"Missing hourly files for: {', '.join(missing)}" if missing else None
    return combined, note


@st.cache_resource(show_spinner=False)
def load_joblib_safe(rel_path: str) -> tuple[object | None, str | None]:
    """
    Safely load a serialized .joblib model/transformer as a cached resource.
    Returns (None, reason) gracefully if missing or if native DLL policies block imports.
    """
    p = BASE_DIR / rel_path
    if not p.exists():
        return None, f"Missing serialized artifact: `{rel_path}`"
    try:
        obj = joblib.load(p)
        return obj, None
    except Exception as exc:
        return None, f"Optional model load skipped (`{rel_path}`): {type(exc).__name__}: {exc}"


@st.cache_data(show_spinner=False)
def list_visualizations(subdir: str = "") -> list[Path]:
    """Return sorted pre-rendered PNG chart paths under visualizations/{subdir}."""
    folder = BASE_DIR / "visualizations" / subdir if subdir else BASE_DIR / "visualizations"
    if not folder.exists():
        return []
    return sorted(p for p in folder.iterdir() if p.is_file() and p.suffix.lower() == ".png")


@st.cache_data(show_spinner=False)
def list_html_maps() -> list[Path]:
    """Return sorted interactive HTML map paths under visualizations/maps/."""
    folder = BASE_DIR / "visualizations" / "maps"
    if not folder.exists():
        return []
    return sorted(p for p in folder.iterdir() if p.is_file() and p.suffix.lower() == ".html")


@st.cache_data(show_spinner=False)
def load_combined_route_features(scope: str = "all") -> tuple[pd.DataFrame | None, str | None]:
    """
    Load route_features for training cities (8), unseen city Chennai MTC, or both,
    preserving string IDs and attaching read-only K-Means cluster labels (if available)
    and explicit length provenance labels without altering source files.
    """
    frames: list[pd.DataFrame] = []
    errors: list[str] = []

    if scope in {"all", "training"}:
        df_tr, err_tr = load_dataset("train_route_features")
        if err_tr or df_tr is None:
            errors.append(err_tr or "Missing training route features")
        else:
            part = df_tr.copy()
            part["dataset_role"] = "TRAINING CITY"
            df_kt, err_kt = load_dataset("kmeans_assignments")
            if err_kt is None and df_kt is not None and {"city", "route_id", "cluster"}.issubset(df_kt.columns):
                kt_map = df_kt[["city", "route_id", "cluster"]].copy()
                kt_map["cluster"] = kt_map["cluster"].map(
                    lambda v: f"Cluster {int(v)}" if pd.notna(v) else "Unserved / No Cluster"
                )
                part = part.merge(kt_map, on=["city", "route_id"], how="left")
                part["cluster_label"] = part["cluster"].fillna("Unserved / No Cluster")
                part = part.drop(columns=["cluster"])
            else:
                part["cluster_label"] = "Unavailable"
            frames.append(part)

    if scope in {"all", "unseen"}:
        df_ch, err_ch = load_dataset("chennai_route_features")
        if err_ch or df_ch is None:
            errors.append(err_ch or "Missing Chennai route features")
        else:
            part = df_ch.copy()
            part["dataset_role"] = "UNSEEN CITY (Chennai MTC)"
            df_kc, err_kc = load_dataset("chennai_kmeans")
            if (
                err_kc is None
                and df_kc is not None
                and {"city", "route_id", "kmeans_cluster_MODEL_PREDICTION"}.issubset(df_kc.columns)
            ):
                kc_map = df_kc[["city", "route_id", "kmeans_cluster_MODEL_PREDICTION"]].copy()
                kc_map["cluster_label"] = kc_map["kmeans_cluster_MODEL_PREDICTION"].map(
                    lambda v: f"Cluster {int(v)}" if pd.notna(v) else "Unserved / No Cluster"
                )
                part = part.merge(
                    kc_map[["city", "route_id", "cluster_label"]],
                    on=["city", "route_id"],
                    how="left",
                )
                part["cluster_label"] = part["cluster_label"].fillna("Unserved / No Cluster")
            else:
                part["cluster_label"] = "Unavailable"
            frames.append(part)

    if not frames:
        return None, "; ".join(errors) if errors else "No route feature datasets available."

    combined = pd.concat(frames, ignore_index=True)
    if "length_method" in combined.columns:
        combined["length_provenance"] = (
            combined["length_method"]
            .map(
                {
                    "shape": "ACTUAL (GTFS shapes)",
                    "stop_straight_line_estimate": "ESTIMATED (stop-chord km)",
                    "unmeasured": "ACTUAL (0 scheduled trips)",
                }
            )
            .fillna("ESTIMATED")
        )

    note = "; ".join(errors) if errors else None
    return combined, note


@st.cache_data(show_spinner=False)
def load_combined_model_features() -> tuple[pd.DataFrame | None, str | None]:
    """
    Load preprocessed numerical model matrices (`X_all.csv` and `new_city_model_input.csv`)
    joined by row position with their `route_lookup` city keys for safe EDA correlation.
    """
    parts: list[pd.DataFrame] = []
    errors: list[str] = []

    x_tr, e1 = load_dataset("train_X_all")
    lk_tr, e2 = load_dataset("train_lookup_all")
    if e1 or e2 or x_tr is None or lk_tr is None or len(x_tr) != len(lk_tr):
        errors.append(e1 or e2 or "Train model feature/lookup mismatch")
    else:
        tr = x_tr.copy()
        tr["city"] = lk_tr["city"].values
        parts.append(tr)

    x_ch, e3 = load_dataset("chennai_model_input")
    lk_ch, e4 = load_dataset("chennai_route_lookup")
    if e3 or e4 or x_ch is None or lk_ch is None or len(x_ch) != len(lk_ch):
        errors.append(e3 or e4 or "Chennai model feature/lookup mismatch")
    else:
        ch = x_ch.copy()
        ch["city"] = lk_ch["city"].values
        parts.append(ch)

    if not parts:
        return None, "; ".join(errors)
    return pd.concat(parts, ignore_index=True), ("; ".join(errors) if errors else None)
