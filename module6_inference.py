
# ================================================================
# ROUTERANKER - MODULE 6
# MODEL INFERENCE ON ROUTE DATA
# ================================================================

import os
import warnings
import numpy as np
import pandas as pd
import joblib

from sklearn.neighbors import NearestNeighbors

warnings.filterwarnings("ignore")

# ------------------------------------------------
# FILE PATHS
# ------------------------------------------------

DATA_FILE = "reports/combined_route_features.csv"

MODEL_DIR = "models"
OUTPUT_DIR = "outputs/module6"

SCALER_FILE = os.path.join(MODEL_DIR, "route_feature_scaler.joblib")
FEATURE_FILE = os.path.join(MODEL_DIR, "route_feature_columns.joblib")
KMEANS_FILE = os.path.join(MODEL_DIR, "kmeans_route_model.joblib")
DBSCAN_FILE = os.path.join(MODEL_DIR, "dbscan_route_model.joblib")
RF_FILE = os.path.join(MODEL_DIR, "random_forest_route_model.joblib")
XGB_FILE = os.path.join(MODEL_DIR, "xgboost_route_model.joblib")

MEDIAN_FILE = os.path.join(MODEL_DIR, "route_feature_medians.joblib")

# LabelEncoder alphabetical class mapping from Module 5
CLASS_MAPPING = {
    0: "High",
    1: "Low",
    2: "Medium"
}


# ------------------------------------------------
# CHECK REQUIRED FILES
# ------------------------------------------------

print("=" * 65)
print("ROUTERANKER - MODULE 6 INFERENCE")
print("=" * 65)

required_files = [
    DATA_FILE,
    SCALER_FILE,
    FEATURE_FILE,
    KMEANS_FILE,
    DBSCAN_FILE,
    RF_FILE,
    XGB_FILE
]

for file_path in required_files:
    if not os.path.exists(file_path):
        raise FileNotFoundError(
            "Required file not found: " + file_path
        )

os.makedirs(OUTPUT_DIR, exist_ok=True)


# ------------------------------------------------
# LOAD DATA AND MODELS
# ------------------------------------------------

print("\n[1/7] Loading route dataset...")

df = pd.read_csv(DATA_FILE)

if "city" not in df.columns or "route_id" not in df.columns:
    raise ValueError("Dataset must contain city and route_id columns.")

df = df.drop_duplicates(
    subset=["city", "route_id"]
).copy()

print("Routes loaded:", len(df))

print("\n[2/7] Loading trained models...")

scaler = joblib.load(SCALER_FILE)
feature_columns = joblib.load(FEATURE_FILE)

kmeans = joblib.load(KMEANS_FILE)
dbscan = joblib.load(DBSCAN_FILE)
rf_model = joblib.load(RF_FILE)
xgb_model = joblib.load(XGB_FILE)

print("All models loaded successfully.")
print("Required features:", len(feature_columns))


# ------------------------------------------------
# PREPARE FEATURES
# ------------------------------------------------

print("\n[3/7] Preparing route features...")

missing_columns = [
    col for col in feature_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        "Missing required feature columns: " +
        str(missing_columns)
    )

X = df[feature_columns].copy()

for col in feature_columns:
    X[col] = pd.to_numeric(
        X[col], errors="coerce"
    )

X = X.replace([np.inf, -np.inf], np.nan)

# Module 5 did not save its original imputation medians.
# Therefore, use medians reconstructed from the current
# combined dataset. This assumes it matches the Module 5
# training dataset.

if os.path.exists(MEDIAN_FILE):
    medians = joblib.load(MEDIAN_FILE)
    print("Using previously saved feature medians.")
else:
    medians = X.median()
    joblib.dump(medians, MEDIAN_FILE)
    print("Saved reconstructed feature medians.")

X = X.fillna(medians)

if X.isnull().any().any():
    raise ValueError(
        "Some features still contain missing values."
    )

X_scaled = scaler.transform(X)

print("Feature preparation completed.")
print("Scaled feature shape:", X_scaled.shape)


# ------------------------------------------------
# K-MEANS PREDICTION
# ------------------------------------------------

