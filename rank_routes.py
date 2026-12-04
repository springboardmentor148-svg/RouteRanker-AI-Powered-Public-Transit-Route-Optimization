
import pandas as pd
from pathlib import Path

INPUT_PATH = Path("reports/combined_route_features.csv")
CALENDAR_IMPACT_PATH = Path("reports/calendar_route_impact.csv")
OUTPUT_PATH = Path("reports/route_priority_ranking.csv")

KEYS = ["city", "route_id"]

REQUIRED_COLUMNS = [
    "city",
    "route_id",
    "scheduled_trip_count",
    "trips_flagged_for_review",
    "extreme_schedule_trip_count",
    "unflagged_trip_count",
    "shapes_with_large_gaps",
    "distance_quality",
    "average_headway_minutes",
    "headway_observation_count",
]


def load_data():
    if not INPUT_PATH.exists():
        raise FileNotFoundError(
            f"Input report not found: {INPUT_PATH}"
        )

    data = pd.read_csv(
        INPUT_PATH,
        dtype={"city": str, "route_id": str},
    )

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    if data[KEYS].isna().any().any():
        raise ValueError("Missing city or route ID found.")

    if data.duplicated(KEYS).any():
        raise ValueError("Duplicate city/route IDs found.")

    numeric_columns = [
        "scheduled_trip_count",
        "trips_flagged_for_review",
        "extreme_schedule_trip_count",
        "unflagged_trip_count",
        "shapes_with_large_gaps",
        "average_headway_minutes",
        "headway_observation_count",
    ]

    for column in numeric_columns:
        data[column] = pd.to_numeric(
            data[column],
            errors="coerce",
        )

    return data


def add_calendar_impact(data):
    """Attach calendar audit information without changing scores."""

    data = data.copy()

    data["calendar_review_required"] = False
    data["calendar_issue_count"] = 0
    data["calendar_affected_trip_rows"] = 0

    if not CALENDAR_IMPACT_PATH.exists():
        print(
            "Warning: calendar impact report not found; "
            "calendar review fields remain at their defaults."
        )
        return data

    impact = pd.read_csv(
        CALENDAR_IMPACT_PATH,
        dtype={"city": str, "route_id": str},
    )

    required = {
        "city",
        "route_id",
        "calendar_issue",
        "affected_trip_rows",
        "service_id",
    }

    missing = required - set(impact.columns)

    if missing:
        raise ValueError(
            "Calendar impact report missing columns: "
            f"{sorted(missing)}"
        )

    # Services without route IDs cannot be assigned to a route.
    impact = impact.dropna(subset=KEYS).copy()

    impact["affected_trip_rows"] = pd.to_numeric(
        impact["affected_trip_rows"],
        errors="coerce",
    ).fillna(0)

    # Prevent duplicate issue records for the same service and route.
    impact = impact.drop_duplicates(
        subset=[
            "city",
            "route_id",
            "calendar_issue",
            "service_id",
        ]
    )

    route_impact = (
        impact.groupby(KEYS, as_index=False)
        .agg(
            calendar_issue_count=(
                "calendar_issue",
                "nunique",
            ),
            calendar_affected_trip_rows=(
                "affected_trip_rows",
                "sum",
            ),
        )
    )

    route_impact["calendar_review_required"] = True

    # The incoming data already has default calendar columns.
    # Remove them before merging to prevent redundant suffix columns.
    data = data.drop(
        columns=[
            "calendar_review_required",
            "calendar_issue_count",
            "calendar_affected_trip_rows",
        ],
        errors="ignore",
    )

    data = data.merge(
        route_impact,
        on=KEYS,
        how="left",
        validate="one_to_one",
    )

    data["calendar_review_required"] = (
        data["calendar_review_required"]
        .fillna(False)
        .astype(bool)
    )

    data["calendar_issue_count"] = (
        data["calendar_issue_count"]
        .fillna(0)
        .astype(int)
    )

    data["calendar_affected_trip_rows"] = (
        data["calendar_affected_trip_rows"]
        .fillna(0)
        .astype(int)
    )

    return data


def calculate_operational_screening(data):
    """Rank scheduled trip volume within each city."""

    data = data.copy()

    data["trip_count_available"] = (
        data["scheduled_trip_count"].notna()
    )

    data["trip_volume_percentile"] = (
        data.groupby("city")["scheduled_trip_count"]
        .rank(pct=True, method="average")
        .mul(100)
        .where(data["trip_count_available"])
        .round(2)
    )

    # Screening score: scheduled trip volume percentile only.
    # This is not a measure of actual efficiency or demand.
    data["operational_screening_score"] = (
        0.5 * data["trip_volume_percentile"]
    ).round(2)

    data["priority_score"] = (
        data["operational_screening_score"]
    )

    data["priority_level"] = pd.cut(
        data["operational_screening_score"],
        bins=[-0.01, 12.5, 25, 37.5, 50.01],
        labels=["Low", "Moderate", "High", "Very High"],
        include_lowest=True,
    )

    def explain_priority(value):
        if pd.isna(value):
            return "Scheduled trip volume unavailable"

        if value >= 80:
            return (
                "Upper-percentile scheduled trip volume; "
                "investigate further"
            )

        return (
            "Scheduled trip volume available; "
            "routine screening"
        )

    data["priority_reasons"] = (
        data["trip_volume_percentile"].apply(explain_priority)
    )

    return data


