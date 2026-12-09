
from pathlib import Path
from itertools import combinations
import pandas as pd

BASE = Path(__file__).resolve().parent
DATA = BASE / "cleaned_gtfs"
INPUT = BASE / "route_analysis_results" / "overlapping_routes.csv"
OUTPUT = BASE / "route_analysis_results" / "improved_overlapping_routes.csv"

CITIES = [
    "Bengaluru", "Chennai", "Kochi", "Hyderabad",
    "Delhi", "Pune", "Mumbai"
]

def read_file(city, filename):
    path = DATA / city / filename

    if not path.exists():
        return pd.DataFrame()

    try:
        df = pd.read_csv(
            path,
            dtype=str,
            keep_default_na=False,
            encoding="utf-8-sig"
        )
        df.columns = df.columns.str.strip().str.lower()
        return df
    except Exception as error:
        print(f"Could not read {path}: {error}")
        return pd.DataFrame()


def main():
    if not INPUT.exists():
        print("Missing overlapping_routes.csv")
        return

    overlaps = pd.read_csv(INPUT, dtype=str)
    overlaps.columns = overlaps.columns.str.strip().str.lower()

    results = []

    for city in CITIES:
        print(f"Processing {city}...")

        trips = read_file(city, "trips.txt")
        stop_times = read_file(city, "stop_times.txt")

        required_trips = {"trip_id", "route_id"}
        required_times = {"trip_id", "stop_id"}

        if not required_trips.issubset(trips.columns):
            print("  Skipped: trips.txt lacks required columns")
            continue

        if not required_times.issubset(stop_times.columns):
            print("  Skipped: stop_times.txt lacks required columns")
            continue

        trips = trips[["trip_id", "route_id"]].drop_duplicates()
        stop_times = stop_times[["trip_id", "stop_id"]].drop_duplicates()

        stop_times = stop_times[
            (stop_times["trip_id"] != "") &
            (stop_times["stop_id"] != "")
        ]

        stop_routes = stop_times.merge(
            trips, on="trip_id", how="inner"
        )

        stop_routes = stop_routes[
            (stop_routes["route_id"] != "") &
            (stop_routes["stop_id"] != "")
        ][["route_id", "stop_id"]].drop_duplicates()

        # Total distinct stops served by each route
        route_stop_counts = (
            stop_routes.groupby("route_id")["stop_id"]
            .nunique()
            .to_dict()
        )

        city_overlaps = overlaps[
            overlaps["city"] == city
        ]

        for row in city_overlaps.itertuples(index=False):
            route_a = str(row.route_a)
            route_b = str(row.route_b)

            shared = int(row.shared_stop_count)
            total_a = route_stop_counts.get(route_a, 0)
            total_b = route_stop_counts.get(route_b, 0)

            if total_a == 0 or total_b == 0:
                continue

            # Jaccard similarity: shared stops divided by
            # all distinct stops served by either route.
            union_count = total_a + total_b - shared

            if union_count <= 0:
                continue

            jaccard = shared / union_count

            # Shared stops as a percentage of the smaller route
            smaller_route_pct = shared / min(total_a, total_b) * 100

            results.append({
                "city": city,
                "route_a": route_a,
                "route_b": route_b,
                "shared_stop_count": shared,
                "route_a_stop_count": total_a,
                "route_b_stop_count": total_b,
                "jaccard_similarity_pct": round(jaccard * 100, 2),
                "smaller_route_shared_pct": round(
                    smaller_route_pct, 2
                )
            })

    result_df = pd.DataFrame(results)

    if result_df.empty:
        print("No overlap records could be evaluated.")
        return

    # Sort most similar route pairs first
    result_df = result_df.sort_values(
        ["city", "jaccard_similarity_pct", "shared_stop_count"],
        ascending=[True, False, False]
    )

    result_df.to_csv(OUTPUT, index=False)

    # Produce a shortlist, using thresholds as screening rules.
    shortlist = result_df[
        (result_df["shared_stop_count"] >= 5) &
        (result_df["jaccard_similarity_pct"] >= 20)
    ]

    shortlist_path = (
        BASE / "route_analysis_results" /
        "potentially_similar_routes.csv"
    )
    shortlist.to_csv(shortlist_path, index=False)

    print("\nOverlap improvement completed.")
    print(f"All evaluated pairs: {len(result_df):,}")
    print(f"Potentially similar pairs: {len(shortlist):,}")
    print(f"Detailed results: {OUTPUT}")
    print(f"Shortlist: {shortlist_path}")


if __name__ == "__main__":
    main()
