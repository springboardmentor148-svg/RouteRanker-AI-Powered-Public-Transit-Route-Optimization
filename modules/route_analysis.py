"""Route-level filtering and descriptive summaries from scheduled-service data."""
from __future__ import annotations

import pandas as pd


IDENTIFIERS = {"city", "route_id", "route_name", "route_type", "source_file", "split"}


def filter_routes(frame: pd.DataFrame, city: str | None = None, query: str = "") -> pd.DataFrame:
    """Return a view matching sidebar filters; never fill or alter source values."""
    if frame.empty:
        return frame.copy()
    result = frame
    if city and city.casefold() != "all cities" and "city" in result:
        result = result.loc[result["city"].astype("string").str.casefold().eq(city.casefold())]
    query = query.strip().casefold()
    if query:
        searchable = [column for column in ("route_id", "route_name", "route_type") if column in result]
        if searchable:
            mask = pd.Series(False, index=result.index)
            for column in searchable:
                mask |= result[column].astype("string").str.casefold().str.contains(query, regex=False, na=False)
            result = result.loc[mask]
    return result.copy()


def numeric_features(frame: pd.DataFrame) -> list[str]:
    return [
        name for name in frame.select_dtypes(include="number").columns
        if name not in IDENTIFIERS
    ]


def dataset_summary(frame: pd.DataFrame) -> dict[str, int]:
    if frame.empty:
        return {"routes": 0, "cities": 0, "records": 0, "features": 0}
    city_count = int(frame["city"].nunique(dropna=True)) if "city" in frame else 0
    route_count = int(frame[[c for c in ("city", "route_id") if c in frame]].drop_duplicates().shape[0]) if "route_id" in frame else len(frame)
    feature_count = len([column for column in numeric_features(frame) if column not in {"kmeans_cluster", "dbscan_cluster"}])
    return {"routes": route_count, "cities": city_count, "records": len(frame), "features": feature_count}


def route_detail(frame: pd.DataFrame, city: str, route_id: str) -> pd.Series | None:
    if frame.empty or not {"city", "route_id"}.issubset(frame.columns):
        return None
    mask = frame["city"].astype("string").str.casefold().eq(str(city).casefold())
    mask &= frame["route_id"].astype("string").str.replace(r"\.0$", "", regex=True).eq(str(route_id))
    rows = frame.loc[mask]
    return rows.iloc[0] if not rows.empty else None


def top_routes(frame: pd.DataFrame, metric: str, limit: int = 10, lowest: bool = False) -> pd.DataFrame:
    if frame.empty or metric not in frame:
        return pd.DataFrame()
    result = frame.copy()
    result[metric] = pd.to_numeric(result[metric], errors="coerce")
    result = result.dropna(subset=[metric]).sort_values(metric, ascending=lowest)
    cols = [column for column in ("city", "route_id", "route_name", metric) if column in result]
    return result[cols].head(max(1, int(limit)))


def missing_value_summary(frame: pd.DataFrame) -> pd.DataFrame:
    if frame.empty:
        return pd.DataFrame(columns=["column", "missing_rows", "missing_percent"])
    count = frame.isna().sum()
    count = count.loc[count.gt(0)]
    result = count.rename("missing_rows").rename_axis("column").reset_index()
    result["missing_percent"] = 100 * result["missing_rows"] / max(len(frame), 1)
    return result.sort_values("missing_percent", ascending=False)
