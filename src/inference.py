"""Inference helpers for RouteRanker Module 6.

These helpers load the Module 5 models from models/module5/ and reuse the
fitted Module 4 RoutePreprocessor. No scaler, encoder, or model is refitted.
"""
from __future__ import annotations

from pathlib import Path
import sys

import joblib
import numpy as np
import pandas as pd
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import LabelEncoder

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

MODULE4_DIR = PROJECT_ROOT / "data" / "processed" / "module4"
MODULE5_DIR = PROJECT_ROOT / "models" / "module5"
MODULE2_FILE = PROJECT_ROOT / "data" / "processed" / "all_cities_route_features.csv"


def _normalise_keys(frame: pd.DataFrame) -> pd.DataFrame:
    """Return a copy with stable city and route identifiers."""
    result = frame.copy()
    if "city" in result:
        result["city"] = result["city"].astype("string").str.strip().str.lower()
    if "route_id" in result:
        result["route_id"] = result["route_id"].astype("string").str.strip()
    if "route_name" in result:
        result["route_name"] = result["route_name"].astype("string")
    return result


def load_module4():
    """Load Module 4 matrices and the fitted preprocessing object."""
    train_path = MODULE4_DIR / "train_preprocessed.csv"
    valid_path = MODULE4_DIR / "validation_preprocessed.csv"
    feature_path = MODULE4_DIR / "feature_list.csv"
    prep_path = MODULE4_DIR / "preprocessor.joblib"
    for path in (train_path, valid_path, feature_path, prep_path):
        if not path.is_file():
            raise FileNotFoundError(
                f"Required Module 4 file is missing: {path}\n"
                "Run python run_module4_RouteRanker.py from D:\\RouteRanker."
            )

    train = pd.read_csv(train_path, dtype={"city": "string", "route_id": "string", "route_name": "string"})
    valid = pd.read_csv(valid_path, dtype={"city": "string", "route_id": "string", "route_name": "string"})
    feature_table = pd.read_csv(feature_path)
    if "feature" not in feature_table:
        raise ValueError(f"{feature_path} must contain a 'feature' column.")
    features = feature_table["feature"].dropna().astype(str).tolist()
    missing = [c for c in features if c not in train.columns or c not in valid.columns]
    if missing:
        raise ValueError(f"Module 4 train/validation data is missing model features: {missing}")
    if not features:
        raise ValueError("Module 4 feature_list.csv has no features.")
    for name, df in (("training", train), ("validation", valid)):
        if df.empty:
            raise ValueError(f"Module 4 {name} dataset is empty.")
        vals = df[features].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
        if not np.isfinite(vals).all():
            raise ValueError(f"Module 4 {name} features contain missing or infinite values.")

    # Module 4 fits the RoutePreprocessor on training only. The saved object
    # must reproduce the ordered feature names in feature_list.csv.
    prep = joblib.load(prep_path)
    fitted_names = list(getattr(prep, "feature_names", features))
    if fitted_names != features:
        raise ValueError(
            "The saved preprocessor's feature_names order does not match "
            "Module 4 feature_list.csv. Re-run Module 4 and then Module 5."
        )
    return _normalise_keys(train), _normalise_keys(valid), features, prep


def load_models():
    """Load all Module 5 model files and the saved Module 4 preprocessor."""
    required = {
        "kmeans": MODULE5_DIR / "kmeans_model.joblib",
        "dbscan": MODULE5_DIR / "dbscan_model.joblib",
        "random_forest": MODULE5_DIR / "random_forest_city_diagnostic.joblib",
        "xgboost": MODULE5_DIR / "xgboost_city_diagnostic.joblib",
    }
    missing = [path for path in required.values() if not path.is_file()]
    if missing:
        raise FileNotFoundError(
            "Required Module 5 model file(s) are missing:\n"
            + "\n".join(str(p) for p in missing)
            + "\nRun python run_module5_RouteRanker.py first."
        )

    train, valid, features, prep = load_module4()
    models = {name: joblib.load(path) for name, path in required.items()}
    models["prep"] = prep
    models["features"] = features
    models["city_classes"] = np.sort(train["city"].dropna().astype(str).unique())

    for name in ("kmeans", "dbscan", "random_forest", "xgboost"):
        expected = getattr(models[name], "n_features_in_", len(features))
        if int(expected) != len(features):
            raise ValueError(
                f"Saved {name} expects {expected} features, but Module 4 lists {len(features)}. "
                "The Module 4/5 models may be from different runs."
            )
    return models


