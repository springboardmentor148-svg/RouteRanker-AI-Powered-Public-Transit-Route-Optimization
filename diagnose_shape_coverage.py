
from pathlib import Path
import pandas as pd

DATA_DIR = Path("data/raw")


def read_csv(path, columns=None):
    if not path.exists():
        return None

    try:
        return pd.read_csv(
            path,
            dtype=str,
            usecols=columns,
            low_memory=False,
        )
    except (ValueError, pd.errors.ParserError) as exc:
        print(f"  ERROR reading {path.name}: {exc}")
        return None


def main():
    if not DATA_DIR.exists():
        raise FileNotFoundError(
            f"Data directory not found: {DATA_DIR}"
        )

    print("GTFS SHAPE COVERAGE DIAGNOSTIC")
    print("=" * 72)

    for city_dir in sorted(DATA_DIR.iterdir()):
        if not city_dir.is_dir():
            continue

        routes_path = city_dir / "routes.txt"
        trips_path = city_dir / "trips.txt"
        shapes_path = city_dir / "shapes.txt"

        if not trips_path.exists():
            continue

        print(f"\nCITY: {city_dir.name}")
        print("-" * 72)

        routes = read_csv(routes_path, ["route_id"])
        trips = read_csv(
            trips_path,
            ["route_id", "shape_id"],
        )

        if trips is None:
            print("  Could not read trips.txt.")
            continue

        if "route_id" not in trips.columns:
            print("  trips.txt has no route_id column.")
            continue

        print("  Trip rows:", len(trips))
        print("  Routes referenced by trips:",
              trips["route_id"].nunique())

        if routes is not None:
            print("  Routes in routes.txt:", routes["route_id"].nunique())
            print("  Missing route IDs in trips:",
                  int(trips["route_id"].isna().sum()))

        if "shape_id" not in trips.columns:
            print("  trips.txt has no shape_id column.")
            continue

        missing_shape = (
            trips["shape_id"].isna()
            | trips["shape_id"].str.strip().eq("")
        )

        print("  Trips with missing shape_id:",
              int(missing_shape.sum()))
        print("  Distinct nonempty trip shape IDs:",
              trips.loc[~missing_shape, "shape_id"].nunique())

        if not shapes_path.exists():
            print("  shapes.txt: MISSING")
            continue

        shapes = read_csv(
            shapes_path,
            ["shape_id", "shape_pt_lat", "shape_pt_lon",
             "shape_pt_sequence"],
        )

        if shapes is None:
            print("  shapes.txt: could not be read.")
            continue

        print("  Shape-point rows:", len(shapes))
        print("  Distinct shape IDs in shapes.txt:",
              shapes["shape_id"].nunique())

        valid_trip_ids = set(
            trips.loc[~missing_shape, "shape_id"].dropna()
        )
        available_shape_ids = set(
            shapes["shape_id"].dropna()
        )

        matched = valid_trip_ids & available_shape_ids
        unmatched = valid_trip_ids - available_shape_ids

        print("  Trip shape IDs matched:", len(matched))
        print("  Trip shape IDs unmatched:", len(unmatched))

        if valid_trip_ids:
            print("  Distinct shape-ID match rate: {:.1f}%".format(
                100 * len(matched) / len(valid_trip_ids)
            ))

        trips_with_shapes = trips.loc[
            ~missing_shape
            & trips["shape_id"].isin(available_shape_ids)
        ]

        print("  Trip rows referencing available shapes:",
              len(trips_with_shapes))

        if routes is not None:
            routes_with_shapes = trips_with_shapes["route_id"].nunique()
            print("  Routes with at least one available shape:",
                  routes_with_shapes)
            print("  Routes in routes.txt without a matched trip shape:",
                  routes["route_id"].nunique() - routes_with_shapes)


if __name__ == "__main__":
    main()
