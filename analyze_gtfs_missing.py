
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent

CITIES = {
    "Bengaluru": "Bangalore",
    "Chennai": "chennai-unified-gtfs",
    "Kochi": "KochiTransport",
    "Hyderabad": "Hyd",
    "Delhi": "Delhi",
    "Pune": "Pune",
    "Mumbai": "Mumbai"
}

GTFS_FILES = [
    "routes.txt",
    "trips.txt",
    "stops.txt",
    "stop_times.txt",
    "calendar.txt",
    "calender.txt",
    "calendar_dates.txt",
    "agency.txt",
    "frequencies.txt",
    "shapes.txt",
    "feed_info.txt"
]

OUTPUT = BASE / "gtfs_missing_analysis"
OUTPUT.mkdir(exist_ok=True)

summary = []
details = []
affected_rows = []

for city, folder_name in CITIES.items():
    city_folder = BASE / folder_name
    print(f"\nAnalyzing {city}")

    if not city_folder.exists():
        print("City folder not found:", city_folder)
        continue

    for file_path in city_folder.rglob("*.txt"):
        if file_path.name.lower() not in GTFS_FILES:
            continue

        try:
            df = pd.read_csv(
                file_path,
                dtype=str,
                encoding="utf-8-sig",
                keep_default_na=False,
                error_bad_lines=False,
                warn_bad_lines=True
            )

            df.columns = df.columns.str.strip()

            # Treat empty and whitespace-only cells as missing.
            df = df.apply(
                lambda column: column.map(
                    lambda value: value.strip()
                    if isinstance(value, str) else value
                )
            )
            df = df.replace("", pd.NA)

            missing = df.isna()
            total_missing = int(missing.sum().sum())

            summary.append({
                "City": city,
                "File": file_path.name,
                "Path": str(file_path),
                "Rows": len(df),
                "Columns": len(df.columns),
                "Missing Cells": total_missing,
                "Columns With Missing Values": int(
                    missing.any(axis=0).sum()
                )
            })

            for column in df.columns:
                count = int(missing[column].sum())

                if count:
                    details.append({
                        "City": city,
                        "File": file_path.name,
                        "Column": column,
                        "Missing Values": count
                    })

            rows_with_missing = df[missing.any(axis=1)].copy()

            for index, row in rows_with_missing.iterrows():
                for column in df.columns:
                    if pd.isna(row[column]):
                        affected_rows.append({
                            "City": city,
                            "File": file_path.name,
                            "Original Row Number": index + 2,
                            "Column": column
                        })

            print(
                f"{file_path.name}: {len(df)} rows, "
                f"{total_missing} missing cells"
            )

        except Exception as error:
            print(f"ERROR reading {file_path}: {error}")

pd.DataFrame(summary).to_csv(
    OUTPUT / "gtfs_missing_summary.csv", index=False
)
pd.DataFrame(details).to_csv(
    OUTPUT / "gtfs_missing_details.csv", index=False
)
pd.DataFrame(affected_rows).to_csv(
    OUTPUT / "gtfs_missing_locations.csv", index=False
)

print("\nAnalysis completed.")
print("Reports saved to:", OUTPUT)
