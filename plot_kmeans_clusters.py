
# ============================================================
# ROUTERANKER - K-MEANS CLUSTER VISUALIZATION
# Reference-style scatter plot with centroids
# ============================================================

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans


# ------------------------------------------------------------
# 1. PATHS
# ------------------------------------------------------------

DATA_PATH = "reports/kmeans_route_clusters.csv"
MODEL_PATH = "models/kmeans_route_model.joblib"
SCALER_PATH = "models/route_feature_scaler.joblib"
FEATURES_PATH = "models/route_feature_columns.joblib"

OUTPUT_PATH = "visuals/milestone3_kmeans_clusters.png"

os.makedirs("visuals", exist_ok=True)


# ------------------------------------------------------------
# 2. LOAD DATA
# ------------------------------------------------------------

print("Loading K-Means route data...")

df = pd.read_csv(DATA_PATH)

print("Dataset shape:", df.shape)
print("Columns:", df.columns.tolist())


# ------------------------------------------------------------
# 3. IDENTIFY CLUSTER COLUMN
# ------------------------------------------------------------

possible_cluster_columns = [
    "kmeans_cluster",
    "kmeans_clusters",
    "cluster",
    "cluster_label",
    "KMeans_Cluster"
]

cluster_column = None

for column in possible_cluster_columns:
    if column in df.columns:
        cluster_column = column
        break

if cluster_column is None:
    raise ValueError(
        "Cluster column not found. "
        "Check the CSV column names printed above."
    )

labels = df[cluster_column].values

print("\nCluster distribution:")
print(pd.Series(labels).value_counts().sort_index())


# ------------------------------------------------------------
# 4. SELECT NUMERICAL FEATURES
# ------------------------------------------------------------

numeric_df = df.select_dtypes(include=[np.number]).copy()

excluded_columns = [
    cluster_column,
    "route_id",
    "route_short_name",
    "city",
    "Unnamed: 0"
]

for column in excluded_columns:
    if column in numeric_df.columns:
        numeric_df.drop(column, axis=1, inplace=True)

# Remove columns that are constant or entirely missing
numeric_df = numeric_df.loc[
    :, numeric_df.nunique(dropna=True) > 1
]

numeric_df = numeric_df.fillna(numeric_df.median())

if numeric_df.shape[1] < 2:
    raise ValueError(
        "At least two numerical features are required."
    )

print("\nFeatures used for visualization:")
print(numeric_df.columns.tolist())


# ------------------------------------------------------------
# 5. SCALE FEATURES
# ------------------------------------------------------------

scaler = StandardScaler()

X_scaled = scaler.fit_transform(numeric_df)


# ------------------------------------------------------------
# 6. PCA - REDUCE FEATURES TO TWO DIMENSIONS
# ------------------------------------------------------------

print("\nApplying PCA...")

pca = PCA(n_components=2)

X_2d = pca.fit_transform(X_scaled)

print(
    "Explained variance:",
    round(sum(pca.explained_variance_ratio_) * 100, 2),
    "%"
)


# ------------------------------------------------------------
# 7. CALCULATE PROJECTED CENTROIDS
# ------------------------------------------------------------

unique_clusters = sorted(np.unique(labels))

centroids = []

for cluster in unique_clusters:

    cluster_points = X_2d[labels == cluster]

    centroid = cluster_points.mean(axis=0)

    centroids.append(centroid)

centroids = np.array(centroids)


# ------------------------------------------------------------
# 8. PLOT CLUSTERS
# ------------------------------------------------------------

plt.figure(figsize=(12, 8))

colors = ["green", "orange", "blue"]

markers = ["s", "o", "v"]

for i, cluster in enumerate(unique_clusters):

    points = X_2d[labels == cluster]

    plt.scatter(
        points[:, 0],
        points[:, 1],
        c=colors[i % len(colors)],
        marker=markers[i % len(markers)],
        s=45,
        alpha=0.85,
        edgecolors="black",
        linewidths=0.4,
        label="Cluster {}".format(i + 1)
    )


# ------------------------------------------------------------
# 9. PLOT CENTROIDS
# ------------------------------------------------------------

plt.scatter(
    centroids[:, 0],
    centroids[:, 1],
    c="red",
    marker="*",
    s=350,
    edgecolors="black",
    linewidths=0.8,
    label="Centroids",
    zorder=10
)


# ------------------------------------------------------------
# 10. CHART FORMATTING
# ------------------------------------------------------------

plt.title(
    "K-Means Route Clusters",
    fontsize=16,
    fontweight="bold"
)

plt.xlabel("Principal Component 1", fontsize=12)

plt.ylabel("Principal Component 2", fontsize=12)

plt.grid(True, linestyle="--", alpha=0.5)

plt.legend(
    loc="upper right",
    fontsize=10
)

plt.tight_layout()


# ------------------------------------------------------------
# 11. SAVE VISUALIZATION
# ------------------------------------------------------------

plt.savefig(
    OUTPUT_PATH,
    dpi=300,
    bbox_inches="tight"
)

print("\nVisualization saved:")
print(OUTPUT_PATH)

plt.show()

print("\nK-MEANS VISUALIZATION COMPLETE")