def check_columns(raw: pd.DataFrame) -> None:
    """Check source route features needed by the fitted Module 4 pipeline."""
    required = {
        "city", "route_id", "route_name", "n_trips", "n_unique_stops",
        "length_km", "length_method", "peak_hour",
        "trips_morning", "trips_afternoon", "trips_evening", "trips_night",
        "avg_speed_kmh",
    }
    missing = sorted(required - set(raw.columns))
    if missing:
        raise ValueError(
            "Input data is missing Module-2 route feature columns required by "
            f"Module 4 preprocessing: {missing}"
        )
    if raw.empty:
        raise ValueError("No route rows were supplied for inference.")
    for col in ("city", "route_id"):
        if raw[col].isna().any():
            raise ValueError(f"Input column {col!r} contains missing identifiers.")


def assign_data_roles(raw: pd.DataFrame, train: pd.DataFrame | None = None,
                      valid: pd.DataFrame | None = None) -> pd.DataFrame:
    """Tag rows as seen training, held-out validation, or unseen feed."""
    if train is None or valid is None:
        train, valid, _, _ = load_module4()
    d = _normalise_keys(raw)
    tr = _normalise_keys(train)
    va = _normalise_keys(valid)
    key = lambda df: df["city"].astype(str) + "|" + df["route_id"].astype(str)
    train_keys = set(key(tr))
    valid_keys = set(key(va))
    row_keys = key(d)
    train_role = "train (seen by the models)"
    valid_role = "validation (unseen routes)"
    new_role = "unseen feed (not in Module-4 training set)"
    d["data_role"] = np.select(
        [row_keys.isin(train_keys), row_keys.isin(valid_keys)],
        [train_role, valid_role],
        default=new_role,
    )
    return d


def prepare_new(raw: pd.DataFrame, prep):
    """Apply Module 2 derived fields and the already fitted Module 4 preprocessor."""
    from src import preprocessing as pp

    source = _normalise_keys(raw)
    check_columns(source)
    derived = pp.add_derived(source)
    transformed = prep.transform(derived)

    feature_names = list(getattr(prep, "feature_names", []))
    if isinstance(transformed, pd.DataFrame):
        X = transformed.copy()
        if feature_names:
            missing = [c for c in feature_names if c not in X.columns]
            if missing:
                raise ValueError(f"Preprocessor output is missing fitted feature columns: {missing}")
            X = X.loc[:, feature_names]
    else:
        if not feature_names:
            raise TypeError("Preprocessor returned an array but has no feature_names attribute.")
        X = pd.DataFrame(transformed, columns=feature_names, index=derived.index)

    values = X.to_numpy(dtype=float)
    if not np.isfinite(values).all():
        raise ValueError("Inference features contain missing or infinite values after Module 4 transformation.")
    return derived, X


def dbscan_infer(model, X_new):
    """Approximate DBSCAN inference: nearest training core point within eps.

    DBSCAN has no native predict method. The returned distances are to the
    nearest fitted core point; points farther than eps receive label -1.
    """
    X_new = np.asarray(X_new, dtype=float)
    labels = np.full(len(X_new), -1, dtype=int)
    distances_out = np.full(len(X_new), np.inf, dtype=float)
    core_points = np.asarray(getattr(model, "components_", np.empty((0, X_new.shape[1]))), dtype=float)
    core_indices = np.asarray(getattr(model, "core_sample_indices_", np.array([], dtype=int)), dtype=int)
    if len(X_new) == 0 or len(core_points) == 0 or len(core_indices) == 0:
        return labels, distances_out

    core_labels = np.asarray(model.labels_, dtype=int)[core_indices]
    nn = NearestNeighbors(n_neighbors=1, metric=getattr(model, "metric", "euclidean"))
    nn.fit(core_points)
    distances, indices = nn.kneighbors(X_new)
    nearest_distance = distances[:, 0]
    within = nearest_distance <= float(model.eps)
    labels[within] = core_labels[indices[within, 0]]
    distances_out = nearest_distance.astype(float)
    return labels, distances_out


