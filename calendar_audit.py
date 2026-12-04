
from pathlib import Path

import pandas as pd

DATA_DIR = Path("data/raw")
REPORT_DIR = Path("reports")
CHECK_DATE = pd.Timestamp("2026-10-28")

WEEKDAY_COLUMNS = [
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
    "sunday",
]

REPORT_COLUMNS = [
    "city",
    "issue",
    "service_id",
    "start_date",
    "end_date",
    "trip_rows",
    "impact_status",
    "audit_date",
]


def audit_calendar(city_dir):
    city = city_dir.name
    calendar_path = city_dir / "calendar.txt"
    exceptions_path = city_dir / "calendar_dates.txt"
    trips_path = city_dir / "trips.txt"

    issues = []

    # Count trips using each service ID.
    if trips_path.exists():
        trips = pd.read_csv(
            trips_path, usecols=["service_id"], dtype=str
        )
        trip_counts = trips["service_id"].value_counts(dropna=False)
    else:
        trip_counts = pd.Series(dtype="int64")

    def add_issue(issue, service_id=None, start_date=None, end_date=None):
        if service_id is None or pd.isna(service_id):
            trip_rows = None
            impact_status = "Not applicable"
        else:
            trip_rows = int(trip_counts.get(service_id, 0))
            impact_status = (
                "Affects trip records"
                if trip_rows > 0
                else "No matching trip records"
            )

        issues.append({
            "city": city,
            "issue": issue,
            "service_id": service_id,
            "start_date": start_date,
            "end_date": end_date,
            "trip_rows": trip_rows,
            "impact_status": impact_status,
            "audit_date": CHECK_DATE.strftime("%Y-%m-%d"),
        })

    if not calendar_path.exists():
        add_issue("Missing calendar.txt")
        return issues

    calendar = pd.read_csv(calendar_path, dtype=str)

    required = {
        "service_id", "start_date", "end_date", *WEEKDAY_COLUMNS
    }
    missing = required - set(calendar.columns)

    if missing:
        add_issue(
            "Missing calendar columns: " + ", ".join(sorted(missing))
        )
        return issues

    for _, row in calendar.iterrows():
        service_id = row["service_id"]
        raw_start = row["start_date"]
        raw_end = row["end_date"]

        start = pd.to_datetime(
            raw_start, format="%Y%m%d", errors="coerce"
        )
        end = pd.to_datetime(
            raw_end, format="%Y%m%d", errors="coerce"
        )

        active_days = [
            day for day in WEEKDAY_COLUMNS
            if str(row[day]).strip() == "1"
        ]

        if pd.isna(start) or pd.isna(end):
            add_issue(
                "Invalid calendar date", service_id, raw_start, raw_end
            )
            continue

        if end < start:
            add_issue(
                "End date precedes start date",
                service_id, raw_start, raw_end
            )

        if end < CHECK_DATE:
            add_issue(
                "Calendar expired before audit date",
                service_id, raw_start, raw_end
            )

        if end > CHECK_DATE + pd.Timedelta(days=365 * 20):
            add_issue(
                "Suspiciously distant calendar end date",
                service_id, raw_start, raw_end
            )

        if not active_days:
            add_issue(
                "No recurring weekdays enabled",
                service_id, raw_start, raw_end
            )

    if exceptions_path.exists():
        exceptions = pd.read_csv(exceptions_path, dtype=str)

        required_exception_columns = {
            "service_id", "date", "exception_type"
        }

        if not required_exception_columns.issubset(exceptions.columns):
            add_issue("Invalid calendar_dates schema")

    return issues


def main():
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    if not DATA_DIR.exists():
        raise FileNotFoundError(f"Data directory not found: {DATA_DIR}")

    city_dirs = sorted(
        path for path in DATA_DIR.iterdir() if path.is_dir()
    )

    all_issues = []

    for city_dir in city_dirs:
        issues = audit_calendar(city_dir)
        all_issues.extend(issues)

        if not issues:
            print(f"{city_dir.name}: no calendar issues detected")
            continue

        print(f"\n{city_dir.name}: {len(issues)} calendar issue(s)")

        for issue in issues:
            print(
                f" - {issue['issue']} | "
                f"service: {issue['service_id']} | "
                f"trips: {issue['trip_rows']} | "
                f"{issue['impact_status']}"
            )

    report = pd.DataFrame(all_issues, columns=REPORT_COLUMNS)
    output_path = REPORT_DIR / "calendar_audit.csv"
    report.to_csv(output_path, index=False)

    print("\nCalendar audit complete.")
    print("Cities checked:", len(city_dirs))
    print("Issues recorded:", len(report))
    print("Saved:", output_path)


if __name__ == "__main__":
    main()
