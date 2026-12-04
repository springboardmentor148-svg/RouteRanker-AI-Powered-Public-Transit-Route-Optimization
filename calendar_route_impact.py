
from pathlib import Path

import pandas as pd

DATA_DIR = Path("data/raw")
REPORT_DIR = Path("reports")
AUDIT_PATH = REPORT_DIR / "calendar_audit.csv"
OUTPUT_PATH = REPORT_DIR / "calendar_route_impact.csv"


def main():
    if not AUDIT_PATH.exists():
        raise FileNotFoundError(f"Audit report not found: {AUDIT_PATH}")

    audit = pd.read_csv(AUDIT_PATH, dtype=str)
    affected_services = audit.dropna(subset=["service_id"])

    results = []

    for city, city_issues in affected_services.groupby("city"):
        trips_path = DATA_DIR / city / "trips.txt"

        if not trips_path.exists():
            print(f"{city}: trips.txt not found; skipping")
            continue

        trips = pd.read_csv(
            trips_path,
            usecols=["route_id", "service_id"],
            dtype=str,
        )

        for _, issue in city_issues.iterrows():
            service_id = issue["service_id"]

            matching = trips[trips["service_id"] == service_id]

            if matching.empty:
                results.append({
                    "city": city,
                    "route_id": None,
                    "service_id": service_id,
                    "calendar_issue": issue["issue"],
                    "affected_trip_rows": 0,
                    "impact_status": "No matching trip records",
                })
                continue

            route_counts = matching.groupby("route_id").size()

            for route_id, trip_count in route_counts.items():
                results.append({
                    "city": city,
                    "route_id": route_id,
                    "service_id": service_id,
                    "calendar_issue": issue["issue"],
                    "affected_trip_rows": int(trip_count),
                    "impact_status": "Calendar review required",
                })

    columns = [
        "city",
        "route_id",
        "service_id",
        "calendar_issue",
        "affected_trip_rows",
        "impact_status",
    ]

    report = pd.DataFrame(results, columns=columns)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    report.to_csv(OUTPUT_PATH, index=False)

    print("\nCalendar route impact report complete.")
    print("Rows written:", len(report))
    print("Affected routes:", report.loc[
        report["route_id"].notna(),
        ["city", "route_id"]
    ].drop_duplicates().shape[0])
    print("Saved:", OUTPUT_PATH)

    if not report.empty:
        print("\nImpact by city:")
        print(
            report.groupby("city")["affected_trip_rows"]
            .sum()
            .sort_values(ascending=False)
            .to_string()
        )


if __name__ == "__main__":
    main()
