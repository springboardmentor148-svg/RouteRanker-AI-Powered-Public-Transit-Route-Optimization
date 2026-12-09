
from pathlib import Path
from itertools import combinations
import pandas as pd

# --------------------------------------------------
# 1. Project paths and city folders
# --------------------------------------------------

BASE = Path(__file__).resolve().parent
CLEANED = BASE / "cleaned_gtfs"
OUTPUT = BASE / "route_analysis_results"

CITIES = [
    "Bengaluru",
    "Chennai",
    "Kochi",
    "Hyderabad",
    "Delhi",
    "Pune",
    "Mumbai"
]


# --------------------------------------------------
# 2. Read cleaned GTFS files
# --------------------------------------------------

def read_gtfs(city, filename):
    path = CLEANED / city / filename

    if not path.exists():
        print("  MISSING:", path)
        return None

    try:
        df = pd.read_csv(
            path,
            dtype=str,
            keep_default_na=False,
            encoding="utf-8-sig"
        )

        df.columns = [
            str(column).strip().lower()
            for column in df.columns
        ]

        return df

    except Exception as error:
        print("  ERROR reading", filename, ":", error)
        return None


# --------------------------------------------------
# 3. Analyze one city
# --------------------------------------------------

def analyze_city(city):
    print("\nAnalyzing", city, "...")

    routes = read_gtfs(city, "routes.txt")
    trips = read_gtfs(city, "trips.txt")
    stops = read_gtfs(city, "stops.txt")
    stop_times = read_gtfs(city, "stop_times.txt")

    # Check that all four core files are available
    if any(
        df is None
        for df in [routes, trips, stops, stop_times]
    ):
        return [], [], [], [{
            "city": city,
            "status": "Skipped: missing or unreadable core file"
        }]

    # Check required columns
    required = [
        (routes, ["route_id"], "routes.txt"),
        (trips, ["route_id", "trip_id"], "trips.txt"),
        (stops, ["stop_id"], "stops.txt"),
        (
            stop_times,
            ["trip_id", "stop_id"],
            "stop_times.txt"
        )
    ]

    for df, columns, filename in required:
        missing = [
            column for column in columns
            if column not in df.columns
        ]

        if missing:
            print(
                "  SKIPPED: missing columns in",
                filename, ":", missing
            )

            return [], [], [], [{
                "city": city,
                "status": (
                    "Skipped: missing columns in "
                    + filename + ": " + ", ".join(missing)
                )
            }]

    # Remove rows with blank identifiers from analysis
    routes = routes[routes["route_id"] != ""].copy()

    trips = trips[
        (trips["trip_id"] != "")
        & (trips["route_id"] != "")
    ].copy()

    stops = stops[stops["stop_id"] != ""].copy()

    stop_times = stop_times[
        (stop_times["trip_id"] != "")
        & (stop_times["stop_id"] != "")
    ].copy()

    # --------------------------------------------------
    # A. Scheduled trip count per route
    # --------------------------------------------------

    print("  Counting trips per route...")

    trips_per_route = (
        trips.groupby("route_id")["trip_id"]
        .nunique()
        .reset_index(name="scheduled_trip_count")
    )

    # Add route names when available
    route_info = routes.drop_duplicates("route_id").copy()

    for column in ["route_short_name", "route_long_name"]:
        if column not in route_info.columns:
            route_info[column] = ""

    route_info = route_info[
        ["route_id", "route_short_name", "route_long_name"]
    ]

    trips_per_route = trips_per_route.merge(
        route_info,
        on="route_id",
        how="left"
    )

    trips_per_route.insert(0, "city", city)

    # --------------------------------------------------
    # B. Find routes that share stops
    # --------------------------------------------------

    print("  Finding overlapping routes...")

    # Map trips to routes, then map stop times to routes.
    trip_routes = trips[
        ["trip_id", "route_id"]
    ].drop_duplicates()

    stop_routes = stop_times[
        ["trip_id", "stop_id"]
    ].drop_duplicates()

    stop_routes = stop_routes.merge(
        trip_routes,
        on="trip_id",
        how="inner"
    )

    # One row per stop and route
    stop_routes = stop_routes[
        ["stop_id", "route_id"]
    ].drop_duplicates()

    # Group once instead of repeatedly grouping the full dataset
    routes_by_stop = (
        stop_routes.groupby(
            "stop_id", sort=False
        )["route_id"]
        .agg(lambda values: sorted(set(values)))
    )

    shared_rows = []

    for stop_id, route_ids in routes_by_stop.items():
        if len(route_ids) > 1:
            for route_a, route_b in combinations(route_ids, 2):
                shared_rows.append((
                    stop_id, route_a, route_b
                ))

    # Convert the shared-stop pairs into a DataFrame
    if shared_rows:
        shared_stops = pd.DataFrame(
            shared_rows,
            columns=[
                "shared_stop_id", "route_a", "route_b"
            ]
        )

        shared_stops = (
            shared_stops.groupby(
                ["route_a", "route_b"],
                sort=False
            )["shared_stop_id"]
            .agg(
                shared_stop_count="nunique",
                shared_stop_ids=lambda values: "; ".join(
                    sorted(set(values))
                )
            )
            .reset_index()
        )

        shared_stops.insert(0, "city", city)

    else:
        shared_stops = pd.DataFrame(
            columns=[
                "city",
                "route_a",
                "route_b",
                "shared_stop_count",
                "shared_stop_ids"
            ]
        )

    # --------------------------------------------------
    # C. Scheduled departures by hour
    # --------------------------------------------------

    print("  Counting scheduled departures by hour...")

    if (
        "stop_sequence" in stop_times.columns
        and "departure_time" in stop_times.columns
    ):
        stop_times["_sequence"] = pd.to_numeric(
            stop_times["stop_sequence"],
            errors="coerce"
        )

        # Sort each trip so its first stop comes first
        stop_times = stop_times.sort_values(
            ["trip_id", "_sequence"]
        )

        first_stops = stop_times.drop_duplicates(
            "trip_id",
            keep="first"
        ).copy()

        # Accept GTFS hours above 23, e.g. 25:10:00
        hour_values = first_stops[
            "departure_time"
        ].str.extract(
            r"^(\d+):[0-5]\d:[0-5]\d$"
        )[0]

        first_stops["hour"] = pd.to_numeric(
            hour_values,
            errors="coerce"
        )

        first_stops = first_stops.dropna(
            subset=["hour"]
        ).copy()

        first_stops["hour"] = (
            first_stops["hour"].astype(int)
        )

        departures = first_stops.merge(
            trip_routes,
            on="trip_id",
            how="inner"
        )

        departures = (
            departures.groupby(
                ["route_id", "hour"],
                sort=False
            )["trip_id"]
            .nunique()
            .reset_index(name="scheduled_departures")
        )

        departures.insert(0, "city", city)

    else:
        departures = pd.DataFrame(
            columns=[
                "city",
                "route_id",
                "hour",
                "scheduled_departures"
            ]
        )

        print(
            "  WARNING: Cannot calculate hourly departures; "
            "required columns are missing."
        )

    # --------------------------------------------------
    # D. Summary and validation counts
    # --------------------------------------------------

    status = [{
        "city": city,
        "status": "Analyzed",
        "route_count": routes["route_id"].nunique(),
        "trip_count": trips["trip_id"].nunique(),
        "stop_count": stops["stop_id"].nunique(),
        "stop_time_rows": len(stop_times),
        "overlapping_route_pairs": len(shared_stops),
        "departure_route_hour_rows": len(departures)
    }]

    print("  Routes:", routes["route_id"].nunique())
    print("  Trips:", trips["trip_id"].nunique())
    print("  Stops:", stops["stop_id"].nunique())
    print("  Overlapping route pairs:", len(shared_stops))

    return (
        trips_per_route.to_dict("records"),
        shared_stops.to_dict("records"),
        departures.to_dict("records"),
        status
    )


