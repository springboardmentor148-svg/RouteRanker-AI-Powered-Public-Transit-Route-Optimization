
# ================================================================
# ROUTERANKER - MODULE 6
# ROUTE INVESTIGATION AND OPTIMIZATION SCREENING
# Python 3.6 compatible
# ================================================================

import os
import numpy as np
import pandas as pd

INPUT_FILE = "outputs/module6/module6_inference_predictions.csv"

OUTPUT_DIR = "outputs/module6"

DETAIL_FILE = os.path.join(
    OUTPUT_DIR,
    "module6_route_investigation.csv"
)

SUMMARY_FILE = os.path.join(
    OUTPUT_DIR,
    "module6_city_investigation_summary.csv"
)

# ------------------------------------------------
# LOAD DATA
# ------------------------------------------------

print("=" * 65)
print("ROUTERANKER - MODULE 6 ROUTE INVESTIGATION")
print("=" * 65)

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError(
        "Module 6 inference file not found: " + INPUT_FILE
    )

df = pd.read_csv(INPUT_FILE)

print("\nRoutes loaded:", len(df))

required_columns = [
    "city",
    "route_id",
    "scheduled_trip_count",
    "trips_flagged_for_review",
    "extreme_schedule_trip_count",
    "average_headway_minutes",
    "route_duration_quality",
    "distance_status",
    "distance_quality",
    "shapes_with_large_gaps",
    "module6_dbscan_status",
    "module6_dbscan_cluster",
    "module6_xgboost_prediction"
]

missing = [
    col for col in required_columns
    if col not in df.columns
]

if missing:
    raise ValueError(
        "Missing required columns: " + str(missing)
    )

# ------------------------------------------------
# NUMERIC DATA PREPARATION
# ------------------------------------------------

