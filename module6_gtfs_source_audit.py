
# ============================================================
# MODULE 6 - OPTIMIZED GTFS SOURCE DATA QUALITY AUDIT
# Python 3.6 compatible
# Reads original GTFS files without modifying them.
# ============================================================

import os
import glob
import pandas as pd

RAW_DIR = "data/raw"
OUTPUT_DIR = "outputs/module6"

os.makedirs(OUTPUT_DIR, exist_ok=True)


def time_to_seconds(value):
    """Convert GTFS HH:MM:SS into seconds, supporting >24 hours."""

    if pd.isna(value):
        return None

    try:
        parts = str(value).strip().split(":")

        if len(parts) != 3:
            return None

        hours = int(parts[0])
        minutes = int(parts[1])
        seconds = int(parts[2])

        if hours < 0 or minutes < 0 or minutes >= 60:
            return None

        if seconds < 0 or seconds >= 60:
            return None

        return hours * 3600 + minutes * 60 + seconds

    except (ValueError, TypeError):
        return None


trip_results = []
city_results = []
route_results = []

city_dirs = sorted([
    path for path in glob.glob(os.path.join(RAW_DIR, "*"))
    if os.path.isdir(path)
])

for city_path in city_dirs:

    city = os.path.basename(city_path).upper()

    stop_file = os.path.join(city_path, "stop_times.txt")
    trips_file = os.path.join(city_path, "trips.txt")

    if not os.path.exists(stop_file) or not os.path.exists(trips_file):
        print("Skipping {}: required files missing".format(city))
        continue

    print("\nAuditing:", city)

    try:
        stops = pd.read_csv(
            stop_file,
            dtype=str,
            low_memory=False
        )

        trips = pd.read_csv(
            trips_file,
            dtype=str,
            low_memory=False
        )

    except Exception as error:
        print("ERROR reading {}: {}".format(city, error))
        continue

    required = [
        "trip_id",
        "stop_id",
        "stop_sequence",
        "arrival_time",
        "departure_time"
    ]

    if not all(column in stops.columns for column in required):
        print("Skipping {}: required stop_times columns missing".format(city))
        continue

    if "trip_id" not in trips.columns or "route_id" not in trips.columns:
        print("Skipping {}: required trips columns missing".format(city))
        continue

    # Pre-index metadata for fast trip lookup.
    metadata_columns = [
        column for column in [
            "trip_id",
            "route_id",
            "service_id",
            "direction_id",
            "trip_short_name"
        ]
        if column in trips.columns
    ]

    metadata = trips[metadata_columns].drop_duplicates(
        subset=["trip_id"]
    )

    metadata = metadata.set_index("trip_id")

    # Parse source timestamps.
    stops["arrival_seconds"] = stops["arrival_time"].apply(
        time_to_seconds
    )

    stops["departure_seconds"] = stops["departure_time"].apply(
        time_to_seconds
    )

    stops["stop_sequence_num"] = pd.to_numeric(
        stops["stop_sequence"],
        errors="coerce"
    )

    stops = stops.sort_values(
        ["trip_id", "stop_sequence_num"]
    )

    city_count = 0
    city_over4 = 0
    city_over12 = 0
    city_over24 = 0
    city_over48 = 0
    city_repeated = 0
    city_nonmonotonic = 0
    city_missing = 0
    city_large_gap = 0

    grouped = stops.groupby("trip_id", sort=False)

    for trip_id, group in grouped:

        group = group.sort_values("stop_sequence_num")

        arrivals = group["arrival_seconds"].tolist()
        departures = group["departure_seconds"].tolist()

        missing_count = (
            group["arrival_seconds"].isna().sum()
            + group["departure_seconds"].isna().sum()
        )

        first_departure = (
            departures[0] if departures else None
        )

        last_arrival = (
            arrivals[-1] if arrivals else None
        )

        duration = None

        if first_departure is not None and last_arrival is not None:
            duration = (last_arrival - first_departure) / 60.0

        # Check arrival-time monotonicity.
        valid_arrivals = [
            value for value in arrivals
            if value is not None
        ]

        nonmonotonic = any(
            valid_arrivals[i] < valid_arrivals[i - 1]
            for i in range(1, len(valid_arrivals))
        )

        # Calculate positive gaps between stops.
        gaps = []

        for i in range(1, len(group)):

            previous_departure = departures[i - 1]
            current_arrival = arrivals[i]

            if previous_departure is not None and current_arrival is not None:

                gap = current_arrival - previous_departure

                if gap > 0:
                    gaps.append(gap / 60.0)

        max_gap = max(gaps) if gaps else 0

        repeated_rows = int(
            group["stop_id"].duplicated().sum()
        )

        over4 = duration is not None and duration > 240
        over12 = duration is not None and duration > 720
        over24 = duration is not None and duration > 1440
        over48 = duration is not None and duration > 2880

        # Constant-time metadata lookup.
        if trip_id in metadata.index:
            meta = metadata.loc[trip_id]

            route_id = meta.get("route_id", None)
            service_id = meta.get("service_id", None)
            direction_id = meta.get("direction_id", None)
            short_name = meta.get("trip_short_name", None)

        else:
            route_id = None
            service_id = None
            direction_id = None
            short_name = None

        record = {
            "city": city,
            "trip_id": trip_id,
            "route_id": route_id,
            "service_id": service_id,
            "direction_id": direction_id,
            "trip_short_name": short_name,
            "number_of_stops": len(group),
            "unique_stop_ids": group["stop_id"].nunique(),
            "repeated_stop_id_rows": repeated_rows,
            "first_departure": group["departure_time"].iloc[0],
            "last_arrival": group["arrival_time"].iloc[-1],
            "duration_minutes": duration,
            "missing_timestamp_count": int(missing_count),
            "nonmonotonic_arrival": bool(nonmonotonic),
            "maximum_positive_interstop_gap_minutes": max_gap,
            "over_4_hours": bool(over4),
            "over_12_hours": bool(over12),
            "over_24_hours": bool(over24),
            "over_48_hours": bool(over48)
        }

        trip_results.append(record)

        city_count += 1
        city_over4 += int(over4)
        city_over12 += int(over12)
        city_over24 += int(over24)
        city_over48 += int(over48)
        city_repeated += int(repeated_rows > 0)
        city_nonmonotonic += int(nonmonotonic)
        city_missing += int(missing_count > 0)
        city_large_gap += int(max_gap > 240)

    city_results.append({
        "city": city,
        "trips_audited": city_count,
        "trips_over_4_hours": city_over4,
        "trips_over_12_hours": city_over12,
        "trips_over_24_hours": city_over24,
        "trips_over_48_hours": city_over48,
        "trips_with_repeated_stops": city_repeated,
        "trips_with_nonmonotonic_arrivals": city_nonmonotonic,
        "trips_with_missing_timestamps": city_missing,
        "trips_with_gap_over_4_hours": city_large_gap
    })

    print("Completed {}: {} trips".format(city, city_count))


