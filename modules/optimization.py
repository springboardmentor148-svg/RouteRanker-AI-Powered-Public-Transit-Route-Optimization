"""Safe views and calculations over the actual Module 6 simulation outputs."""
from __future__ import annotations

import pandas as pd


SIMULATION_LABEL = "Simulated / Proposed"


def filter_candidates(frame: pd.DataFrame, city: str | None = None, action: str | None = None, query: str = "") -> pd.DataFrame:
    if frame.empty:
        return frame.copy()
    result = frame
    if city and city.casefold() != "all cities" and "city" in result:
        result = result.loc[result["city"].astype("string").str.casefold().eq(city.casefold())]
    if action and action.casefold() != "all actions" and "action_type" in result:
        result = result.loc[result["action_type"].astype("string").str.casefold().eq(action.casefold())]
    query = query.strip().casefold()
    if query:
        columns = [column for column in ("route_id", "route_name", "related_route_id", "related_route_name", "evidence", "proposal") if column in result]
        mask = pd.Series(False, index=result.index)
        for column in columns:
            mask |= result[column].astype("string").str.casefold().str.contains(query, regex=False, na=False)
        result = result.loc[mask]
    return result.copy()


def comparison_view(metrics: pd.DataFrame) -> pd.DataFrame:
    required = {"metric", "current_value", "simulated_value", "delta"}
    if metrics.empty or not required.issubset(metrics.columns):
        return pd.DataFrame()
    result = metrics.copy()
    for column in ("current_value", "simulated_value", "delta"):
        result[column] = pd.to_numeric(result[column], errors="coerce")
    result["delta_percent"] = result.apply(
        lambda row: (100 * row["delta"] / abs(row["current_value"]))
        if pd.notna(row["current_value"]) and row["current_value"] != 0 and pd.notna(row["delta"])
        else pd.NA,
        axis=1,
    )
    return result


def stop_coverage_note() -> str:
    return (
        "Unique network-wide stop coverage is not present in the Module 6 comparison output. "
        "The frequency-only scenario leaves route-stop links unchanged, but this is not a validation of coverage or service quality."
    )
