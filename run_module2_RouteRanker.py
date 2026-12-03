"""Module 2 runner for RouteRanker.

Run from any working directory:
    python D:\\RouteRanker\\run_module2.py
    python D:\\RouteRanker\\run_module2.py delhi
    python D:\\RouteRanker\\run_module2.py delhi kochi

The project root is detected from this script's location. Original GTFS files
under data/raw are read only. Engineered CSVs are written to data/processed
and reports are written to reports.
"""
from __future__ import annotations

import datetime
import re
import sys
from pathlib import Path
from typing import Optional

import pandas as pd

from src import cleaning, inspect_gtfs as ig, module2_features as m2
from src.feature_dictionary import FEATURES


PROJECT_ROOT = Path(__file__).resolve().parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"
SKIP_DIRS = {"sample_city", "demo", "module4"}
REQUIRED_GTFS_FILES = {"routes.txt", "trips.txt", "stop_times.txt", "stops.txt"}


def md_table(df: pd.DataFrame, floatfmt: str = "{:,.2f}") -> str:
    """Render a DataFrame as a Markdown table."""
    if df.empty:
        return "_none_\n"
    cols = list(df.columns)
    out = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for _, row in df.iterrows():
        values = []
        for value in row:
            if pd.isna(value):
                values.append("")
            elif isinstance(value, (float, int)) and not isinstance(value, bool):
                try:
                    values.append(floatfmt.format(value))
                except (ValueError, TypeError):
                    values.append(str(value))
            else:
                values.append(str(value))
        out.append("| " + " | ".join(values) + " |")
    return "\n".join(out) + "\n"


def has_required_gtfs_files(folder: Path) -> bool:
    """Return True when all four required GTFS text files are in this folder."""
    try:
        names = {p.name.lower() for p in folder.iterdir() if p.is_file()}
    except OSError:
        return False
    return REQUIRED_GTFS_FILES.issubset(names)


def find_gtfs_folder(city_folder: Path) -> Optional[Path]:
    """Find the folder containing the required GTFS files, including nested ZIP extracts."""
    if has_required_gtfs_files(city_folder):
        return city_folder

    # Module 1's shared helper extracts ZIP feeds without modifying the ZIP.
    # Call it only when this city has an archive but no extracted GTFS tables.
    zip_files = list(city_folder.glob("*.zip"))
    if zip_files:
        try:
            ig.ensure_extracted(str(city_folder))
        except Exception as exc:
            print(f"  Warning: could not extract GTFS archive in {city_folder}: {exc}")

    if has_required_gtfs_files(city_folder):
        return city_folder

    # Some feeds put the text files inside a nested directory in the ZIP.
    for candidate in sorted(p for p in city_folder.rglob("*") if p.is_dir()):
        if has_required_gtfs_files(candidate):
            return candidate
    return None


def process_city(city: str):
    city_folder = RAW_DIR / city
    if not city_folder.is_dir():
        raise FileNotFoundError(f"City folder does not exist: {city_folder}")

    gtfs_folder = find_gtfs_folder(city_folder)
    if gtfs_folder is None:
        raise FileNotFoundError(
            f"Original GTFS files not found in {city_folder}. Required files: "
            + ", ".join(sorted(REQUIRED_GTFS_FILES))
            + ". This folder may contain only previously generated CSV outputs."
        )

    print(f"  Reading GTFS files from: {gtfs_folder}", flush=True)
    raw_tables = cleaning.load_raw(str(gtfs_folder))
    cleaned_tables, cleaning_log = cleaning.clean_city(raw_tables, city)
    shapes = ig.read_file(str(gtfs_folder), "shapes")
    outputs = m2.build_all(cleaned_tables, shapes)

    city_output_dir = PROCESSED_DIR / city
    city_output_dir.mkdir(parents=True, exist_ok=True)

    route_features = outputs["route_features"].copy()
    if "city" in route_features.columns:
        route_features["city"] = city
    else:
        route_features.insert(0, "city", city)

    route_features.to_csv(city_output_dir / "route_features.csv", index=False)
    outputs["route_hour_features"].to_csv(city_output_dir / "route_hour_features.csv", index=False)
    outputs["stop_usage"].to_csv(city_output_dir / "stop_usage.csv", index=False)
    outputs["trip_features"].to_csv(city_output_dir / "trip_features.csv", index=False)
    cleaning_log.to_csv(city_output_dir / "cleaning_log.csv", index=False)

    # Return a copy with the city column so the combined output is consistent.
    outputs["route_features"] = route_features
    return outputs, cleaning_log, shapes is not None


