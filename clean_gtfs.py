
from pathlib import Path
import pandas as pd
import re

# Main project folder
BASE = Path(__file__).resolve().parent
OUTPUT = BASE / "cleaned_gtfs"

# City folder names in E:\Infosys
CITIES = {
    "Bengaluru": "Bangalore",
    "Chennai": "chennai-unified-gtfs",
    "Kochi": "KochiTransport",
    "Hyderabad": "Hyd",
    "Delhi": "Delhi",
    "Pune": "Pune",
    "Mumbai": "Mumbai"
}

# Required GTFS files and accepted spelling variations
FILES = {
    "routes": ["routes.txt"],
    "trips": ["trips.txt"],
    "stops": ["stops.txt"],
    "stop_times": ["stop_times.txt"],
    "calendar": ["calendar.txt", "calender.txt"]
}

report = []
relationship_report = []


def read_file(path):
    """Read CSV/TXT files using pandas 1.1.5-compatible options."""
    return pd.read_csv(
        path,
        dtype=str,
        keep_default_na=False,
        encoding="utf-8-sig",
        error_bad_lines=False,
        warn_bad_lines=True
    )


def find_gtfs_file(city_folder, possible_names):
    """Find a GTFS file even when it is inside a nested folder."""
    if not city_folder.exists():
        return None

    accepted = {name.lower() for name in possible_names}

    for path in city_folder.rglob("*"):
        if (
            path.is_file()
            and path.name.lower() in accepted
            and OUTPUT not in path.parents
        ):
            return path

    return None


def clean_file(df, file_type):
    """Apply basic cleaning to a GTFS DataFrame."""
    df.columns = [str(col).strip().lower() for col in df.columns]

    # Remove leading/trailing spaces from text values
    for column in df.columns:
        df[column] = df[column].map(
            lambda value: value.strip() if isinstance(value, str) else value
        )

    original_rows = len(df)

    # Remove completely empty rows and duplicate rows
    df = df.replace(r"^\s*$", "", regex=True)
    df = df.loc[~df.eq("").all(axis=1)].copy()
    empty_rows_removed = original_rows - len(df)

    before_duplicates = len(df)
    df = df.drop_duplicates().copy()
    duplicates_removed = before_duplicates - len(df)

    # Remove rows missing important identifiers
    required_columns = {
        "routes": ["route_id"],
        "trips": ["route_id", "trip_id", "service_id"],
        "stops": ["stop_id"],
        "stop_times": ["trip_id", "stop_id", "stop_sequence"],
        "calendar": ["service_id"]
    }

    missing_required_rows_removed = 0

    for column in required_columns.get(file_type, []):
        if column in df.columns:
            before = len(df)
            df = df[df[column] != ""].copy()
            missing_required_rows_removed += before - len(df)

    # Validate stop coordinates when provided
    invalid_coordinates_removed = 0

    if file_type == "stops":
        for column in ["stop_lat", "stop_lon"]:
            if column in df.columns:
                values = pd.to_numeric(df[column], errors="coerce")

                if column == "stop_lat":
                    invalid = (values < -90) | (values > 90)
                else:
                    invalid = (values < -180) | (values > 180)

                invalid = invalid | ((df[column] != "") & values.isna())
                invalid = invalid.fillna(False)

                before = len(df)
                df = df[~invalid].copy()
                invalid_coordinates_removed += before - len(df)

    # Validate arrival and departure times.
    # GTFS permits hours greater than 23, but minutes and seconds
    # must be between 00 and 59.
    invalid_times_removed = 0

    if file_type == "stop_times":
        for column in ["arrival_time", "departure_time"]:
            if column in df.columns:
                time_values = df[column]

                valid_format = time_values.str.match(
                    r"^\d+:[0-5]\d:[0-5]\d$"
                )
                invalid = (time_values != "") & ~valid_format

                before = len(df)
                df = df[~invalid].copy()
                invalid_times_removed += before - len(df)

    # Validate weekday flags in calendar.txt
    invalid_weekday_values = 0

    if file_type == "calendar":
        weekdays = [
            "monday", "tuesday", "wednesday", "thursday",
            "friday", "saturday", "sunday"
        ]

        for column in weekdays:
            if column in df.columns:
                invalid = ~df[column].isin(["0", "1", ""])
                invalid_weekday_values += int(invalid.sum())
                df.loc[invalid, column] = ""

        # Validate YYYYMMDD dates
        for column in ["start_date", "end_date"]:
            if column in df.columns:
                valid = df[column].str.match(r"^\d{8}$")
                invalid = (df[column] != "") & ~valid
                df.loc[invalid, column] = ""

    details = {
        "rows_before": original_rows,
        "rows_after": len(df),
        "empty_rows_removed": empty_rows_removed,
        "duplicates_removed": duplicates_removed,
        "missing_required_rows_removed": missing_required_rows_removed,
        "invalid_coordinates_removed": invalid_coordinates_removed,
        "invalid_times_removed": invalid_times_removed,
        "invalid_weekday_values": invalid_weekday_values
    }

    return df, details


