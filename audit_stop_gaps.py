
from pathlib import Path
import math
import pandas as pd

DATA_DIR = Path("data/raw")
OUTPUT_DIR = Path("reports")
CITIES = ["BANGALORE", "MUMBAI", "TELANGANA"]

# Screening threshold, not a universal invalidity rule.
GAP_THRESHOLD_KM = 50.0


def haversine_km(lat1, lon1, lat2, lon2):
    radius_km = 6371.0088

    lat1, lon1, lat2, lon2 = map(
        math.radians, [lat1, lon1, lat2, lon2]
    )
    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )
    a = min(1.0, max(0.0, a))

    return 2 * radius_km * math.asin(math.sqrt(a))


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    trip_results = []
    segment_results = []

    for city in CITIES:
        folder = DATA_DIR / city
        print(f"\nAuditing {city}...")

        trips = pd.read_csv(
            folder / "trips.txt",
            dtype=str,
            usecols=["trip_id", "route_id"],
            low_memory=False,
        )

        stop_times = pd.read_csv(
            folder / "stop_times.txt",
            dtype=str,
            usecols=["trip_id", "stop_id", "stop_sequence"],
            low_memory=False,
        )

        stops = pd.read_csv(
            folder / "stops.txt",
            dtype=str,
            usecols=["stop_id", "stop_name", "stop_lat", "stop_lon"],
            low_memory=False,
        )

        for col in ["stop_lat", "stop_lon"]:
            stops[col] = pd.to_numeric(stops[col], errors="coerce")

        stop_times["stop_sequence"] = pd.to_numeric(
            stop_times["stop_sequence"], errors="coerce"
        )

        # Keep only valid coordinates and usable sequence values.
        stops = stops.dropna(
            subset=["stop_id", "stop_lat", "stop_lon"]
        ).drop_duplicates("stop_id", keep=False)

        stop_times = stop_times.dropna(
            subset=["trip_id", "stop_id", "stop_sequence"]
        )

        stop_times = stop_times.merge(
            stops,
            on="stop_id",
            how="inner",
            validate="many_to_one",
        )

        stop_times = stop_times.merge(
            trips,
            on="trip_id",
            how="inner",
            validate="many_to_one",
        )

        stop_times = stop_times.sort_values(
            ["trip_id", "stop_sequence"]
        )

        stop_times["previous_stop_id"] = (
            stop_times.groupby("trip_id")["stop_id"].shift(1)
        )
        stop_times["previous_stop_name"] = (
            stop_times.groupby("trip_id")["stop_name"].shift(1)
        )
        stop_times["previous_lat"] = (
            stop_times.groupby("trip_id")["stop_lat"].shift(1)
        )
        stop_times["previous_lon"] = (
            stop_times.groupby("trip_id")["stop_lon"].shift(1)
        )
        stop_times["previous_sequence"] = (
            stop_times.groupby("trip_id")["stop_sequence"].shift(1)
        )

        segments = stop_times.dropna(
            subset=["previous_lat", "previous_lon"]
        ).copy()

        segments["gap_km"] = segments.apply(
            lambda row: haversine_km(
                row["previous_lat"],
                row["previous_lon"],
                row["stop_lat"],
                row["stop_lon"],
            ),
            axis=1,
        )

        segments["city"] = city

        # Preserve exact consecutive-stop evidence for review.
        flagged = segments[segments["gap_km"] > GAP_THRESHOLD_KM]

        for _, row in flagged.iterrows():
            segment_results.append({
                "city": city,
                "route_id": row["route_id"],
                "trip_id": row["trip_id"],
                "previous_stop_sequence": row["previous_sequence"],
                "previous_stop_id": row["previous_stop_id"],
                "previous_stop_name": row["previous_stop_name"],
                "current_stop_sequence": row["stop_sequence"],
                "current_stop_id": row["stop_id"],
                "current_stop_name": row["stop_name"],
                "straight_line_gap_km": row["gap_km"],
                "review_threshold_km": GAP_THRESHOLD_KM,
                "review_status": "REVIEW_LARGE_STOP_GAP",
            })

        trip_summary = (
            segments.groupby(["city", "route_id", "trip_id"], as_index=False)
            .agg(
                estimated_straight_line_trip_km=("gap_km", "sum"),
                largest_consecutive_gap_km=("gap_km", "max"),
                consecutive_segments=("gap_km", "size"),
            )
        )

        trip_summary["large_gap_flag"] = (
            trip_summary["largest_consecutive_gap_km"]
            > GAP_THRESHOLD_KM
        )

        trip_results.append(trip_summary)

        print("  Trips audited:", len(trip_summary))
        print("  Trips with a gap over threshold:",
              int(trip_summary["large_gap_flag"].sum()))
        print("  Consecutive-stop gaps over threshold:", len(flagged))

    all_trips = pd.concat(trip_results, ignore_index=True)

    trip_output = OUTPUT_DIR / "stop_gap_trip_audit.csv"
    all_trips.to_csv(trip_output, index=False)

    segment_output = OUTPUT_DIR / "stop_gap_segment_audit.csv"
    pd.DataFrame(segment_results).to_csv(segment_output, index=False)

    print("\nGAP AUDIT COMPLETE")
    print("Threshold:", GAP_THRESHOLD_KM, "km")
    print("Trips audited:", len(all_trips))
    print("Trips flagged:", int(all_trips["large_gap_flag"].sum()))

    print("\nFlagged trips by city:")
    print(
        all_trips[all_trips["large_gap_flag"]]
        .groupby("city")
        .size()
        .to_string()
    )

    print("\nReports saved:")
    print(trip_output)
    print(segment_output)
    print("\nThese are review flags, not proof of invalid data.")


if __name__ == "__main__":
    main()