def write_reports(route_features_all, cleaning_logs, summaries, missing_rows, cities):
    """Write the Module 2 reports based on the cities processed successfully."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    all_features = pd.concat(route_features_all, ignore_index=True)
    all_features.to_csv(PROCESSED_DIR / "all_cities_route_features.csv", index=False)

    combined_log = pd.concat(cleaning_logs, ignore_index=True) if cleaning_logs else pd.DataFrame()
    combined_log.to_csv(REPORTS_DIR / "module2_cleaning_log.csv", index=False)
    summary_df = pd.DataFrame(summaries)
    missing_df = pd.DataFrame(missing_rows)
    stamp = datetime.date.today().isoformat()

    # Feature dictionary and coverage check.
    documented = " ".join(feature[1] for feature in FEATURES)
    undocumented = [
        column for column in all_features.columns
        if not re.search(r"(^|[ ,/])" + re.escape(column) + r"($|[ ,/])", documented)
    ]
    feature_dictionary = pd.DataFrame(
        FEATURES,
        columns=["table", "feature", "data type", "numeric / categorical", "direct / derived", "source file(s)", "meaning and calculation"],
    )
    text = [
        f"# Module 2 - Feature dictionary\n\n_Generated {stamp}._ `direct` = a field copied from the GTFS files; `derived` = calculated by us. "
        "IDs (route_id, trip_id, stop_id) are identifiers, never numeric measurements.\n",
        "**Time periods (clearly defined rules):** "
        + "; ".join(f"{key} {value}" for key, value in m2.PERIOD_RULES.items())
        + ". GTFS times can exceed 24:00:00 (trip runs past midnight); they are converted to seconds first and the clock hour is `(seconds // 3600) % 24`.\n",
    ]
    for table_name in ["route_features", "route_hour_features", "trip_features", "stop_usage"]:
        text += [f"\n## {table_name}.csv\n", md_table(feature_dictionary[feature_dictionary.table == table_name].drop(columns="table"))]
    text += ["\n**Undocumented columns (should be empty):** " + (", ".join(undocumented) or "none") + "\n"]
    (REPORTS_DIR / "module2_feature_dictionary.md").write_text("\n".join(text), encoding="utf-8")

    # Data-quality report.
    changed = combined_log[combined_log.rows_changed > 0].rename(columns={"rows_changed": "rows_affected"}) if not combined_log.empty else pd.DataFrame()
    cleaning_columns = ["city", "table", "step", "action", "rows_affected", "reason"]
    cleaning_table = md_table(changed[cleaning_columns], floatfmt="{:,.0f}") if not changed.empty else "_none_\n"
    if missing_df.empty:
        missing_table = "_none_\n"
    else:
        missing_table = md_table(missing_df)
    quality_text = [
        f"# Module 2 - Data quality report\n\n_Generated {stamp}._ Raw files are untouched (`data/raw/`); cleaned tables are rebuilt in memory and the features saved to `data/processed/`. "
        "Each action below lists how many rows it affected and why. Missing values are **not** replaced by zero.\n",
        "## Cleaning actions (only steps that affected at least one row; full log incl. before/after counts: `reports/module2_cleaning_log.csv`)\n\n"
        "`removed` = rows dropped (reason given); `expanded` = rows added; `filled` = a missing value copied from the other time of the same stop visit; `flagged` = kept and marked; `derived` = label created.\n",
        cleaning_table,
        "\n## Missing values in the route-level feature table (and why)\n",
        missing_table,
        "**Reading the table:** `median_headway_min` is missing when a route has fewer than 2 distinct departure times (headway undefined); `length_km_shape` when the feed has no shapes.txt or "
        "the trip has no shape_id (length then comes from stop coordinates, see `length_method`); `n_directions` when direction_id is absent; `weekend_to_weekday_ratio` when the route has no weekday trips; "
        "`trips_<day>` columns are absent when the feed has no calendar.txt. These are *unknown or undefined*, not zero.\n",
        "\n## Other checks per city\n",
        md_table(summary_df[["city", "duplicate_route_ids", "speed_flagged", "backwards_trip_routes"]]),
        "\n`speed_flagged` = routes with scheduled average speed > 80 or < 3 km/h; `backwards_trip_routes` = routes with a trip whose arrival times go backwards. "
        "These rows are **kept and flagged**; whether each is an error, a valid unusual case or a source limitation is examined in Module 3 (EDA).\n",
    ]
    (REPORTS_DIR / "module2_data_quality_report.md").write_text("\n".join(quality_text), encoding="utf-8")

    # Assumptions and limitations.
    length_method = all_features.groupby("city").length_method.value_counts(normalize=True).unstack(fill_value=0).round(3)
    length_method.insert(0, "city", length_method.index)
    assumptions = [
        f"# Module 2 - Assumptions and limitations\n\n_Generated {stamp}._\n",
        "## What the features are - and are not\n",
        "* All features come from **scheduled** GTFS data. `n_trips`, `trips_per_active_hour`, `median_headway_min` and `scheduled_stop_visits` describe the planned service. "
        "They are **not passenger counts, occupancy or demand**, and no ridership is estimated anywhere in this module.",
        "* A route with few scheduled trips is not automatically inefficient, and a route with many is not automatically overcrowded.",
        "\n## Assumptions and decisions\n",
        "* **Bus scope:** routes whose route_type is not a bus code (3, 700-799, 200-299, 11) are excluded from the cleaned tables (visible in the cleaning report); they stay in the raw files.",
        "* **Distinct trips:** `n_trips` counts distinct `trip_id`. Feeds with several service patterns (e.g. seasonal or holiday schedules) are counted together, so `n_trips` can exceed the trips run on one actual day; `trips_monday..trips_sunday` give the per-weekday view from calendar.txt.",
        "* **Frequency-based feeds** (Kochi) are expanded into explicit trips; each expanded trip is a *scheduled* departure derived from the published headway.",
        "* **Time periods** use the fixed rules in the feature dictionary and are based on the trip's first departure.",
        "* **Route length** uses `shapes.txt` when present and plausible (0.5x-3x of the stop-based length); otherwise the straight-line sum between consecutive stops of the longest trip. Straight-line length is shorter than the road distance. Shares by city:\n",
        md_table(length_method.reset_index(drop=True), floatfmt="{:.1%}"),
        "* **Overlap** is based on shared stops (Jaccard similarity) and excludes routes with the same name and opposite-direction twins. Shared stops do not prove that two routes are redundant.",
        "\n## Limitations\n",
        "* **No passenger data** in any collected feed. Overcrowding / underutilisation cannot be concluded from schedules alone.",
        "* **Weekday vs weekend:** computed from calendar.txt only. `calendar_dates.txt` exceptions (holidays) are not applied. Cities whose services all run every day show a ratio of exactly 1.0 - that is what the schedule says, not a computation artefact: "
        + ", ".join(summary_df[summary_df.weekend_ratio_all_1 == True].city.tolist() or ["none"]) + ".",
        "* **Expired schedules:** Delhi and Kochi calendars may be historical; inspect the Module 1 report's service dates before treating these as current timetables.",
        "* **Community-compiled feeds** may have been generated from public timetables or estimates by their maintainers; timing quality is unverified. Identical consecutive arrival times seen in Module 1 suggest interpolated times in some feeds.",
        "* **Stop usage** = scheduled calls per stop, not boardings.",
        "* Lepton Software / Datarade data could not be obtained (paid); this workflow analyses only the feeds successfully downloaded.",
        "\n## Timing plausibility check (what the schedules themselves look like)\n",
        md_table(summary_df[["city", "median_trip_min", "share_trips_over_8h", "speed_p10_kmh", "speed_p90_kmh"]]),
        "Scheduled speed = estimated route length / median scheduled trip duration.\n",
    ]
    for row in summary_df.itertuples():
        if row.share_trips_over_8h > 0.2:
            assumptions.append(
                f"* **{row.city}:** {row.share_trips_over_8h:.0%} of trips last more than 8 hours (median {row.median_trip_min:.0f} min) and the typical scheduled speed is implausibly low. "
                "The feed's 'trips' may therefore represent whole vehicle duties (many runs chained under one trip_id), so trip counts and headways may not be comparable with cities whose trips are single runs. To be confirmed with the publisher."
            )
        if (row.speed_p90_kmh - row.speed_p10_kmh) < 3:
            assumptions.append(
                f"* **{row.city}:** scheduled speed is almost identical for every route (10th-90th percentile: {row.speed_p10_kmh}-{row.speed_p90_kmh} km/h), "
                "which suggests that stop times may have been generated with a near-constant speed rather than taken from operational measurements (to be verified with the publisher)."
            )
    (REPORTS_DIR / "module2_assumptions_limitations.md").write_text("\n".join(assumptions), encoding="utf-8")

    # Route profile summary.
    profile_text = [
        f"# Module 2 - Route profile summary\n\n_Generated {stamp}._ Full route profiles: `data/processed/<city>/route_features.csv` "
        "(all successfully processed cities combined: `data/processed/all_cities_route_features.csv`).\n",
        "## Overview per city\n",
        md_table(summary_df.drop(columns=["duplicate_route_ids", "speed_flagged", "backwards_trip_routes", "weekend_ratio_all_1"])),
        "\n## Example route profiles (the route with the median number of trips in each city)\n",
    ]
    show_columns = [
        "route_id", "route_name", "n_trips", "n_unique_stops", "length_km", "length_method", "service_span_h",
        "trips_per_active_hour", "median_headway_min", "trips_morning", "trips_afternoon", "trips_evening",
        "trips_night", "max_stop_overlap",
    ]
    examples = []
    for city in cities:
        city_features = all_features[all_features.city == city]
        if city_features.empty:
            continue
        available_columns = [column for column in ["city"] + show_columns if column in city_features.columns]
        median_index = (city_features.n_trips - city_features.n_trips.median()).abs().idxmin()
        examples.append(city_features.loc[median_index, available_columns])
    profile_text.append(md_table(pd.DataFrame(examples)))
    (REPORTS_DIR / "module2_route_profile_summary.md").write_text("\n".join(profile_text), encoding="utf-8")

    print("\nModule 2 reports written to:", REPORTS_DIR)
    print("Undocumented columns:", ", ".join(undocumented) if undocumented else "none")


def main(requested_cities: list[str]) -> int:
    """Process requested cities, or all raw city folders containing original GTFS inputs."""
    if not RAW_DIR.is_dir():
        print(f"ERROR: Raw-data folder not found: {RAW_DIR}")
        return 1

    city_folders = {
        folder.name.lower(): folder
        for folder in RAW_DIR.iterdir()
        if folder.is_dir() and folder.name.lower() not in SKIP_DIRS
    }
    if requested_cities:
        city_names = [name.strip().lower() for name in requested_cities if name.strip()]
    else:
        city_names = sorted(city_folders)

    if not city_names:
        print(f"No city folders found in {RAW_DIR}")
        return 1

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    route_features_all = []
    cleaning_logs = []
    missing_rows = []
    summaries = []
    successful_cities = []
    failed_cities = []

    for city in city_names:
        city_folder = city_folders.get(city)
        if city_folder is None:
            print(f"[{city}] SKIPPED: city folder not found in {RAW_DIR}")
            failed_cities.append(city)
            continue

        print(f"[{city}] processing...", flush=True)
        try:
            outputs, cleaning_log, _has_shapes = process_city(city)
        except Exception as exc:
            print(f"[{city}] FAILED: {type(exc).__name__}: {exc}", flush=True)
            failed_cities.append(city)
            continue

        route_features = outputs["route_features"]
        trip_features = outputs["trip_features"]
        stop_usage = outputs["stop_usage"]
        route_features_all.append(route_features)
        cleaning_logs.append(cleaning_log)
        successful_cities.append(city)

        missing = route_features.isna().sum()
        for feature, count in missing[missing > 0].items():
            missing_rows.append({
                "city": city,
                "feature": feature,
                "missing": int(count),
                "pct": round(100 * count / len(route_features), 1) if len(route_features) else 0.0,
            })

        summaries.append({
            "city": city,
            "routes": len(route_features),
            "trips": len(trip_features),
            "stops": len(stop_usage),
            "median_trips_per_route": route_features.n_trips.median(),
            "median_stops_per_route": route_features.n_unique_stops.median(),
            "median_length_km": round(route_features.length_km.median(), 1),
            "length_from_shapes": f"{(route_features.length_method == 'shapes.txt').mean():.0%}" if len(route_features) else "n/a",
            "share_trips_over_8h": round(float((trip_features.duration_min > 480).mean()), 3) if len(trip_features) else 0.0,
            "median_trip_min": round(float(trip_features.duration_min.median()), 1) if len(trip_features) else float("nan"),
            "speed_p10_kmh": round(float(route_features.avg_speed_kmh.quantile(.1)), 1),
            "speed_p90_kmh": round(float(route_features.avg_speed_kmh.quantile(.9)), 1),
            "duplicate_route_ids": int(route_features.route_id.duplicated().sum()),
            "speed_flagged": int(route_features.speed_implausible.sum()),
            "backwards_trip_routes": int(route_features.has_time_backwards_trip.sum()),
            "weekend_ratio_all_1": (
                bool(route_features.weekend_to_weekday_ratio.dropna().round(6).eq(1).all())
                if "weekend_to_weekday_ratio" in route_features.columns else None
            ),
        })
        print(f"[{city}] done: {len(route_features):,} routes, {len(trip_features):,} trips", flush=True)

    if not route_features_all:
        print("\nNo cities were processed. Check that data/raw/<city>/ contains original GTFS files:")
        print(", ".join(sorted(REQUIRED_GTFS_FILES)))
        print("Folders containing only generated CSV files are not valid Module 2 inputs.")
        return 1

    write_reports(route_features_all, cleaning_logs, summaries, missing_rows, successful_cities)

    print("\nModule 2 processing summary:")
    print("Processed:", ", ".join(successful_cities))
    if failed_cities:
        print("Skipped/failed:", ", ".join(failed_cities))
    print("Feature output:", PROCESSED_DIR)
    print("Reports:", REPORTS_DIR)
    return 0 if not failed_cities else 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
