"""Model helpers used by RouteRanker Module 5.

Place this file at D:/RouteRanker/src/modeling.py.
It reads the already-preprocessed Module 4 CSVs; it does not refit the
Module 4 scaler or encoder.
"""
from __future__ import annotations

from itertools import combinations
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN, KMeans
from sklearn.metrics import (
    accuracy_score,
    adjusted_rand_score,
    davies_bouldin_score,
    f1_score,
    precision_recall_fscore_support,
    silhouette_score,
)
from sklearn.neighbors import NearestNeighbors


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODULE4_DIR = PROJECT_ROOT / "data" / "processed" / "module4"


def load_module4():
    """Load the saved Module 4 train/validation matrices and ordered features."""
    train_path = MODULE4_DIR / "train_preprocessed.csv"
    valid_path = MODULE4_DIR / "validation_preprocessed.csv"
    feature_path = MODULE4_DIR / "feature_list.csv"
    missing = [p for p in (train_path, valid_path, feature_path) if not p.is_file()]
    if missing:
        raise FileNotFoundError(
            "Required Module 4 output(s) are missing:\n"
            + "\n".join(str(p) for p in missing)
            + "\nRun python run_module4_RouteRanker.py from D:\\RouteRanker first."
        )

    train = pd.read_csv(train_path)
    valid = pd.read_csv(valid_path)
    feature_table = pd.read_csv(feature_path)
    if "feature" not in feature_table.columns:
        raise ValueError(f"No 'feature' column found in {feature_path}")
    features = feature_table["feature"].dropna().astype(str).tolist()
    if not features:
        raise ValueError("Module 4 feature_list.csv contains no model features.")

    required_ids = {"city", "route_id", "route_name"}
    for name, frame in (("training", train), ("validation", valid)):
        missing_cols = (required_ids | set(features)) - set(frame.columns)
        if missing_cols:
            raise ValueError(f"Module 4 {name} CSV is missing columns: {sorted(missing_cols)}")
        if frame.empty:
            raise ValueError(f"Module 4 {name} CSV is empty.")
        values = frame[features].to_numpy(dtype=float)
        if not np.isfinite(values).all():
            raise ValueError(f"Module 4 {name} features contain NaN or infinite values.")

    if train[features].columns.tolist() != valid[features].columns.tolist():
        raise ValueError("Training and validation feature columns are not in the same order.")
    return train, valid, features


def _safe_silhouette(X: np.ndarray, labels: np.ndarray, sample_size: int = 4000, seed: int = 42) -> float:
    labels = np.asarray(labels)
    unique = np.unique(labels)
    if len(X) < 3 or len(unique) < 2 or len(unique) >= len(X):
        return float("nan")
    try:
        return float(
            silhouette_score(
                X,
                labels,
                sample_size=min(sample_size, len(X)) if len(X) > sample_size else None,
                random_state=seed,
            )
        )
    except (ValueError, FloatingPointError):
        return float("nan")


def kmeans_sweep(X, k_values: Iterable[int], seed: int = 42) -> pd.DataFrame:
    """Evaluate candidate K values using inertia, silhouette and Davies-Bouldin."""
    X = np.asarray(X, dtype=float)
    rows = []
    for k in k_values:
        model = KMeans(n_clusters=int(k), n_init=10, random_state=seed)
        labels = model.fit_predict(X)
        n_labels = len(np.unique(labels))
        sil = _safe_silhouette(X, labels, sample_size=4000, seed=seed)
        try:
            dbi = float(davies_bouldin_score(X, labels)) if 1 < n_labels < len(X) else float("nan")
        except (ValueError, FloatingPointError):
            dbi = float("nan")
        rows.append({"k": int(k), "inertia": float(model.inertia_), "silhouette": sil, "davies_bouldin": dbi})
    return pd.DataFrame(rows)


def elbow_k(sweep: pd.DataFrame) -> int:
    """Estimate the elbow as the largest distance from the endpoint line."""
    d = sweep.dropna(subset=["k", "inertia"]).sort_values("k")
    if len(d) < 3:
        return int(d.iloc[0]["k"]) if len(d) else 3
    x = d["k"].to_numpy(dtype=float)
    y = d["inertia"].to_numpy(dtype=float)
    x_norm = (x - x.min()) / max(x.max() - x.min(), 1e-12)
    y_norm = (y - y.min()) / max(y.max() - y.min(), 1e-12)
    # Distance to straight line from first to last point.
    x1, y1, x2, y2 = x_norm[0], y_norm[0], x_norm[-1], y_norm[-1]
    denom = np.hypot(y2 - y1, x2 - x1)
    distances = np.abs((y2-y1)*x_norm - (x2-x1)*y_norm + x2*y1 - y2*x1) / max(denom, 1e-12)
    return int(x[int(np.argmax(distances))])


def choose_k(sweep: pd.DataFrame) -> int:
    """Choose the highest-silhouette K from 3..8, with no tiny clusters checked separately by caller."""
    candidates = sweep[sweep["k"].between(3, 8) & sweep["silhouette"].notna()]
    if candidates.empty:
        candidates = sweep[sweep["silhouette"].notna()]
    if candidates.empty:
        return elbow_k(sweep)
    return int(candidates.loc[candidates["silhouette"].idxmax(), "k"])


def kmeans_stability(X, k: int, seed: int = 42, repeats: int = 5) -> np.ndarray:
    """Compare KMeans assignments across independent initialisations using ARI."""
    X = np.asarray(X, dtype=float)
    labels = []
    for i in range(repeats):
        model = KMeans(n_clusters=int(k), n_init=1, random_state=seed + i).fit(X)
        labels.append(model.labels_)
    if len(labels) < 2:
        return np.array([], dtype=float)
    return np.asarray([adjusted_rand_score(labels[0], other) for other in labels[1:]], dtype=float)


