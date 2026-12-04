
# ============================================================
# ROUTERANKER - MILESTONE 3 OTHER VISUALIZATIONS
# Notepad + Git Bash
# ============================================================

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

os.makedirs("visuals", exist_ok=True)

# Professional chart settings
plt.rcParams["figure.figsize"] = (12, 7)
plt.rcParams["font.size"] = 11


# ============================================================
# 1. DBSCAN CLUSTER VISUALIZATION
# ============================================================

print("\nGenerating DBSCAN visualization...")

df = pd.read_csv("reports/dbscan_route_clusters.csv")

cluster_col = next(
    (c for c in df.columns if "cluster" in c.lower()),
    None
)

if cluster_col is None:
    raise ValueError("DBSCAN cluster column not found.")

counts = df[cluster_col].value_counts().sort_index()

plt.figure(figsize=(12, 7))

colors = [
    "green", "orange", "blue", "purple",
    "red", "cyan", "brown", "pink", "gray"
]

markers = ["s", "o", "v", "^", "D", "P", "X", "*", "h"]

for i, (cluster, count) in enumerate(counts.items()):

    label = "Noise" if cluster == -1 else "Cluster {}".format(cluster)

    plt.bar(
        str(label),
        count,
        color="black" if cluster == -1 else colors[i % len(colors)],
        edgecolor="black",
        alpha=0.85
    )

plt.title("DBSCAN Route Cluster Distribution", fontsize=16)
plt.xlabel("Cluster", fontsize=12)
plt.ylabel("Number of Routes", fontsize=12)
plt.grid(axis="y", linestyle="--", alpha=0.5)
plt.tight_layout()

plt.savefig(
    "visuals/milestone3_dbscan_clusters.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ============================================================
# 2. MODEL COMPARISON
# ============================================================

print("Generating model comparison...")

df = pd.read_csv("reports/milestone3_model_metrics.csv")

print("Model metrics columns:", df.columns.tolist())

model_col = next(
    (c for c in df.columns
     if "model" in c.lower() or "algorithm" in c.lower()),
    None
)

if model_col is None:
    model_col = df.columns[0]

metric_columns = [
    c for c in df.columns
    if any(m in c.lower()
           for m in ["accuracy", "precision", "recall", "f1"])
]

if not metric_columns:
    raise ValueError("No evaluation metric columns found.")

df = df.set_index(model_col)

ax = df[metric_columns].plot(
    kind="bar",
    figsize=(12, 7),
    width=0.7
)

ax.set_title("Milestone 3 Model Performance Comparison", fontsize=16)
ax.set_xlabel("Machine Learning Model")
ax.set_ylabel("Performance Score")
ax.set_ylim(0, 1.05)
ax.grid(axis="y", linestyle="--", alpha=0.5)
ax.legend(title="Evaluation Metrics")

plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig(
    "visuals/milestone3_model_comparison.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ============================================================
# 3. FEATURE IMPORTANCE
# ============================================================

print("Generating feature importance...")

df = pd.read_csv("reports/milestone3_feature_importance.csv")

print("Feature importance columns:", df.columns.tolist())

feature_col = next(
    (c for c in df.columns
     if "feature" in c.lower()),
    df.columns[0]
)

importance_col = next(
    (c for c in df.columns
     if "importance" in c.lower()),
    None
)

if importance_col is None:
    importance_col = df.select_dtypes(
        include=[np.number]
    ).columns[-1]

df = df.sort_values(
    importance_col,
    ascending=True
).tail(15)

plt.figure(figsize=(12, 8))

plt.barh(
    df[feature_col].astype(str),
    df[importance_col],
    color="teal",
    edgecolor="black"
)

plt.title("XGBoost Feature Importance", fontsize=16)
plt.xlabel("Importance Score")
plt.ylabel("Features")
plt.grid(axis="x", linestyle="--", alpha=0.5)
plt.tight_layout()

plt.savefig(
    "visuals/milestone3_feature_importance.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ============================================================
# 4. CITY CATEGORY ANALYSIS
# ============================================================

print("Generating city category analysis...")

df = pd.read_csv(
    "reports/milestone3_city_category_analysis.csv"
)

print("City analysis columns:", df.columns.tolist())

city_col = next(
    (c for c in df.columns
     if "city" in c.lower()),
    None
)

if city_col is None:
    raise ValueError("City column not found.")

category_col = next(
    (c for c in df.columns
     if "category" in c.lower()
     or "prediction" in c.lower()
     or "class" in c.lower()),
    None
)

if category_col is None:
    numeric_cols = df.select_dtypes(
        include=[np.number]
    ).columns.tolist()

    if not numeric_cols:
        raise ValueError("No numeric category data found.")

    df.plot(
        x=city_col,
        y=numeric_cols,
        kind="bar",
        figsize=(12, 7)
    )

else:
    city_counts = pd.crosstab(
        df[city_col],
        df[category_col]
    )

    city_counts.plot(
        kind="bar",
        stacked=True,
        figsize=(12, 7),
        colormap="viridis"
    )

plt.title("Route Operational Categories by City", fontsize=16)
plt.xlabel("City")
plt.ylabel("Number of Routes")
plt.xticks(rotation=45)
plt.grid(axis="y", linestyle="--", alpha=0.5)
plt.legend(title="Operational Category")
plt.tight_layout()

plt.savefig(
    "visuals/milestone3_city_categories.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ============================================================
# COMPLETION
# ============================================================

print("\n" + "=" * 60)
print("ALL OTHER MILESTONE 3 VISUALIZATIONS GENERATED")
print("=" * 60)

print("\nGenerated files:")

print("1. visuals/milestone3_dbscan_clusters.png")
print("2. visuals/milestone3_model_comparison.png")
print("3. visuals/milestone3_feature_importance.png")
print("4. visuals/milestone3_city_categories.png")

print("\nVisualization generation completed successfully.")
