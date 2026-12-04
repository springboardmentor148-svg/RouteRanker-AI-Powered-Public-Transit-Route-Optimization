
from pathlib import Path
import math
import pandas as pd

DATA_DIR = Path("data/raw")
OUTPUT_DIR = Path("reports")
CITIES = ["BANGALORE", "DEHLI", "MUMBAI", "TELANGANA"]


def haversine_km(lat1, lon1, lat2, lon2):
    """Calculate straight-line surface distance between two coordinates."""
    earth_radius_km = 6371.0088

    lat1 = math.radians(lat1)
    lat2 = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)

    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(delta_lon / 2) ** 2
    )
    a = min(1.0, max(0.0, a))

    return 2 * earth_radius_km * math.asin(math.sqrt(a))


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    results = []

    for city in CITIES:
        folder = DATA_DIR / city
        print(f"\nProcessing {city}...")

        stops = pd.read_csv(
            folder / "stops.txt",
            dtype=str,
            usecols=["stop_id", "stop_lat", "stop_lon"],
            low_memory=False,
        )

        trips = pd.read_csv(
            folder / "trips.txt",
            dtype=str,
            usecols=["trip_id", "route_id"],
            low_memory=False,
        )
        trips = trips.drop_duplicates("trip_id", keep="first")

        stop_times = pd.read_csv(
            folder / "stop_times.txt",
            dtype=str,
            usecols=["trip_id", "stop_id", "stop_sequence"],
            low_memory=False,
        )

        for col in ["stop_lat", "stop_lon"]:
            stops[col] = pd.to_numeric(stops[col], errors="coerce")

        stop_times["stop_sequence"] = pd.to_numeric(
            stop_times["stop_sequence"], errors="coerce"
        )

        stops = stops.dropna(
            subset=["stop_id", "stop_lat", "stop_lon"]
        )
        stop_times = stop_times.dropna(
            subset=["trip_id", "stop_id", "stop_sequence"]
        )

        stops = stops.drop_duplicates("stop_id", keep=False)
        stop_times = stop_times.sort_values(
            ["trip_id", "stop_sequence"]
        )

        stop_times = stop_times.merge(
            stops,
            on="stop_id",
            how="inner",
            validate="many_to_one",
        )

        stop_times["previous_lat"] = (
            stop_times.groupby("trip_id")["stop_lat"].shift(1)
        )
        stop_times["previous_lon"] = (
            stop_times.groupby("trip_id")["stop_lon"].shift(1)
        )

        stop_times["segment_km"] = stop_times.apply(
            lambda row: haversine_km(
                row["previous_lat"],
                row["previous_lon"],
                row["stop_lat"],
                row["stop_lon"],
            )
            if pd.notna(row["previous_lat"])
            and pd.notna(row["previous_lon"])
            else 0.0,
            axis=1,
        )

        trip_distances = (
            stop_times.groupby("trip_id", as_index=False)
            .agg(
                estimated_straight_line_km=("segment_km", "sum"),
                stop_count=("stop_id", "nunique"),
            )
        )

        trip_distances = trip_distances.merge(
            trips,
            on="trip_id",
            how="inner",
            validate="one_to_one",
        )

        route_distances = (
            trip_distances.groupby("route_id", as_index=False)
            .agg(
                estimated_mean_trip_distance_km=(
                    "estimated_straight_line_km", "mean"
                ),
                trips_with_distance=("trip_id", "nunique"),
            )
        )

        route_distances.insert(0, "city", city)
        route_distances["distance_method"] = (
            "Sum of straight-line distances between consecutive stops"
        )
        route_distances["distance_status"] = (
            "ESTIMATE_NOT_ROAD_DISTANCE"
        )

        results.append(route_distances)

        print("  Trips measured:", len(trip_distances))
        print("  Routes measured:", len(route_distances))

    if not results:
        raise RuntimeError("No route distance results were produced.")

    output = pd.concat(results, ignore_index=True)
    output_path = OUTPUT_DIR / "estimated_stop_distances.csv"
    output.to_csv(output_path, index=False)

    print("\nExperimental distance report created.")
    print("Rows:", len(output))
    print("Unique city/route pairs:",
          output[["city", "route_id"]].drop_duplicates().shape[0])
    print("Saved:", output_path)
    print("\nReminder: these are straight-line estimates,")
    print("not road distances or validated operational measurements.")


if __name__ == "__main__":
    main()
