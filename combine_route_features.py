
import pandas as pd
from pathlib import Path

REPORTS_DIR = Path("reports")
COMBINED_FILENAME = "combined_route_features.csv"
DISTANCE_FILENAME = "route_distance_features.csv"
KEYS = ["city", "route_id"]


def load_route_features():
    # Exclude the previous combined output from the source files.
    route_files = sorted(
        file_path
        for file_path in REPORTS_DIR.glob("*_route_features.csv")
        if file_path.name != COMBINED_FILENAME
    )

    if not route_files:
        raise FileNotFoundError(
            "No city-specific *_route_features.csv files found."
        )

    frames = []

    for file_path in route_files:
        print("Reading:", file_path.name)
        frame = pd.read_csv(
            file_path,
            dtype={"city": str, "route_id": str}
        )

        missing = [
            column for column in KEYS + ["scheduled_trip_count"]
            if column not in frame.columns
        ]
        if missing:
            raise ValueError(
                "{} is missing columns: {}".format(
                    file_path.name, missing
                )
            )

        frames.append(frame)

    routes = pd.concat(frames, ignore_index=True)

    duplicates = routes[
        routes.duplicated(KEYS, keep=False)
    ]

    if not duplicates.empty:
        print(duplicates[KEYS].to_string(index=False))
        raise ValueError(
            "Duplicate city/route IDs in source route features."
        )

    print("\nSource files loaded:", len(route_files))
    print("Source route rows:", len(routes))
    print("Duplicate source keys: 0")

    return routes


def load_distance_features():
    distance_path = REPORTS_DIR / DISTANCE_FILENAME

    if not distance_path.exists():
        raise FileNotFoundError(
            "Distance report not found: {}".format(distance_path)
        )

    distances = pd.read_csv(
        distance_path,
        dtype={"city": str, "route_id": str}
    )

    required = KEYS + ["median_shape_distance_km"]
    missing = [
        column for column in required
        if column not in distances.columns
    ]

    if missing:
        raise ValueError(
            "Distance report is missing columns: {}".format(missing)
        )

    duplicates = distances[
        distances.duplicated(KEYS, keep=False)
    ]

    if not duplicates.empty:
        print(duplicates[KEYS].to_string(index=False))
        raise ValueError(
            "Duplicate city/route IDs in distance features."
        )

    print("Distance-feature rows:", len(distances))
    return distances


def main():
    if not REPORTS_DIR.exists():
        raise FileNotFoundError(
            "Reports directory not found: {}".format(REPORTS_DIR)
        )

    routes = load_route_features()
    distances = load_distance_features()

    combined = routes.merge(
        distances,
        on=KEYS,
        how="left",
        validate="one_to_one",
        indicator=True
    )

    # A distance is available only when a value was calculated.
    combined["distance_available"] = (
        combined["median_shape_distance_km"].notna()
    )

    combined["distance_status"] = combined[
        "distance_available"
    ].map({
        True: "Available",
        False: "Unavailable"
    })

    combined["distance_match_status"] = combined["_merge"].map({
        "both": "Matched",
        "left_only": "No distance record",
        "right_only": "Distance only"
    })

    combined.drop(columns=["_merge"], inplace=True)

    if len(combined) != len(routes):
        raise ValueError(
            "Unexpected row-count change during the left join."
        )

    if combined.duplicated(KEYS).any():
        raise ValueError(
            "Final combined report contains duplicate city/route IDs."
        )

    output_path = REPORTS_DIR / COMBINED_FILENAME
    combined.to_csv(output_path, index=False)

    print("\nCombined route-feature report created.")
    print("Source route rows:", len(routes))
    print("Combined rows:", len(combined))
    print("Routes with distance:", int(
        combined["distance_available"].sum()
    ))
    print("Routes without distance:", int(
        (~combined["distance_available"]).sum()
    ))

    print("\nDistance availability by city:")
    summary = combined.groupby("city").agg(
        route_count=("route_id", "count"),
        routes_with_distance=("distance_available", "sum")
    )
    summary["routes_without_distance"] = (
        summary["route_count"] - summary["routes_with_distance"]
    )
    summary["distance_coverage_percent"] = (
        summary["routes_with_distance"]
        / summary["route_count"] * 100
    ).round(2)

    print(summary.to_string())
    print("\nFinal duplicate city/route IDs: 0")
    print("Saved:", output_path)


if __name__ == "__main__":
    main()