def check_relationships(city, data):
    """Check whether GTFS IDs refer to existing records."""

    if "routes" in data and "trips" in data:
        routes = set(data["routes"].get("route_id", []))
        trips = data["trips"]

        if "route_id" in trips:
            invalid = trips[~trips["route_id"].isin(routes)]
            relationship_report.append({
                "city": city,
                "check": "Trips with unknown route_id",
                "count": len(invalid)
            })

    if "trips" in data and "stop_times" in data:
        trips = set(data["trips"].get("trip_id", []))
        stop_times = data["stop_times"]

        if "trip_id" in stop_times:
            invalid = stop_times[~stop_times["trip_id"].isin(trips)]
            relationship_report.append({
                "city": city,
                "check": "Stop times with unknown trip_id",
                "count": len(invalid)
            })

    if "stops" in data and "stop_times" in data:
        stops = set(data["stops"].get("stop_id", []))
        stop_times = data["stop_times"]

        if "stop_id" in stop_times:
            invalid = stop_times[~stop_times["stop_id"].isin(stops)]
            relationship_report.append({
                "city": city,
                "check": "Stop times with unknown stop_id",
                "count": len(invalid)
            })

    if "calendar" in data and "trips" in data:
        services = set(data["calendar"].get("service_id", []))
        trips_df = data["trips"]

        if "service_id" in trips_df:
            invalid = trips_df[
                (trips_df["service_id"] != "")
                & ~trips_df["service_id"].isin(services)
            ]
            relationship_report.append({
                "city": city,
                "check": "Trips with service_id absent from calendar",
                "count": len(invalid)
            })


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)

    for city, folder_name in CITIES.items():
        print(f"\nProcessing {city}...")

        city_folder = BASE / folder_name
        city_output = OUTPUT / city
        city_output.mkdir(parents=True, exist_ok=True)

        cleaned_data = {}

        for file_type, possible_names in FILES.items():
            source = find_gtfs_file(city_folder, possible_names)

            if source is None:
                print(f"  MISSING: {file_type}.txt")
                report.append({
                    "city": city,
                    "file": file_type + ".txt",
                    "status": "Missing file",
                    "source": "",
                    "rows_before": 0,
                    "rows_after": 0
                })
                continue

            try:
                df = read_file(source)
                cleaned_df, details = clean_file(df, file_type)

                # Save cleaned output separately from the original
                destination = city_output / (file_type + ".txt")
                cleaned_df.to_csv(
                    destination,
                    index=False,
                    encoding="utf-8"
                )

                cleaned_data[file_type] = cleaned_df

                report.append({
                    "city": city,
                    "file": file_type + ".txt",
                    "status": "Cleaned",
                    "source": str(source),
                    **details
                })

                print(
                    f"  OK: {file_type}.txt "
                    f"({details['rows_before']} -> {details['rows_after']} rows)"
                )

            except Exception as error:
                print(f"  ERROR: {source} - {error}")

                report.append({
                    "city": city,
                    "file": file_type + ".txt",
                    "status": "Error: " + str(error),
                    "source": str(source),
                    "rows_before": 0,
                    "rows_after": 0
                })

        check_relationships(city, cleaned_data)

    pd.DataFrame(report).to_csv(
        OUTPUT / "cleaning_report.csv",
        index=False,
        encoding="utf-8"
    )

    pd.DataFrame(relationship_report).to_csv(
        OUTPUT / "relationship_report.csv",
        index=False,
        encoding="utf-8"
    )

    print("\nCleaning completed.")
    print(f"Cleaned datasets and reports saved in: {OUTPUT}")


if __name__ == "__main__":
    main()
