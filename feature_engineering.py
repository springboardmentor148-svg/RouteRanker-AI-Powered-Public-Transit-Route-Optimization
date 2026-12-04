
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "data" / "raw"
REPORT_DIR = PROJECT_DIR / "reports"

CITIES = [
    "BANGALORE", "CHENNAI", "DEHLI", "GUJARATI",
    "KOCHI", "MUMBAI", "PUNE", "TELANGANA",
]


def time_to_seconds(time_series):
    """Convert GTFS HH:MM:SS to seconds, preserving times above 24:00."""
    parts = time_series.astype(str).str.split(":", expand=True)

    if parts.shape[1] != 3:
        raise ValueError("Unexpected GTFS time format.")

    hours = pd.to_numeric(parts[0], errors="coerce")
    minutes = pd.to_numeric(parts[1], errors="coerce")
    seconds = pd.to_numeric(parts[2], errors="coerce")

    return hours * 3600 + minutes * 60 + seconds


def build_trip_features(city):
    """Create scheduled trip features for one city."""
    stop_times_path = DATA_DIR / city / "stop_times.txt"
    print("Reading {} stop times...".format(city))

    stop_times = pd.read_csv(
        stop_times_path,
        dtype={
            "trip_id": str,
            "arrival_time": str,
            "departure_time": str,
            "stop_id": str,
        },
    )

    stop_times["stop_sequence"] = pd.to_numeric(
        stop_times["stop_sequence"], errors="coerce"
    )
    stop_times["arrival_seconds"] = time_to_seconds(
        stop_times["arrival_time"]
    )
    stop_times["departure_seconds"] = time_to_seconds(
        stop_times["departure_time"]
    )

    stop_times = stop_times.sort_values(
        ["trip_id", "stop_sequence"]
    )

    features = (
        stop_times.groupby("trip_id")
        .agg(
            first_departure_seconds=("departure_seconds", "first"),
            last_arrival_seconds=("arrival_seconds", "last"),
            number_of_stops=("stop_id", "count"),
        )
        .reset_index()
    )

    # Calculate trip duration and correct a single midnight crossing.
    features["trip_duration_seconds"] = (
        features["last_arrival_seconds"]
        - features["first_departure_seconds"]
    )

    midnight_crossing = features["trip_duration_seconds"] < 0
    features["midnight_corrected"] = midnight_crossing

    features.loc[
        midnight_crossing, "trip_duration_seconds"
    ] += 24 * 3600

    features["trip_duration_minutes"] = (
        features["trip_duration_seconds"] / 60
    )

    # Flag missing or long trip durations for review; do not delete them.
    features["duration_quality"] = "OK"

    missing_duration = features["trip_duration_minutes"].isna()
    long_duration = features["trip_duration_minutes"] > 240

    features.loc[
        missing_duration | long_duration,
        "duration_quality",
    ] = "Review"

    # Preserve the existing extreme-time check.
    features["extreme_schedule_time"] = (
        (features["first_departure_seconds"] >= 48 * 3600)
        | (features["last_arrival_seconds"] >= 48 * 3600)
    )

    # Departure time features.
    features["departure_hour"] = (
        features["first_departure_seconds"] // 3600
    ).astype("Int64")

    def classify_departure(hour):
        if pd.isna(hour):
            return "Unknown"
        if 5 <= hour < 7:
            return "Early morning"
        if 7 <= hour < 10:
            return "Morning peak"
        if 10 <= hour < 15:
            return "Midday"
        if 15 <= hour < 17:
            return "Afternoon peak"
        if 17 <= hour < 21:
            return "Evening"
        return "Night"

    features["departure_period"] = (
        features["departure_hour"].apply(classify_departure)
    )

    # Read trip metadata, using the cleaned Delhi file if available.
    cleaned_path = REPORT_DIR / "{}_trips_cleaned.txt".format(city)

    if city == "DEHLI" and cleaned_path.exists():
        trips = pd.read_csv(cleaned_path, dtype=str)
    else:
        trips = pd.read_csv(
            DATA_DIR / city / "trips.txt", dtype=str
        )

    required = ["trip_id", "route_id", "service_id"]
    missing = [
        column for column in required
        if column not in trips.columns
    ]

    if missing:
        raise ValueError(
            "{} trips.txt is missing: {}".format(
                city, ", ".join(missing)
            )
        )

    if "direction_id" not in trips.columns:
        trips["direction_id"] = "unknown"

    trips["direction_id"] = (
        trips["direction_id"].fillna("unknown").astype(str)
    )

    # Keep the fields needed for route and service-pattern analysis.
    metadata_columns = [
        "route_id", "service_id", "direction_id"
    ]

    route_lookup = trips[
        ["trip_id"] + metadata_columns
    ]

    # Do not silently choose metadata when a trip ID has conflicts.
    metadata_variants = (
        route_lookup.groupby("trip_id")[metadata_columns]
        .nunique(dropna=False)
    )

    conflicting_ids = metadata_variants.index[
        (metadata_variants > 1).any(axis=1)
    ]

    if len(conflicting_ids) > 0:
        examples = ", ".join(
            str(value) for value in conflicting_ids[:10]
        )

        raise ValueError(
            "Conflicting route/service metadata for {} trip IDs. "
            "Examples: {}".format(
                len(conflicting_ids), examples
            )
        )

    # Exact duplicate metadata rows are safe to collapse.
    route_lookup = route_lookup.drop_duplicates(
        subset=["trip_id"]
    )

    features = features.merge(
        route_lookup,
        on="trip_id",
        how="left",
        validate="one_to_one",
    )

    features["city"] = city

    # Scheduled headway: difference between consecutive trip departures.
    # Compare within the same city, route, service pattern and direction.
    groups = ["city", "route_id", "service_id", "direction_id"]

    features = features.sort_values(
        groups + ["first_departure_seconds"]
    )

    features["headway_minutes"] = (
        features.groupby(groups)["first_departure_seconds"].diff() / 60
    )

    # A zero or negative gap is not treated as a valid headway.
    features.loc[
        features["headway_minutes"] <= 0, "headway_minutes"
    ] = float("nan")

    return features


