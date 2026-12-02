from pathlib import Path
import joblib

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from xgboost import XGBRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

MODULE2 = PROJECT_ROOT / "data" / "processed" / "module2"
MODULE7 = PROJECT_ROOT / "data" / "processed" / "module7"

MODULE7.mkdir(parents=True, exist_ok=True)

route_profile_path = MODULE2 / "all_cities_route_profile.csv"


# --------------------------------------------------
# 2. LOAD AND PREPARE DATA
# --------------------------------------------------

if not route_profile_path.exists():
    raise FileNotFoundError(
        f"Route-profile CSV was not found: {route_profile_path}"
    )

df = pd.read_csv(route_profile_path)

required_columns = [
    "trip_count",
    "distinct_stop_count",
    "average_stops_per_trip",
    "service_count",
    "route_type",
    "city",
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Required columns are missing: {missing_columns}"
    )

# Keep rows with a known target and available feature values.
df = df.dropna(subset=required_columns).copy()

# Target: scheduled trip count.
y = df["trip_count"]

# Features: do not include trip_count or route identifiers.
X = df[
    [
        "distinct_stop_count",
        "average_stops_per_trip",
        "service_count",
        "route_type",
        "city",
    ]
].copy()

# Convert categorical columns into numeric indicator columns.
X = pd.get_dummies(
    X,
    columns=["route_type", "city"],
    dtype=int
)


# --------------------------------------------------
# 3. SPLIT DATA
# --------------------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42
)


# --------------------------------------------------
# 4. TRAIN AND EVALUATE RANDOM FOREST
# --------------------------------------------------

rf_model = RandomForestRegressor(
    n_estimators=100,
    random_state=42,
    n_jobs=-1
)

rf_model.fit(X_train, y_train)
rf_predictions = rf_model.predict(X_test)

rf_mae = mean_absolute_error(y_test, rf_predictions)
rf_rmse = mean_squared_error(y_test, rf_predictions) ** 0.5
rf_r2 = r2_score(y_test, rf_predictions)


# --------------------------------------------------
# 5. TRAIN AND EVALUATE XGBOOST
# --------------------------------------------------

xgb_model = XGBRegressor(
    n_estimators=100,
    max_depth=4,
    learning_rate=0.1,
    objective="reg:squarederror",
    random_state=42,
    n_jobs=-1
)

xgb_model.fit(X_train, y_train)
xgb_predictions = xgb_model.predict(X_test)

xgb_mae = mean_absolute_error(y_test, xgb_predictions)
xgb_rmse = mean_squared_error(y_test, xgb_predictions) ** 0.5
xgb_r2 = r2_score(y_test, xgb_predictions)
# --------------------------------------------------
# 6. SAVE TRAINED MODELS AND FEATURE COLUMNS
# --------------------------------------------------

models_path = MODULE7 / "trained_prediction_models.joblib"

joblib.dump(
    {
        "random_forest": rf_model,
        "xgboost": xgb_model,
        "feature_columns": X.columns.tolist(),
    },
    models_path
)

print(f"Trained models saved to: {models_path}")


# --------------------------------------------------
# 6. SAVE EVALUATION METRICS
# --------------------------------------------------

metrics = pd.DataFrame([
    {
        "model": "Random Forest",
        "MAE": rf_mae,
        "RMSE": rf_rmse,
        "R2": rf_r2,
        "training_rows": len(X_train),
        "testing_rows": len(X_test),
    },
    {
        "model": "XGBoost",
        "MAE": xgb_mae,
        "RMSE": xgb_rmse,
        "R2": xgb_r2,
        "training_rows": len(X_train),
        "testing_rows": len(X_test),
    }
])

metrics_path = MODULE7 / "model_prediction_metrics.csv"
metrics.to_csv(metrics_path, index=False)

print("Training completed.")
print(f"Usable rows: {len(df)}")
print(f"Training rows: {len(X_train)}")
print(f"Testing rows: {len(X_test)}")
print("\nEvaluation metrics:")
print(metrics.to_string(index=False))
print(f"\nMetrics saved to: {metrics_path}")