# --------------------------------------------------
# 4. Run analysis for all seven cities
# --------------------------------------------------

def main():
    if not CLEANED.exists():
        print("ERROR: cleaned_gtfs folder was not found.")
        print("Expected location:", CLEANED)
        return

    OUTPUT.mkdir(parents=True, exist_ok=True)

    all_trips = []
    all_shared = []
    all_departures = []
    all_status = []

    for city in CITIES:
        trips, shared, departures, status = analyze_city(city)

        all_trips.extend(trips)
        all_shared.extend(shared)
        all_departures.extend(departures)
        all_status.extend(status)

    # Save reports even when a city is skipped
    pd.DataFrame(
        all_trips,
        columns=[
            "city",
            "route_id",
            "scheduled_trip_count",
            "route_short_name",
            "route_long_name"
        ]
    ).to_csv(
        OUTPUT / "trips_per_route.csv",
        index=False,
        encoding="utf-8"
    )

    pd.DataFrame(
        all_shared,
        columns=[
            "city",
            "route_a",
            "route_b",
            "shared_stop_count",
            "shared_stop_ids"
        ]
    ).to_csv(
        OUTPUT / "overlapping_routes.csv",
        index=False,
        encoding="utf-8"
    )

    pd.DataFrame(
        all_departures,
        columns=[
            "city",
            "route_id",
            "hour",
            "scheduled_departures"
        ]
    ).to_csv(
        OUTPUT / "scheduled_departures_by_hour.csv",
        index=False,
        encoding="utf-8"
    )

    pd.DataFrame(all_status).to_csv(
        OUTPUT / "analysis_status.csv",
        index=False,
        encoding="utf-8"
    )

    print("\nRoute analysis completed.")
    print("Results saved in:", OUTPUT)


if __name__ == "__main__":
    main()
