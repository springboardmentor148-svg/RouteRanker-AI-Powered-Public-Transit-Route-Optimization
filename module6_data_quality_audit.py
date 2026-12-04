
# Module 6 - GTFS Trip Data Quality Audit
# Python 3.6 compatible
# Non-destructive: reads existing trip feature reports and creates new audit files.

import os
import glob
import pandas as pd

INPUT_DIR = "reports"
OUTPUT_DIR = "outputs/module6"

os.makedirs(OUTPUT_DIR, exist_ok=True)

files = glob.glob(os.path.join(INPUT_DIR, "*_trip_features.csv"))

if not files:
    raise Exception("No *_trip_features.csv files found in reports directory.")

all_data = []

for file_path in files:
    city = os.path.basename(file_path).replace("_trip_features.csv", "")

    try:
        df = pd.read_csv(file_path)
    except Exception as e:
        print("Could not read {}: {}".format(file_path, e))
        continue

    if "trip_duration_minutes" not in df.columns:
        print("Skipping {}: duration column missing".format(city))
        continue

    df["city"] = city
    df["trip_duration_minutes"] = pd.to_numeric(
        df["trip_duration_minutes"], errors="coerce"
    )

    all_data.append(df)

if not all_data:
    raise Exception("No usable trip feature datasets found.")

data = pd.concat(all_data, ignore_index=True)

# Duration-based audit indicators
data["missing_duration"] = data["trip_duration_minutes"].isna()
data["negative_duration"] = data["trip_duration_minutes"] < 0
data["over_4_hours"] = data["trip_duration_minutes"] > 240
data["over_6_hours"] = data["trip_duration_minutes"] > 360
data["over_12_hours"] = data["trip_duration_minutes"] > 720
data["over_24_hours"] = data["trip_duration_minutes"] > 1440
data["over_48_hours"] = data["trip_duration_minutes"] > 2880
data["over_7_days"] = data["trip_duration_minutes"] > 10080

# Trip-level diagnostic labels
def classify_duration(row):
    duration = row["trip_duration_minutes"]

    if pd.isna(duration):
        return "Missing duration"
    if duration < 0:
        return "Negative duration"
    if duration > 10080:
        return "Over 7 days"
    if duration > 2880:
        return "Over 48 hours"
    if duration > 1440:
        return "Over 24 hours"
    if duration > 720:
        return "Over 12 hours"
    if duration > 360:
        return "Over 6 hours"
    if duration > 240:
        return "Over 4 hours"
    return "Within 4 hours"

data["audit_duration_category"] = data.apply(
    classify_duration, axis=1
)

# Trip-level report
trip_report = data.copy()

trip_report.to_csv(
    os.path.join(OUTPUT_DIR, "module6_trip_quality_audit.csv"),
    index=False
)

# Route-level summary
route_columns = ["city", "route_id"]

if "route_id" not in data.columns:
    raise Exception("route_id column missing from trip feature reports.")

route_summary = data.groupby(route_columns).agg(
    total_trips=("trip_duration_minutes", "count"),
    mean_duration=("trip_duration_minutes", "mean"),
    median_duration=("trip_duration_minutes", "median"),
    maximum_duration=("trip_duration_minutes", "max"),
    over_4_hours=("over_4_hours", "sum"),
    over_6_hours=("over_6_hours", "sum"),
    over_12_hours=("over_12_hours", "sum"),
    over_24_hours=("over_24_hours", "sum"),
    over_48_hours=("over_48_hours", "sum"),
    over_7_days=("over_7_days", "sum"),
    missing_duration=("missing_duration", "sum"),
    negative_duration=("negative_duration", "sum")
).reset_index()

route_summary["over_4_hours_pct"] = (
    100 * route_summary["over_4_hours"] /
    route_summary["total_trips"].replace(0, float("nan"))
)

route_summary["over_24_hours_pct"] = (
    100 * route_summary["over_24_hours"] /
    route_summary["total_trips"].replace(0, float("nan"))
)

route_summary.sort_values(
    ["over_24_hours", "over_4_hours", "maximum_duration"],
    ascending=False
).to_csv(
    os.path.join(OUTPUT_DIR, "module6_route_quality_audit.csv"),
    index=False
)

# City-level summary
city_summary = data.groupby("city").agg(
    total_trips=("trip_duration_minutes", "count"),
    mean_duration=("trip_duration_minutes", "mean"),
    median_duration=("trip_duration_minutes", "median"),
    maximum_duration=("trip_duration_minutes", "max"),
    over_4_hours=("over_4_hours", "sum"),
    over_6_hours=("over_6_hours", "sum"),
    over_12_hours=("over_12_hours", "sum"),
    over_24_hours=("over_24_hours", "sum"),
    over_48_hours=("over_48_hours", "sum"),
    over_7_days=("over_7_days", "sum"),
    missing_duration=("missing_duration", "sum"),
    negative_duration=("negative_duration", "sum")
).reset_index()

city_summary["over_4_hours_pct"] = (
    100 * city_summary["over_4_hours"] /
    city_summary["total_trips"].replace(0, float("nan"))
)

city_summary["over_24_hours_pct"] = (
    100 * city_summary["over_24_hours"] /
    city_summary["total_trips"].replace(0, float("nan"))
)

city_summary.to_csv(
    os.path.join(OUTPUT_DIR, "module6_city_quality_audit.csv"),
    index=False
)

# Overall duration distribution
distribution = data["audit_duration_category"].value_counts().reset_index()
distribution.columns = ["category", "trip_count"]

distribution.to_csv(
    os.path.join(OUTPUT_DIR, "module6_duration_distribution.csv"),
    index=False
)

print("\nMODULE 6 DATA QUALITY AUDIT COMPLETE")
print("------------------------------------")
print("Total trips audited:", len(data))
print("Cities:", data["city"].nunique())
print("Routes:", data.groupby(["city", "route_id"]).ngroups)

print("\nDURATION CATEGORY DISTRIBUTION")
print(distribution.to_string(index=False))

print("\nCITY QUALITY SUMMARY")
print(city_summary.round(2).to_string(index=False))

print("\nOUTPUT FILES")
print(os.path.join(OUTPUT_DIR, "module6_trip_quality_audit.csv"))
print(os.path.join(OUTPUT_DIR, "module6_route_quality_audit.csv"))
print(os.path.join(OUTPUT_DIR, "module6_city_quality_audit.csv"))
print(os.path.join(OUTPUT_DIR, "module6_duration_distribution.csv"))