def cluster_profile(route_data: pd.DataFrame, labels, profile_features: Iterable[str]) -> pd.DataFrame:
    """Summarise original-unit route characteristics by cluster (median + route count)."""
    features = [c for c in profile_features if c in route_data.columns]
    if not features:
        raise ValueError("None of the requested profile features exist in the route data.")
    if len(route_data) != len(labels):
        raise ValueError("Route data and cluster labels have different lengths.")
    work = route_data[features].apply(pd.to_numeric, errors="coerce").copy()
    work["cluster"] = np.asarray(labels)
    grouped = work.groupby("cluster")
    profile = grouped[features].median()
    profile.insert(0, "routes", grouped.size())
    return profile


def top_features(processed_train: pd.DataFrame, labels, features: Iterable[str], top_n: int = 3):
    """Return most distinctive cluster features by absolute mean standardized value."""
    features = [c for c in features if c in processed_train.columns]
    if len(processed_train) != len(labels):
        raise ValueError("Training data and cluster labels have different lengths.")
    data = processed_train[features].apply(pd.to_numeric, errors="coerce").copy()
    data["cluster"] = np.asarray(labels)
    means = data.groupby("cluster")[features].mean()
    out = {}
    for cluster_id, row in means.iterrows():
        ordered = row.abs().sort_values(ascending=False).head(top_n).index
        out[int(cluster_id)] = [(name, float(row[name])) for name in ordered]
    return out


def dbscan_grid(X, eps_values: Iterable[float], min_samples_values: Iterable[int], seed: int = 42) -> pd.DataFrame:
    """Tune DBSCAN on a deterministic sample to keep parameter exploration practical.

    The final DBSCAN model is still fitted on the full training set by the runner.
    """
    X = np.asarray(X, dtype=float)
    rng = np.random.RandomState(seed)
    sample_size = min(5000, len(X))
    indices = rng.choice(len(X), sample_size, replace=False) if sample_size < len(X) else np.arange(len(X))
    Xs = X[indices]
    rows = []
    for ms in min_samples_values:
        for eps in eps_values:
            labels = DBSCAN(eps=float(eps), min_samples=int(ms), n_jobs=-1).fit_predict(Xs)
            clusters = sorted(set(labels) - {-1})
            non_noise = labels >= 0
            noise_pct = 100.0 * float((labels == -1).mean())
            sil = _safe_silhouette(Xs[non_noise], labels[non_noise], sample_size=2500, seed=seed) if len(clusters) >= 2 else float("nan")
            rows.append({
                "eps": float(eps),
                "min_samples": int(ms),
                "clusters": int(len(clusters)),
                "noise_pct": noise_pct,
                "silhouette": sil,
            })
    return pd.DataFrame(rows)


def choose_dbscan(grid: pd.DataFrame):
    """Prefer >=2 clusters, 1-15% noise, and best non-noise silhouette."""
    candidates = grid[(grid["clusters"] >= 2) & grid["noise_pct"].between(1, 15) & grid["silhouette"].notna()]
    if candidates.empty:
        candidates = grid[(grid["clusters"] >= 2) & grid["silhouette"].notna()]
    if candidates.empty:
        candidates = grid[grid["clusters"] >= 2]
    if candidates.empty:
        return None
    if candidates["silhouette"].notna().any():
        return candidates.loc[candidates["silhouette"].idxmax()]
    return candidates.sort_values("noise_pct").iloc[0]


def kdistance(X, k: int):
    """Sorted distance to the k-th nearest neighbour (excluding the point itself)."""
    X = np.asarray(X, dtype=float)
    if len(X) <= k:
        raise ValueError(f"kdistance requires more than k={k} rows; got {len(X)}.")
    nn = NearestNeighbors(n_neighbors=int(k), n_jobs=-1).fit(X)
    distances, _ = nn.kneighbors(X)
    return np.sort(distances[:, -1])


def dbscan_assign(model: DBSCAN, X_new) -> np.ndarray:
    """Approximate DBSCAN inference: nearest fitted core point within eps, else noise (-1)."""
    X_new = np.asarray(X_new, dtype=float)
    if not len(X_new):
        return np.array([], dtype=int)
    core_indices = getattr(model, "core_sample_indices_", np.array([], dtype=int))
    if len(core_indices) == 0:
        return np.full(len(X_new), -1, dtype=int)
    core_points = np.asarray(model.components_, dtype=float)
    core_labels = np.asarray(model.labels_)[core_indices]
    nn = NearestNeighbors(n_neighbors=1, n_jobs=-1).fit(core_points)
    distances, positions = nn.kneighbors(X_new)
    assigned = core_labels[positions[:, 0]].astype(int)
    assigned[distances[:, 0] > float(model.eps)] = -1
    return assigned


def class_metrics(y_true, y_pred, classes):
    """Return aggregate classification metrics, per-class metrics and confusion matrix."""
    from sklearn.metrics import confusion_matrix

    labels = np.arange(len(classes))
    accuracy = float(accuracy_score(y_true, y_pred))
    precision, recall, f1, support = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, average="macro", zero_division=0
    )
    metrics = {
        "accuracy": accuracy,
        "precision_macro": float(precision),
        "recall_macro": float(recall),
        "f1_macro": float(f1),
    }
    p, r, f, s = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, average=None, zero_division=0
    )
    per_class = pd.DataFrame({
        "city": list(classes),
        "precision": p,
        "recall": r,
        "f1": f,
        "support": s.astype(int),
    })
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    return metrics, per_class, cm