def name_clusters(profile: pd.DataFrame) -> dict:
    """Create human-readable descriptions using original-unit cluster medians."""
    if profile is None or profile.empty:
        return {}
    required = {"n_trips"}
    if not required.issubset(profile.columns):
        return {int(i): f"Cluster {i}: similar scheduled-service features" for i in profile.index}

    trips = pd.to_numeric(profile["n_trips"], errors="coerce")
    q1, q3 = trips.quantile([0.25, 0.75])
    descriptions = {}
    for cluster_id, row in profile.iterrows():
        median_trips = float(pd.to_numeric(pd.Series([row["n_trips"]]), errors="coerce").iloc[0])
        if median_trips <= 2:
            service = "very few scheduled trips"
        elif median_trips <= q1:
            service = "relatively few scheduled trips"
        elif median_trips >= q3:
            service = "relatively many scheduled trips"
        else:
            service = "moderate scheduled trip count"

        details = []
        if "n_unique_stops" in row and pd.notna(row["n_unique_stops"]):
            details.append(f"median {float(row['n_unique_stops']):.0f} stops")
        if "length_km" in row and pd.notna(row["length_km"]):
            details.append(f"median estimated length {float(row['length_km']):.1f} km")
        suffix = "; " + ", ".join(details) if details else ""
        descriptions[int(cluster_id)] = f"Cluster {cluster_id}: {service}{suffix}"
    return descriptions


def run_inference(raw: pd.DataFrame, models: dict, cluster_names: dict):
    """Return derived data, transformed features and saved-model inference outputs."""
    d, X = prepare_new(raw, models["prep"])
    matrix = X.to_numpy(dtype=float)

    kmeans = models["kmeans"]
    k_labels = kmeans.predict(matrix).astype(int)
    distances = kmeans.transform(matrix)
    nearest_centroid_distance = distances.min(axis=1)

    db_labels, db_distances = dbscan_infer(models["dbscan"], matrix)

    xgb = models["xgboost"]
    probabilities = xgb.predict_proba(matrix)
    best_positions = probabilities.argmax(axis=1)
    model_classes = np.asarray(getattr(xgb, "classes_", np.arange(probabilities.shape[1])))
    encoded_predictions = model_classes[best_positions].astype(int)
    city_classes = np.asarray(models["city_classes"], dtype=str)
    if encoded_predictions.min(initial=0) < 0 or encoded_predictions.max(initial=0) >= len(city_classes):
        raise ValueError(
            "XGBoost class indices do not align with the sorted Module 5 training-city labels. "
            "Check that the saved classifier and Module 4 dataset are from the same run."
        )
    closest_feed = city_classes[encoded_predictions]
    confidence = probabilities.max(axis=1)

    out = pd.DataFrame({
        "city": d["city"].astype(str).to_numpy(),
        "route_id": d["route_id"].astype(str).to_numpy(),
        "route_name": d["route_name"].astype("string").to_numpy() if "route_name" in d else "",
        "kmeans_cluster": k_labels,
        "kmeans_cluster_description": [cluster_names.get(int(x), f"Cluster {int(x)}") for x in k_labels],
        "dist_to_centroid": nearest_centroid_distance,
        "dbscan_label": db_labels,
        "dbscan_distance_to_core": db_distances,
        "closest_known_feed": closest_feed,
        "closest_feed_probability": confidence,
    })
    return d, X, out