print("\n[4/7] Performing K-Means inference...")

kmeans_predictions = kmeans.predict(X_scaled)

df["module6_kmeans_cluster"] = kmeans_predictions

print("K-Means inference completed.")


# ------------------------------------------------
# DBSCAN NEW-POINT ASSIGNMENT
# ------------------------------------------------

print("\n[5/7] Performing DBSCAN density assignment...")

# DBSCAN does not provide a standard predict() method.
# This assigns each new point using nearby DBSCAN core
# samples from the previously trained model.

core_samples = dbscan.components_
core_indices = dbscan.core_sample_indices_

if len(core_samples) == 0:
    raise ValueError(
        "DBSCAN model has no core samples."
    )

core_labels = dbscan.labels_[core_indices]

neighbors_model = NearestNeighbors(
    radius=dbscan.eps,
    metric=dbscan.metric,
    algorithm=dbscan.algorithm,
    n_jobs=-1
)

neighbors_model.fit(core_samples)

neighbor_indices = neighbors_model.radius_neighbors(
    X_scaled,
    return_distance=False
)

dbscan_clusters = []
dbscan_status = []

for indices in neighbor_indices:

    if len(indices) == 0:
        dbscan_clusters.append(-1)
        dbscan_status.append("Noise - no nearby core sample")

    else:
        nearby_labels = set(
            core_labels[indices].tolist()
        )

        if len(nearby_labels) == 1:
            cluster = list(nearby_labels)[0]
            dbscan_clusters.append(int(cluster))
            dbscan_status.append("Assigned to existing cluster")

        else:
            dbscan_clusters.append(-2)
            dbscan_status.append("Ambiguous - multiple clusters")

df["module6_dbscan_cluster"] = dbscan_clusters
df["module6_dbscan_status"] = dbscan_status

print("DBSCAN density assignment completed.")


# ------------------------------------------------
# RANDOM FOREST AND XGBOOST PREDICTIONS
# ------------------------------------------------

print("\n[6/7] Performing classification inference...")

rf_predictions = rf_model.predict(X_scaled)
xgb_predictions = xgb_model.predict(X_scaled)

df["module6_random_forest_prediction"] = [
    CLASS_MAPPING[int(value)]
    for value in rf_predictions
]

df["module6_xgboost_prediction"] = [
    CLASS_MAPPING[int(value)]
    for value in xgb_predictions
]

print("Random Forest inference completed.")
print("XGBoost inference completed.")


# ------------------------------------------------
# SAVE OUTPUTS
# ------------------------------------------------

print("\n[7/7] Saving Module 6 outputs...")

prediction_file = os.path.join(
    OUTPUT_DIR,
    "module6_inference_predictions.csv"
)

summary_file = os.path.join(
    OUTPUT_DIR,
    "module6_inference_summary.csv"
)

df.to_csv(prediction_file, index=False)

summary_rows = []

for model_name, column in [
    ("XGBoost", "module6_xgboost_prediction"),
    ("Random Forest", "module6_random_forest_prediction"),
    ("K-Means", "module6_kmeans_cluster"),
    ("DBSCAN", "module6_dbscan_status")
]:

    counts = df[column].value_counts(dropna=False)

    for category, count in counts.items():

        summary_rows.append({
            "model": model_name,
            "category": str(category),
            "route_count": int(count)
        })

summary_df = pd.DataFrame(summary_rows)

summary_df.to_csv(
    summary_file,
    index=False
)

print("\n" + "=" * 65)
print("MODULE 6 INFERENCE COMPLETED")
print("=" * 65)

print("Total routes processed:", len(df))
print("Predictions saved:", prediction_file)
print("Summary saved:", summary_file)

print("\nXGBOOST PREDICTIONS:")
print(df["module6_xgboost_prediction"].value_counts())

print("\nK-MEANS CLUSTERS:")
print(df["module6_kmeans_cluster"].value_counts())

print("\nDBSCAN ASSIGNMENT STATUS:")
print(df["module6_dbscan_status"].value_counts())

print("\n" + "=" * 65)