numeric_columns = [
    "scheduled_trip_count",
    "trips_flagged_for_review",
    "extreme_schedule_trip_count",
    "average_headway_minutes",
    "shapes_with_large_gaps"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(
        df[col], errors="coerce"
    )

# Calculate flagged-trip percentage.
# This is a screening indicator, not a measured
# probability of operational failure.

df["flagged_trip_percentage"] = np.where(
    df["scheduled_trip_count"] > 0,
    (
        df["trips_flagged_for_review"] /
        df["scheduled_trip_count"]
    ) * 100,
    np.nan
)

# ------------------------------------------------
# CITY-RELATIVE HEADWAY SCREENING
# ------------------------------------------------

# Compare each route with the 90th percentile of
# available headways in its own city.

df["city_headway_90th_percentile"] = (
    df.groupby("city")["average_headway_minutes"]
    .transform(
        lambda values: values.quantile(0.90)
    )
)

df["high_headway_relative_to_city"] = (
    df["average_headway_minutes"].notnull() &
    df["city_headway_90th_percentile"].notnull() &
    (
        df["average_headway_minutes"] >=
        df["city_headway_90th_percentile"]
    )
)

# ------------------------------------------------
# INVESTIGATION FLAGS AND SCORES
# ------------------------------------------------

scores = []
priorities = []
reasons_list = []
actions_list = []
coverage_list = []

for _, route in df.iterrows():

    score = 0
    reasons = []
    actions = []

    # 1. Schedule review

    flagged = route["trips_flagged_for_review"]
    flagged_rate = route["flagged_trip_percentage"]

    if pd.notnull(flagged) and flagged > 0:

        if pd.notnull(flagged_rate) and flagged_rate >= 10:
            score += 20

            reasons.append(
                "At least 10% of scheduled trips are flagged"
            )

        else:
            score += 10

            reasons.append(
                "One or more scheduled trips are flagged"
            )

        actions.append(
            "Inspect flagged trip records and timetable data"
        )

    # 2. Extreme schedule records

    extreme = route["extreme_schedule_trip_count"]

    if pd.notnull(extreme) and extreme > 0:

        score += 25

        reasons.append(
            "Extreme schedule records detected"
        )

        actions.append(
            "Review extreme journey durations and time records"
        )

    # 3. Duration quality

    duration_quality = route["route_duration_quality"]

    if duration_quality == "No unflagged trips":

        score += 10

        reasons.append(
            "No unflagged trips available for duration analysis"
        )

        actions.append(
            "Check trip duration data and schedule consistency"
        )

    # 4. Route geometry gaps

    shape_gaps = route["shapes_with_large_gaps"]

    if pd.notnull(shape_gaps) and shape_gaps > 0:

        score += 20

        reasons.append(
            "Route shape contains large geometry gaps"
        )

        actions.append(
            "Inspect route shape coordinates and geometry continuity"
        )

    # 5. High headway relative to the city

    if route["high_headway_relative_to_city"]:

        score += 10

        reasons.append(
            "Headway is at or above the city 90th percentile"
        )

        actions.append(
            "Review scheduled service intervals and timetable spacing"
        )

    # 6. DBSCAN unusual or ambiguous assignment

    dbscan_status = route["module6_dbscan_status"]

    if dbscan_status == "Noise - no nearby core sample":

        score += 10

        reasons.append(
            "DBSCAN identified an isolated feature pattern"
        )

        actions.append(
            "Investigate unusual route feature combinations"
        )

    elif dbscan_status == "Ambiguous - multiple clusters":

        score += 10

        reasons.append(
            "DBSCAN assignment is ambiguous"
        )

        actions.append(
            "Review route similarity to neighbouring clusters"
        )

    # ------------------------------------------------
    # PRIORITY CLASSIFICATION
    # ------------------------------------------------

    if score >= 40:
        priority = "High"

    elif score >= 20:
        priority = "Medium"

    else:
        priority = "Low"

    if not reasons:
        reasons.append(
            "No investigation trigger identified by current screening"
        )

        actions.append(
            "Retain for routine monitoring; this is not proof of efficiency"
        )

    # ------------------------------------------------
    # DATA COVERAGE CLASSIFICATION
    # ------------------------------------------------

    distance_status = route["distance_status"]

    if distance_status == "Unavailable":

        coverage = "Missing route distance record"

    elif distance_status == "Available":

        coverage = "Route distance available"

    else:

        coverage = "Distance coverage requires verification"

    scores.append(score)
    priorities.append(priority)

    reasons_list.append("; ".join(reasons))
    actions_list.append("; ".join(actions))
    coverage_list.append(coverage)

# ------------------------------------------------
# ADD INVESTIGATION RESULTS
# ------------------------------------------------

df["investigation_score"] = scores
df["investigation_priority"] = priorities

df["investigation_reasons"] = reasons_list
df["recommended_review_action"] = actions_list

df["route_data_coverage"] = coverage_list

# ------------------------------------------------
# SORT INVESTIGATION RESULTS
# ------------------------------------------------

priority_order = {
    "High": 0,
    "Medium": 1,
    "Low": 2
}

df["priority_sort"] = (
    df["investigation_priority"]
    .map(priority_order)
)

df = df.sort_values(
    by=[
        "priority_sort",
        "investigation_score",
        "flagged_trip_percentage"
    ],
    ascending=[True, False, False],
    na_position="last"
)

df = df.drop(
    columns=["priority_sort"]
)

# ------------------------------------------------
# SAVE DETAILED INVESTIGATION REPORT
# ------------------------------------------------

df.to_csv(
    DETAIL_FILE,
    index=False
)

# ------------------------------------------------
# CITY SUMMARY
# ------------------------------------------------

summary = df.groupby("city").agg(
    total_routes=("route_id", "count"),

    high_priority_routes=(
        "investigation_priority",
        lambda x: (x == "High").sum()
    ),

    medium_priority_routes=(
        "investigation_priority",
        lambda x: (x == "Medium").sum()
    ),

    low_priority_routes=(
        "investigation_priority",
        lambda x: (x == "Low").sum()
    ),

    routes_without_distance=(
        "distance_status",
        lambda x: (x == "Unavailable").sum()
    ),

    routes_with_shape_gaps=(
        "shapes_with_large_gaps",
        lambda x: (x.fillna(0) > 0).sum()
    ),

    routes_with_extreme_schedules=(
        "extreme_schedule_trip_count",
        lambda x: (x.fillna(0) > 0).sum()
    )

).reset_index()

summary.to_csv(
    SUMMARY_FILE,
    index=False
)

# ------------------------------------------------
# DISPLAY RESULTS
# ------------------------------------------------

print("\nINVESTIGATION PRIORITIES:")

print(
    df["investigation_priority"]
    .value_counts()
    .to_string()
)

print("\nDATA COVERAGE:")

print(
    df["route_data_coverage"]
    .value_counts()
    .to_string()
)

print("\nCITY INVESTIGATION SUMMARY:")

print(
    summary.to_string(index=False)
)

print("\nFILES GENERATED:")

print(DETAIL_FILE)
print(SUMMARY_FILE)

print("\n" + "=" * 65)
print("MODULE 6 ROUTE INVESTIGATION COMPLETED")
print("=" * 65)
