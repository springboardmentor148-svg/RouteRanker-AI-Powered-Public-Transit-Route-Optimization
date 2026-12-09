
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent
CLEANED = BASE / "cleaned_gtfs"
RESULTS = BASE / "route_analysis_results"

INPUT_FILE = RESULTS / "potentially_similar_routes.csv"
OUTPUT_FILE = RESULTS / "validated_route_pairs.csv"

CITY_FOLDERS = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "chennai": "Chennai",
    "kochi": "Kochi",
    "hyderabad": "Hyderabad",
    "delhi": "Delhi",
    "pune": "Pune",
    "mumbai": "Mumbai",
}


def find_column(columns, alternatives):
    lookup = {str(c).strip().lower(): c for c in columns}

    for name in alternatives:
        if name in lookup:
            return lookup[name]

    return None


def load_route_patterns(city, required_routes):
    folder_name = CITY_FOLDERS.get(city.strip().lower())

    if folder_name is None:
        raise ValueError("Unknown city: " + city)

    folder = CLEANED / folder_name
    trips_file = folder / "trips.txt"
    stop_times_file = folder / "stop_times.txt"

    if not trips_file.exists() or not stop_times_file.exists():
        raise FileNotFoundError(
            "Missing trips.txt or stop_times.txt in " + str(folder)
        )

    # Load trips for candidate routes only.
    trips = pd.read_csv(
        trips_file,
        dtype=str,
        usecols=["route_id", "trip_id"]
    )

    trips = trips.dropna(subset=["route_id", "trip_id"])
    trips = trips[trips["route_id"].isin(required_routes)]

    trip_to_route = dict(zip(trips["trip_id"], trips["route_id"]))
    relevant_trip_ids = set(trip_to_route)

    # Store each trip's ordered stops.
    trip_stops = {}

    # Read one city at a time and use chunks to limit memory usage.
    for chunk in pd.read_csv(
        stop_times_file,
        dtype=str,
        usecols=["trip_id", "stop_id", "stop_sequence"],
        chunksize=300000,
        error_bad_lines=False,
        warn_bad_lines=True
    ):
        chunk = chunk[chunk["trip_id"].isin(relevant_trip_ids)]
        chunk = chunk.dropna(
            subset=["trip_id", "stop_id", "stop_sequence"]
        )

        if chunk.empty:
            continue

        chunk["_sequence_number"] = pd.to_numeric(
            chunk["stop_sequence"], errors="coerce"
        )
        chunk = chunk.dropna(subset=["_sequence_number"])

        for trip_id, group in chunk.groupby("trip_id", sort=False):
            # Preserve sequence order across chunk boundaries.
            entries = list(zip(
                group["_sequence_number"].tolist(),
                group["stop_id"].tolist()
            ))

            trip_stops.setdefault(trip_id, []).extend(entries)

    # Build the set of distinct stop-sequence patterns for each route.
    route_patterns = {}
    route_trip_counts = trips.groupby("route_id")["trip_id"].nunique().to_dict()

    for trip_id, entries in trip_stops.items():
        route_id = trip_to_route.get(trip_id)

        if route_id is None:
            continue

        entries.sort(key=lambda item: item[0])
        sequence = tuple(stop_id for _, stop_id in entries)

        if sequence:
            route_patterns.setdefault(route_id, set()).add(sequence)

    return route_patterns, route_trip_counts


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            "Candidate file not found: " + str(INPUT_FILE)
        )

    candidates = pd.read_csv(INPUT_FILE, dtype=str)

    city_col = find_column(
        candidates.columns, ["city"]
    )
    route_a_col = find_column(
        candidates.columns,
        ["route_a", "route_a_id", "route_id_a",
         "route_id_1", "route1_id", "route1"]
    )
    route_b_col = find_column(
        candidates.columns,
        ["route_b", "route_b_id", "route_id_b",
         "route_id_2", "route2_id", "route2"]
    )

    if not all([city_col, route_a_col, route_b_col]):
        print("Could not identify the required columns.")
        print("Available columns:", list(candidates.columns))
        print(
            "Expected a city column and two route ID columns. "
            "Check the column names before continuing."
        )
        return

    candidates = candidates.dropna(
        subset=[city_col, route_a_col, route_b_col]
    )

    if candidates.empty:
        print("No candidate route pairs were found.")
        return

    if OUTPUT_FILE.exists():
        OUTPUT_FILE.unlink()

    first_output = True

    for city in candidates[city_col].unique():
        city_rows = candidates[
            candidates[city_col] == city
        ].copy()

        city_rows[route_a_col] = city_rows[route_a_col].str.strip()
        city_rows[route_b_col] = city_rows[route_b_col].str.strip()

        required_routes = set(city_rows[route_a_col]) | set(
            city_rows[route_b_col]
        )

        print("\nProcessing:", city)
        print("Candidate pairs:", len(city_rows))
        print("Loading trip stop sequences...")

        patterns, trip_counts = load_route_patterns(
            city, required_routes
        )

        results = []

        for _, row in city_rows.iterrows():
            route_a = row[route_a_col]
            route_b = row[route_b_col]

            patterns_a = patterns.get(route_a, set())
            patterns_b = patterns.get(route_b, set())

            same_direction_count = len(patterns_a & patterns_b)

            reverse_count = sum(
                1
                for sequence in patterns_a
                if tuple(reversed(sequence)) in patterns_b
            )

            has_same = same_direction_count > 0
            has_reverse = reverse_count > 0

            if not patterns_a or not patterns_b:
                status = "Missing stop-sequence data"
            elif has_same and has_reverse:
                status = "Exact sequence match in both directions"
            elif has_same:
                status = "Exact sequence match"
            elif has_reverse:
                status = "Exact reverse sequence match"
            else:
                status = "No exact sequence match"

            result = row.to_dict()
            result["route_a_trip_count"] = trip_counts.get(route_a, 0)
            result["route_b_trip_count"] = trip_counts.get(route_b, 0)
            result["route_a_unique_patterns"] = len(patterns_a)
            result["route_b_unique_patterns"] = len(patterns_b)
            result["same_direction_pattern_matches"] = same_direction_count
            result["reverse_direction_pattern_matches"] = reverse_count
            result["sequence_validation"] = status

            results.append(result)

        pd.DataFrame(results).to_csv(
            OUTPUT_FILE,
            mode="w" if first_output else "a",
            header=first_output,
            index=False
        )

        first_output = False

        print("Finished:", city)

        del patterns, trip_counts, results, city_rows

    print("\nValidation finished.")
    print("Results saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
