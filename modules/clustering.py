"""Descriptive helpers for the saved Module 5/6 clustering artifacts."""
from __future__ import annotations

import pandas as pd
import numpy as np
import streamlit as st


def cluster_counts(assignments: pd.DataFrame, column: str, city: str | None = None) -> pd.DataFrame:
    if assignments.empty or column not in assignments:
        return pd.DataFrame(columns=["cluster", "routes"])
    frame = assignments
    if city and city.casefold() != "all cities" and "city" in frame:
        frame = frame.loc[frame["city"].astype("string").str.casefold().eq(city.casefold())]
    counts = frame[column].astype("string").value_counts(dropna=False).rename_axis("cluster").reset_index(name="routes")
    counts["cluster"] = counts["cluster"].replace({"-1": "Noise / Unclustered", "<NA>": "Not assigned"})
    return counts


def cluster_profile(network: pd.DataFrame, cluster_column: str, features: list[str]) -> pd.DataFrame:
    if network.empty or cluster_column not in network or not features:
        return pd.DataFrame()
    valid_features = [column for column in features if column in network]
    if not valid_features:
        return pd.DataFrame()
    selected = network[[cluster_column, *valid_features]].copy()
    for column in valid_features:
        selected[column] = pd.to_numeric(selected[column], errors="coerce")
    return selected.groupby(cluster_column, dropna=False)[valid_features].mean().reset_index()


@st.cache_data(show_spinner=False)
def pca_coordinates(prepared: pd.DataFrame, assignments: pd.DataFrame, sample_limit: int = 3000) -> pd.DataFrame:
    """Compute a display-only PCA projection from already prepared Module 4 values."""
    if prepared.empty or assignments.empty or not {"city", "route_id"}.issubset(prepared.columns):
        return pd.DataFrame()
    keys = {"city", "route_id", "route_name", "source_file", "split"}
    features = [column for column in prepared.select_dtypes(include="number").columns if column not in keys]
    if len(features) < 2:
        return pd.DataFrame()
    pca_data = prepared[["city", "route_id", *features]].copy()
    pca_data[features] = pca_data[features].replace([np.inf, -np.inf], np.nan)
    pca_data = pca_data.dropna(subset=features)
    if len(pca_data) < 2:
        return pd.DataFrame()
    if len(pca_data) > sample_limit:
        pca_data = pca_data.sample(sample_limit, random_state=42)
    # Center and project with SVD. This matches PCA's two-dimensional scores
    # while keeping the display-only chart independent of a second ML model.
    matrix = pca_data[features].to_numpy(dtype=float)
    centered = matrix - matrix.mean(axis=0, keepdims=True)
    left_vectors, singular_values, _ = np.linalg.svd(centered, full_matrices=False)
    coordinates = left_vectors[:, :2] * singular_values[:2]
    pca_data["pca_1"] = coordinates[:, 0]
    pca_data["pca_2"] = coordinates[:, 1]
    labels = [column for column in ("city", "route_id", "kmeans_cluster", "dbscan_cluster") if column in assignments]
    return pca_data.merge(assignments[labels], on=["city", "route_id"], how="left", validate="many_to_one")
