"""Cached loading and integration of existing Modules 1-6 artifacts."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import json
import re

import pandas as pd
import streamlit as st

from config import find_project_root


@dataclass
class DashboardData:
    root: Path
    routes: pd.DataFrame
    prepared: pd.DataFrame
    assignments: pd.DataFrame
    network: pd.DataFrame
    hourly: pd.DataFrame
    stop_locations: pd.DataFrame
    optimization_suggestions: pd.DataFrame
    merge_candidates: pd.DataFrame
    split_candidates: pd.DataFrame
    review_candidates: pd.DataFrame
    simulated_network: pd.DataFrame
    comparison_metrics: pd.DataFrame
    classification_status: pd.DataFrame
    kmeans_metrics: pd.DataFrame
    dbscan_metrics: pd.DataFrame
    model_metadata: dict[str, object]
    warnings: list[str] = field(default_factory=list)


def _first_file(candidates: list[Path]) -> Path | None:
    return next((path for path in candidates if path.is_file()), None)


def module6_root(root: Path) -> Path:
    nested = root / "Module6_Submission"
    if nested.is_dir():
        return nested
    return root


def _city_slug(value: str) -> str:
    name = Path(value).stem.casefold()
    name = re.sub(r"^route_features", "", name)
    name = re.sub(r"^stop_usage", "", name)
    name = re.sub(r"^route_hour_features", "", name)
    name = re.sub(r"[()\s_-]+", "", name)
    aliases = {
        "banglore": "bengaluru", "bengaluru": "bengaluru", "blr": "bengaluru",
        "channie": "chennai", "chennai": "chennai", "hydrabad": "hyderabad",
        "hyderabad": "hyderabad", "delhi": "delhi", "pune": "pune",
        "kolkata": "kolkata", "mumbai": "mumbai",
    }
    for fragment, city in aliases.items():
        if fragment in name:
            return city
    return ""


def _read_csv(path: Path, *, ids: bool = True) -> pd.DataFrame:
    dtype = {"city": "string", "route_id": "string", "overlap_partner": "string"} if ids else None
    return pd.read_csv(path, dtype=dtype, low_memory=False)


@st.cache_data(show_spinner=False)
def load_raw_routes(root_string: str) -> tuple[pd.DataFrame, list[str]]:
    root = Path(root_string)
    candidate_dirs = [
        root / "Module6_Submission" / "data" / "raw",
        root / "data" / "raw",
        root,
    ]
    paths: list[Path] = []
    for directory in candidate_dirs:
        if directory.is_dir():
            paths = sorted(directory.glob("route_features*.csv"))
            if paths:
                break
    if not paths:
        return pd.DataFrame(), ["No route_features*.csv inputs were found. Route-level charts are unavailable."]

    frames: list[pd.DataFrame] = []
    warnings: list[str] = []
    for path in paths:
        try:
            frame = _read_csv(path)
        except Exception as exc:
            warnings.append(f"Could not read {path.name}: {exc}")
            continue
        if "city" not in frame and _city_slug(path.name):
            frame["city"] = _city_slug(path.name)
        missing = {"city", "route_id"} - set(frame.columns)
        if missing:
            warnings.append(f"Skipped {path.name}: missing {', '.join(sorted(missing))}.")
            continue
        frame["city"] = frame["city"].astype("string").str.strip().str.casefold()
        frame["route_id"] = frame["route_id"].astype("string").str.strip().str.replace(r"\.0$", "", regex=True)
        frame["source_file"] = path.name
        frames.append(frame)
    if not frames:
        return pd.DataFrame(), warnings + ["No usable route feature table was found."]

    routes = pd.concat(frames, ignore_index=True, sort=False)
    duplicates = routes.duplicated(["city", "route_id"], keep=False)
    if duplicates.any():
        warnings.append(f"Found {int(duplicates.sum())} rows with repeated city/route keys. They remain visible; model joins are disabled for duplicate keys.")
    return routes, warnings


@st.cache_data(show_spinner=False)
def load_prepared_dataset(root_string: str) -> tuple[pd.DataFrame, list[str]]:
    root = Path(root_string)
    path = _first_file([
        root / "data" / "processed" / "routes_ml_ready.csv",
        root / "Module6_Submission" / "data" / "processed" / "routes_ml_ready.csv",
    ])
    if path is None:
        return pd.DataFrame(), ["Prepared Module 4 dataset was not found."]
    try:
        frame = _read_csv(path)
    except Exception as exc:
        return pd.DataFrame(), [f"Could not read prepared data: {exc}"]
    return frame, []


@st.cache_data(show_spinner=False)
def load_assignments(root_string: str) -> tuple[pd.DataFrame, list[str]]:
    root = Path(root_string)
    m6 = module6_root(root)
    path = _first_file([
        m6 / "results" / "network_model_assignments.csv",
        root / "results" / "network_model_assignments.csv",
        root / "results" / "cluster_assignments.csv",
    ])
    if path is None:
        return pd.DataFrame(), ["Saved cluster assignment results were not found."]
    try:
        assignments = _read_csv(path)
    except Exception as exc:
        return pd.DataFrame(), [f"Could not read saved cluster assignments: {exc}"]
    if "city" in assignments:
        assignments["city"] = assignments["city"].astype("string").str.strip().str.casefold()
    if "route_id" in assignments:
        assignments["route_id"] = assignments["route_id"].astype("string").str.strip().str.replace(r"\.0$", "", regex=True)
    return assignments, []


def _load_optional_csv(root: Path, names: list[Path], label: str, warnings: list[str]) -> pd.DataFrame:
    path = _first_file(names)
    if path is None:
        warnings.append(f"{label} file is not available.")
        return pd.DataFrame()
    try:
        return _read_csv(path)
    except Exception as exc:
        warnings.append(f"Could not read {label}: {exc}")
        return pd.DataFrame()


def _load_model_metadata(root: Path, warnings: list[str]) -> dict[str, object]:
    m6 = module6_root(root)
    model_index = _first_file([root / "models" / "model_index.json", m6 / "models" / "model_index.json"])
    if model_index is None:
        warnings.append("Saved model index was not found.")
        return {}
    folder = model_index.parent
    metadata: dict[str, object] = {}
    for key, filename in (("model_index", "model_index.json"), ("kmeans_selected", "kmeans_k3.json"), ("dbscan", "dbscan_model.json")):
        path = folder / filename
        if not path.is_file():
            continue
        try:
            metadata[key] = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            warnings.append(f"Could not read model metadata {path.name}: {exc}")
    return metadata


@st.cache_data(show_spinner=False)
def load_hourly_data(root_string: str) -> tuple[pd.DataFrame, list[str]]:
    root = Path(root_string)
    dirs = [root, root / "data" / "raw", root / "Module6_Submission" / "data" / "raw"]
    paths: list[Path] = []
    seen: set[Path] = set()
    for directory in dirs:
        if not directory.is_dir():
            continue
        for path in sorted(directory.glob("route_hour_features*.csv")):
            if path.resolve() not in seen:
                paths.append(path)
                seen.add(path.resolve())
    if not paths:
        return pd.DataFrame(), ["No route-hour feature files were found; hourly charts are hidden."]
    frames = []
    warnings = []
    for path in paths:
        try:
            frame = _read_csv(path)
        except Exception as exc:
            warnings.append(f"Could not read hourly data {path.name}: {exc}")
            continue
        if "city" not in frame:
            city = _city_slug(path.name)
            if city:
                frame["city"] = city
        if "hour" not in frame or "trips_all" not in frame:
            warnings.append(f"Skipped {path.name}: hour or trips_all is missing.")
            continue
        frames.append(frame)
    return (pd.concat(frames, ignore_index=True, sort=False) if frames else pd.DataFrame(), warnings)


@st.cache_data(show_spinner=False)
def load_stop_locations(root_string: str) -> tuple[pd.DataFrame, list[str]]:
    root = Path(root_string)
    candidate_dirs = [
        root,
        root / "data" / "raw",
        root / "Module6_Submission" / "data" / "raw",
    ]
    paths: list[Path] = []
    seen: set[Path] = set()
    for directory in candidate_dirs:
        if not directory.is_dir():
            continue
        for path in sorted(directory.glob("stop_usage*.csv")):
            resolved = path.resolve()
            if resolved not in seen:
                paths.append(path)
                seen.add(resolved)
    if not paths:
        return pd.DataFrame(), ["No stop-location files were found."]
    frames = []
    warnings = []
    required = {"stop_id", "stop_lat", "stop_lon"}
    for path in paths:
        try:
            frame = _read_csv(path)
        except Exception as exc:
            warnings.append(f"Could not read stop data {path.name}: {exc}")
            continue
        if not required.issubset(frame.columns):
            warnings.append(f"Skipped {path.name}: it does not contain stop coordinates.")
            continue
        if "city" not in frame:
            inferred = _city_slug(path.name)
            if inferred:
                frame["city"] = inferred
        frame["stop_lat"] = pd.to_numeric(frame["stop_lat"], errors="coerce")
        frame["stop_lon"] = pd.to_numeric(frame["stop_lon"], errors="coerce")
        valid = frame["stop_lat"].between(-90, 90) & frame["stop_lon"].between(-180, 180)
        invalid_count = int((~valid).sum())
        if invalid_count:
            warnings.append(f"{path.name}: {invalid_count} rows without valid coordinates are omitted from the coordinate chart only.")
        frame = frame.loc[valid].copy()
        if not frame.empty:
            frames.append(frame)
    return (pd.concat(frames, ignore_index=True, sort=False) if frames else pd.DataFrame(), warnings)


def load_dashboard_data(project_root: Path | None = None) -> DashboardData:
    root = (project_root or find_project_root()).resolve()
    routes, warnings = load_raw_routes(str(root))
    prepared, extra = load_prepared_dataset(str(root)); warnings.extend(extra)
    assignments, extra = load_assignments(str(root)); warnings.extend(extra)
    hourly, extra = load_hourly_data(str(root)); warnings.extend(extra)
    stops, extra = load_stop_locations(str(root)); warnings.extend(extra)
    m6 = module6_root(root)
    optimization = _load_optional_csv(root, [m6 / "results" / "optimization_suggestions.csv", root / "results" / "optimization_suggestions.csv"], "Optimization suggestions", warnings)
    merge = _load_optional_csv(root, [m6 / "results" / "merge_review_candidates.csv", root / "results" / "merge_review_candidates.csv"], "Merge-review candidates", warnings)
    split = _load_optional_csv(root, [m6 / "results" / "split_review_candidates.csv", root / "results" / "split_review_candidates.csv"], "Split-review candidates", warnings)
    review = _load_optional_csv(root, [m6 / "results" / "potential_route_review.csv", root / "results" / "potential_route_review.csv"], "Route-review candidates", warnings)
    simulated = _load_optional_csv(root, [m6 / "data" / "simulation" / "simulated_network_frequency_scenario.csv", root / "data" / "simulation" / "simulated_network_frequency_scenario.csv"], "Simulated network", warnings)
    comparison = _load_optional_csv(root, [m6 / "results" / "current_vs_simulated_network_metrics.csv", root / "results" / "current_vs_simulated_network_metrics.csv"], "Current-versus-simulated metrics", warnings)
    classification = _load_optional_csv(root, [m6 / "results" / "classification_availability.csv", m6 / "results" / "classification_metrics.csv", root / "results" / "classification_metrics.csv"], "Classifier availability", warnings)
    kmeans_metrics = _load_optional_csv(root, [root / "results" / "kmeans_metrics.csv", m6 / "results" / "module5_kmeans_metrics.csv"], "K-Means metrics", warnings)
    dbscan_metrics = _load_optional_csv(root, [root / "results" / "dbscan_metrics.csv", m6 / "results" / "module5_dbscan_metrics.csv"], "DBSCAN metrics", warnings)
    model_metadata = _load_model_metadata(root, warnings)

    network = routes.copy()
    if not routes.empty and not assignments.empty and {"city", "route_id"}.issubset(assignments.columns):
        route_dup = routes.duplicated(["city", "route_id"]).any()
        assignment_dup = assignments.duplicated(["city", "route_id"]).any()
        if route_dup or assignment_dup:
            warnings.append("Cluster assignments were not joined because route keys are not unique in both tables.")
        else:
            model_columns = [column for column in assignments.columns if column not in {"route_name", "split"}]
            network = routes.merge(assignments[model_columns], on=["city", "route_id"], how="left", validate="one_to_one", suffixes=("", "_model"))
            if "kmeans_cluster" in network and network["kmeans_cluster"].isna().any():
                warnings.append(f"Cluster assignments are missing for {int(network['kmeans_cluster'].isna().sum())} route rows.")

    return DashboardData(
        root=root,
        routes=routes,
        prepared=prepared,
        assignments=assignments,
        network=network,
        hourly=hourly,
        stop_locations=stops,
        optimization_suggestions=optimization,
        merge_candidates=merge,
        split_candidates=split,
        review_candidates=review,
        simulated_network=simulated,
        comparison_metrics=comparison,
        classification_status=classification,
        kmeans_metrics=kmeans_metrics,
        dbscan_metrics=dbscan_metrics,
        model_metadata=model_metadata,
        warnings=warnings,
    )