# Stop if no trips were processed.
if not trip_results:
    raise Exception("No trips audited. Check GTFS source directories.")

# Build reports.
trip_df = pd.DataFrame(trip_results)
city_df = pd.DataFrame(city_results)

# Trip-level report.
trip_output = os.path.join(
    OUTPUT_DIR,
    "module6_gtfs_trip_source_audit.csv"
)

trip_df.to_csv(trip_output, index=False)

# City-level report.
city_output = os.path.join(
    OUTPUT_DIR,
    "module6_gtfs_city_source_audit.csv"
)

city_df.to_csv(city_output, index=False)

# Route-level report.
route_df = trip_df.groupby(
    ["city", "route_id"],
    dropna=False
).agg(
    trips_audited=("trip_id", "count"),
    trips_over_4_hours=("over_4_hours", "sum"),
    trips_over_24_hours=("over_24_hours", "sum"),
    trips_over_48_hours=("over_48_hours", "sum"),
    trips_with_repeated_stops=(
        "repeated_stop_id_rows",
        lambda values: (values > 0).sum()
    ),
    trips_with_nonmonotonic_arrivals=(
        "nonmonotonic_arrival",
        "sum"
    ),
    trips_with_missing_timestamps=(
        "missing_timestamp_count",
        lambda values: (values > 0).sum()
    ),
    trips_with_gap_over_4_hours=(
        "maximum_positive_interstop_gap_minutes",
        lambda values: (values > 240).sum()
    ),
    maximum_duration_minutes=("duration_minutes", "max")
).reset_index()

route_output = os.path.join(
    OUTPUT_DIR,
    "module6_gtfs_route_source_audit.csv"
)

route_df.to_csv(route_output, index=False)

# Print summary.
print("\n==========================================")
print("MODULE 6 SOURCE-LEVEL GTFS AUDIT COMPLETE")
print("==========================================")

print("Total trips audited:", len(trip_df))
print("Cities audited:", len(city_df))
print("Routes audited:", len(route_df))

print("\nCITY SOURCE AUDIT")
print(city_df.to_string(index=False))

print("\nLONGEST SOURCE TRIPS")

longest = trip_df.sort_values(
    "duration_minutes",
    ascending=False
)[[
    "city",
    "trip_id",
    "route_id",
    "duration_minutes",
    "repeated_stop_id_rows",
    "nonmonotonic_arrival",
    "maximum_positive_interstop_gap_minutes"
]].head(15)

print(longest.to_string(index=False))

print("\nREPORTS CREATED")
print(trip_output)
print(city_output)
print(route_output)