def main():
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    failed_cities = []

    for city in CITIES:
        print("\nProcessing {}...".format(city))

        try:
            features = build_trip_features(city)

            trip_output = REPORT_DIR / "{}_trip_features.csv".format(city)
            features.to_csv(trip_output, index=False)

            route_features = (
                features.groupby(["city", "route_id"], as_index=False)
                .agg(
                    scheduled_trip_count=("trip_id", "nunique"),
                    average_trip_duration_minutes=(
                        "trip_duration_minutes", "mean"
                    ),
                    average_stops_per_trip=("number_of_stops", "mean"),
                    trips_flagged_for_review=(
                        "duration_quality",
                        lambda s: (s == "Review").sum(),
                    ),
                    extreme_schedule_trip_count=(
                        "extreme_schedule_time", "sum"
                    ),
                    midnight_corrected_trip_count=(
                        "midnight_corrected", "sum"
                    ),
                    average_headway_minutes=("headway_minutes", "mean"),
                    median_headway_minutes=("headway_minutes", "median"),
                    headway_observation_count=("headway_minutes", "count"),
                )
            )

            # Average duration using only reviewed-as-OK trips.
            reliable = (
                features.loc[features["duration_quality"] == "OK"]
                .groupby(["city", "route_id"])["trip_duration_minutes"]
                .mean()
                .rename("average_unflagged_trip_duration_minutes")
                .reset_index()
            )

            route_features = route_features.merge(
                reliable,
                on=["city", "route_id"],
                how="left",
                validate="one_to_one",
            )

            route_features["unflagged_trip_count"] = (
                route_features["scheduled_trip_count"]
                - route_features["trips_flagged_for_review"]
            )

            route_features["route_duration_quality"] = (
                "Has unflagged trips"
            )

            route_features.loc[
                route_features["unflagged_trip_count"] == 0,
                "route_duration_quality",
            ] = "No unflagged trips"

            average_columns = [
                "average_trip_duration_minutes",
                "average_stops_per_trip",
                "average_unflagged_trip_duration_minutes",
                "average_headway_minutes",
                "median_headway_minutes",
            ]

            route_features[average_columns] = (
                route_features[average_columns].round(2)
            )

            route_output = REPORT_DIR / "{}_route_features.csv".format(city)
            route_features.to_csv(route_output, index=False)

            print("  Trips processed:", len(features))
            print("  Routes processed:", len(route_features))
            print(
                "  Valid headway observations:",
                int(features["headway_minutes"].notna().sum()),
            )
            print("  Trip features saved:", trip_output)
            print("  Route features saved:", route_output)

        except Exception as error:
            failed_cities.append(city)
            print(
                "  ERROR processing {}: {}".format(city, error)
            )

    if failed_cities:
        raise RuntimeError(
            "Feature engineering failed for: {}".format(
                ", ".join(failed_cities)
            )
        )

    print("\nFEATURE ENGINEERING RUN FINISHED.")
    print("All {} cities processed successfully.".format(len(CITIES)))


if __name__ == "__main__":
    main()
