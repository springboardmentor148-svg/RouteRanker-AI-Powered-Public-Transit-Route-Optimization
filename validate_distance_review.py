
from pathlib import Path
import pandas as pd

base_path = Path("reports/estimated_stop_distances.csv")
review_path = Path("reports/estimated_stop_distances_review.csv")
trip_path = Path("reports/stop_gap_exceptions.csv")
segment_path = Path("reports/stop_gap_segment_audit.csv")

base_columns = [
    "city",
    "route_id",
    "estimated_mean_trip_distance_km",
    "trips_with_distance",
    "distance_method",
    "distance_status",
]

checks = []


def check(name, condition, detail=""):
    passed = bool(condition)
    checks.append((name, passed, detail))
    print(f"{'PASS' if passed else 'FAIL'}: {name}")
    if detail:
        print(f"      {detail}")


try:
    for path in [base_path, review_path, trip_path, segment_path]:
        check(
            f"File exists: {path}",
            path.exists(),
        )

    if not all(
        path.exists()
        for path in [base_path, review_path, trip_path, segment_path]
    ):
        raise FileNotFoundError("One or more required report files are missing.")

    base = pd.read_csv(
        base_path, dtype={"route_id": str}, low_memory=False
    )
    review = pd.read_csv(
        review_path, dtype={"route_id": str}, low_memory=False
    )
    trips = pd.read_csv(
        trip_path,
        dtype={"route_id": str, "trip_id": str},
        low_memory=False,
    )
    segments = pd.read_csv(
        segment_path, dtype={"route_id": str}, low_memory=False
    )

    check(
        "Original distance report has expected columns",
        all(column in base.columns for column in base_columns),
    )

    check(
        "Both distance reports contain 2,015 rows",
        len(base) == 2015 and len(review) == 2015,
        f"Original: {len(base)}; review: {len(review)}",
    )

    check(
        "Original report has unique city/route keys",
        not base.duplicated(["city", "route_id"]).any(),
    )

    check(
        "Review report has unique city/route keys",
        not review.duplicated(["city", "route_id"]).any(),
    )

    check(
        "Review report contains all original columns",
        all(column in review.columns for column in base_columns),
    )

    if all(column in review.columns for column in base_columns):
        original_sorted = (
            base[base_columns]
            .sort_values(["city", "route_id"])
            .reset_index(drop=True)
        )
        review_sorted = (
            review[base_columns]
            .sort_values(["city", "route_id"])
            .reset_index(drop=True)
        )

        try:
            pd.testing.assert_frame_equal(
                original_sorted,
                review_sorted,
                check_dtype=False,
                check_exact=False,
                rtol=1e-9,
                atol=1e-9,
            )
            original_values_match = True
        except AssertionError:
            original_values_match = False

        check(
            "Original distance values are preserved in review report",
            original_values_match,
        )

    required_review_columns = [
        "flagged_trips",
        "largest_flagged_gap_km",
        "review_status",
    ]
    check(
        "Review-specific columns exist",
        all(column in review.columns for column in required_review_columns),
    )

    if all(column in review.columns for column in required_review_columns):
        counts = pd.to_numeric(review["flagged_trips"], errors="coerce")
        gaps = pd.to_numeric(
            review["largest_flagged_gap_km"], errors="coerce"
        )

        check(
            "Flagged-trip counts are present and non-negative",
            counts.notna().all() and (counts >= 0).all(),
        )

        flagged = counts > 0
        check(
            "Exactly 12 routes are flagged",
            int(flagged.sum()) == 12,
            f"Found {int(flagged.sum())} flagged routes",
        )

        check(
            "Every flagged route has a maximum gap above 50 km",
            gaps[flagged].notna().all()
            and (gaps[flagged] > 50).all(),
        )

        check(
            "Review labels match flagged-trip counts",
            (
                review.loc[flagged, "review_status"]
                == "REVIEW_REQUIRED"
            ).all()
            and (
                review.loc[~flagged, "review_status"]
                == "NO_GAP_FLAG_IN_AUDIT"
            ).all(),
        )

    if "distance_method" in base.columns:
        check(
            "Distance method identifies straight-line estimates",
            base["distance_method"]
            .astype(str)
            .str.contains("straight-line", case=False)
            .all(),
        )

    if "distance_status" in base.columns:
        check(
            "Distance status does not claim road-distance validation",
            base["distance_status"]
            .astype(str)
            .eq("ESTIMATE_NOT_ROAD_DISTANCE")
            .all(),
        )

    check(
        "Trip exception report contains 64 rows",
        len(trips) == 64,
        f"Found {len(trips)} rows",
    )

    check(
        "Segment audit contains 195 rows",
        len(segments) == 195,
        f"Found {len(segments)} rows",
    )

except Exception as exc:
    print(f"\nERROR while running validation: {exc}")

failed = [name for name, passed, _ in checks if not passed]

print("\n--- VALIDATION SUMMARY ---")
print(f"Checks passed: {len(checks) - len(failed)}")
print(f"Checks failed: {len(failed)}")

if failed:
    print("Review the failed checks before proceeding.")
    raise SystemExit(1)

print("All validation checks passed. No report files were modified.")