def classify_data_quality(row):
    issues = []

    if pd.isna(row["scheduled_trip_count"]):
        issues.append("Scheduled trip count unavailable")

    if pd.isna(row["unflagged_trip_count"]):
        issues.append("Unflagged-trip count unavailable")
    elif row["unflagged_trip_count"] == 0:
        issues.append("No unflagged trips")

    if pd.isna(row["trips_flagged_for_review"]):
        issues.append("Duration-review count unavailable")
    elif row["trips_flagged_for_review"] > 0:
        issues.append("Trips flagged for duration review")

    if pd.isna(row["extreme_schedule_trip_count"]):
        issues.append("Extreme-schedule count unavailable")
    elif row["extreme_schedule_trip_count"] > 0:
        issues.append("Extreme schedule times detected")

    if pd.isna(row["shapes_with_large_gaps"]):
        issues.append("Geometry-gap assessment unavailable")
    elif row["shapes_with_large_gaps"] > 0:
        issues.append("Route geometry needs review")

    if pd.isna(row["average_headway_minutes"]):
        issues.append("Headway unavailable")

    if row["calendar_review_required"]:
        issues.append("Calendar review required")

    if not issues:
        return "No listed issue detected"

    return "; ".join(issues)


def investigation_category(row):
    # Calendar metadata issues are reviewed first.
    if row["calendar_review_required"]:
        return "Calendar data review"

    if (
        pd.isna(row["unflagged_trip_count"])
        or row["unflagged_trip_count"] == 0
        or pd.isna(row["trips_flagged_for_review"])
        or row["trips_flagged_for_review"] > 0
        or pd.isna(row["extreme_schedule_trip_count"])
        or row["extreme_schedule_trip_count"] > 0
    ):
        return "Data quality review"

    if (
        pd.notna(row["shapes_with_large_gaps"])
        and row["shapes_with_large_gaps"] > 0
    ):
        return "Geometry data review"

    if pd.isna(row["average_headway_minutes"]):
        return "Headway data review"

    if (
        pd.notna(row["trip_volume_percentile"])
        and row["trip_volume_percentile"] >= 80
    ):
        return "Upper-percentile trip volume: investigate"

    return "Routine screening"


def validate_output(data, original_row_count):
    """Check output integrity before saving."""

    if len(data) != original_row_count:
        raise ValueError(
            "Unexpected change in route count: "
            f"{original_row_count} -> {len(data)}"
        )

    if data.duplicated(KEYS).any():
        raise ValueError(
            "Duplicate city/route IDs in final ranking."
        )

    unexpected_column = "calendar_review_required_calendar"

    if unexpected_column in data.columns:
        raise ValueError(
            f"Unexpected merge column remains: {unexpected_column}"
        )

    if data["calendar_review_required"].isna().any():
        raise ValueError(
            "Missing values found in calendar review flags."
        )

    if not data["operational_screening_score"].dropna().between(
        0, 50
    ).all():
        raise ValueError(
            "Operational screening scores must be between 0 and 50."
        )


def main():
    data = load_data()
    original_row_count = len(data)

    data = add_calendar_impact(data)
    data = calculate_operational_screening(data)

    data["data_quality_status"] = data.apply(
        classify_data_quality,
        axis=1,
    )

    data["investigation_category"] = data.apply(
        investigation_category,
        axis=1,
    )

    data = data.sort_values(
        [
            "city",
            "operational_screening_score",
            "scheduled_trip_count",
        ],
        ascending=[True, False, False],
        na_position="last",
    )

    validate_output(data, original_row_count)

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    data.to_csv(OUTPUT_PATH, index=False)

    print("Route screening report created.")
    print("Total routes:", len(data))
    print("Cities:", data["city"].nunique())
    print(
        "Duplicate city/route IDs:",
        data.duplicated(KEYS).sum(),
    )
    print(
        "Routes requiring calendar review:",
        int(data["calendar_review_required"].sum()),
    )
    print(
        "Trip rows linked to flagged calendar services "
        "across routes:",
        int(data["calendar_affected_trip_rows"].sum()),
    )

    print("\nPriority levels:")
    print(data["priority_level"].value_counts().to_string())

    print("\nInvestigation categories:")
    print(
        data["investigation_category"]
        .value_counts()
        .to_string()
    )

    print("\nCalendar review by city:")
    print(
        data.groupby("city")["calendar_review_required"]
        .sum()
        .to_string()
    )

    print("\nSaved:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
