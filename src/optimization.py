"""Evidence-based investigation and what-if simulation helpers for RouteRanker Module 6.

All quantities refer to scheduled GTFS service. These are investigation candidates
and scenario calculations, not verified operational recommendations.
"""
from __future__ import annotations

import math
import numpy as np
import pandas as pd

MERGE_JACCARD = 0.80
MERGE_LOW_Q = 0.25
MERGE_LEN_RATIO = 1.50
SPLIT_MIN_KM = 40.0
SPLIT_LEN_Q = 0.90
SPLIT_MIN_STOPS = 30
FREQ_MIN_TRIPS = 6
FREQ_NEED = 2
FREQ_HEADWAY_STANDARD = 30

SIMCOLS = [
    "city", "route_id", "route_name", "n_trips",
    "n_unique_stops", "length_km", "peak_hour_trips",
]


def _as_num(series, default=np.nan):
    return pd.to_numeric(series, errors="coerce").fillna(default)


def _key(city, route_id):
    return str(city).strip().lower(), str(route_id).strip()


def evidence_flags(routes: pd.DataFrame, sparse_clusters) -> tuple[pd.DataFrame, list[str]]:
    """Add four independent schedule/geography evidence flags.

    The trip-vs-length flag compares scheduled trips per km within city and
    approximate route-length quartiles. It is a screening signal, not proof.
    """
    d = routes.copy().reset_index(drop=True)
    required = {"city", "route_id", "n_trips", "n_unique_stops", "length_km"}
    missing = sorted(required - set(d.columns))
    if missing:
        raise ValueError(f"Evidence analysis is missing required columns: {missing}")

    d["city"] = d["city"].astype(str).str.strip().str.lower()
    d["route_id"] = d["route_id"].astype(str).str.strip()
    d["n_trips"] = _as_num(d["n_trips"], 0)
    d["n_unique_stops"] = _as_num(d["n_unique_stops"], 0)
    d["length_km"] = _as_num(d["length_km"], np.nan)

    flags = [
        "ev_dbscan_noise",
        "ev_sparse_cluster",
        "ev_high_stop_overlap",
        "ev_low_trips_for_length",
    ]

    d["ev_dbscan_noise"] = _as_num(d.get("dbscan_label", pd.Series(-99, index=d.index)), -99).eq(-1)
    d["ev_sparse_cluster"] = _as_num(
        d.get("kmeans_cluster", pd.Series(-99, index=d.index)), -99
    ).isin([int(x) for x in sparse_clusters])

    overlap = _as_num(d.get("max_stop_overlap", pd.Series(0, index=d.index)), 0)
    d["ev_high_stop_overlap"] = overlap >= MERGE_JACCARD

    d["ev_low_trips_for_length"] = False
    for city, city_idx in d.groupby("city").groups.items():
        city_rows = d.loc[city_idx].copy()
        valid = city_rows["length_km"].gt(0) & city_rows["n_trips"].ge(0)
        city_rows = city_rows.loc[valid]
        if len(city_rows) < 8:
            continue
        # Compare trips/km inside route-length quartiles to avoid comparing
        # a short feeder with a much longer cross-city service.
        ranks = city_rows["length_km"].rank(method="first")
        bins = min(4, max(1, len(city_rows) // 8))
        length_groups = pd.qcut(ranks, q=bins, labels=False, duplicates="drop")
        for _, group in city_rows.assign(_length_band=length_groups).groupby("_length_band"):
            if len(group) < 4:
                continue
            rate = group["n_trips"] / group["length_km"].clip(lower=0.5)
            threshold = rate.quantile(0.25)
            low_idx = group.index[rate <= threshold]
            d.loc[low_idx, "ev_low_trips_for_length"] = True

    d["n_evidence"] = d[flags].sum(axis=1).astype(int)

    speed_bad = pd.Series(False, index=d.index)
    if "speed_implausible" in d:
        speed_bad |= d["speed_implausible"].fillna(False).astype(bool)
    if "speed_invalid" in d:
        speed_bad |= _as_num(d["speed_invalid"], 0).eq(1)
    if "avg_speed_kmh" in d:
        speed = _as_num(d["avg_speed_kmh"])
        speed_bad |= speed.notna() & (~speed.between(3, 80))
    d["data_check_first"] = speed_bad
    return d, flags


def _empty_merge() -> pd.DataFrame:
    return pd.DataFrame(columns=[
        "city", "absorbed_route", "target_route", "absorbed_route_id", "target_route_id",
        "stop_overlap_jaccard", "trips_absorbed", "trips_target",
        "length_absorbed_km", "length_target_km", "shared_stop_share_absorbed",
        "unshared_length_km",
    ])


def merge_candidates(routes: pd.DataFrame) -> pd.DataFrame:
    """Identify conservative pair candidates using shared stops and low service."""
    required = {
        "city", "route_id", "route_name", "overlap_partner", "overlap_partner_name",
        "n_trips", "length_km", "max_stop_overlap",
    }
    if not required.issubset(routes.columns):
        return _empty_merge()

    d = routes.copy()
    d["city"] = d["city"].astype(str).str.strip().str.lower()
    d["route_id"] = d["route_id"].astype(str).str.strip()
    d["n_trips"] = _as_num(d["n_trips"], 0)
    d["length_km"] = _as_num(d["length_km"])
    d["max_stop_overlap"] = _as_num(d["max_stop_overlap"], 0)
    d["_partner_id"] = d["overlap_partner"].astype("string").str.strip()
    d["_name"] = d["route_name"].fillna("").astype(str).str.strip()
    d["_partner_name"] = d["overlap_partner_name"].fillna("").astype(str).str.strip()

    # Use a mapping of rows keyed by city and route ID.
    by_key = {}
    for _, row in d.iterrows():
        by_key[_key(row["city"], row["route_id"])] = row

    city_q = d.groupby("city")["n_trips"].quantile(MERGE_LOW_Q).to_dict()
    provisional = []
    seen_pairs = set()
    for _, row in d.iterrows():
        city, rid = _key(row["city"], row["route_id"])
        partner_id = str(row["_partner_id"])
        if partner_id in ("<NA>", "nan", "", "None"):
            continue
        partner = by_key.get((city, partner_id))
        if partner is None or partner_id == rid:
            continue
        partner_name = str(partner["route_name"]).strip()
        route_name = str(row["route_name"]).strip()
        if not route_name or not partner_name or route_name.casefold() == partner_name.casefold():
            continue
        if float(row["max_stop_overlap"]) < MERGE_JACCARD:
            continue
        if float(row["n_trips"]) > float(city_q.get(city, -np.inf)):
            continue
        len_a = float(row["length_km"]) if pd.notna(row["length_km"]) else np.nan
        len_b = float(partner["length_km"]) if pd.notna(partner["length_km"]) else np.nan
        if not (np.isfinite(len_a) and np.isfinite(len_b) and len_a > 0 and len_b > 0):
            continue
        ratio = max(len_a, len_b) / min(len_a, len_b)
        if ratio > MERGE_LEN_RATIO:
            continue

        pair = tuple(sorted((rid, partner_id)))
        if pair in seen_pairs:
            continue
        seen_pairs.add(pair)

        # The current route is the lightly scheduled route (absorbed).
        share = row.get("overlap_share_of_route", np.nan)
        if not np.isfinite(pd.to_numeric(pd.Series([share]), errors="coerce").iloc[0]):
            share = float(row["max_stop_overlap"])
        share = float(np.clip(float(share), 0, 1))
        unshared_length = max(0.0, len_a * (1.0 - share))
        provisional.append({
            "city": city,
            "absorbed_route": route_name,
            "target_route": partner_name,
            "absorbed_route_id": rid,
            "target_route_id": partner_id,
            "stop_overlap_jaccard": float(row["max_stop_overlap"]),
            "trips_absorbed": int(row["n_trips"]),
            "trips_target": int(partner["n_trips"]),
            "length_absorbed_km": len_a,
            "length_target_km": len_b,
            "shared_stop_share_absorbed": share,
            "unshared_length_km": unshared_length,
        })

    if not provisional:
        return _empty_merge()
    result = pd.DataFrame(provisional).sort_values(
        ["trips_absorbed", "stop_overlap_jaccard"],
        ascending=[True, False],
    )
    # A route may participate in at most one proposed merge.
    used = set()
    chosen = []
    for _, row in result.iterrows():
        a = _key(row["city"], row["absorbed_route_id"])
        b = _key(row["city"], row["target_route_id"])
        if a in used or b in used:
            continue
        chosen.append(row)
        used.add(a)
        used.add(b)
    return pd.DataFrame(chosen).reset_index(drop=True) if chosen else _empty_merge()


def split_candidates(routes: pd.DataFrame) -> pd.DataFrame:
    """Flag long, many-stop routes with a plausible scheduled speed."""
    cols = ["city", "route", "route_id", "length_km", "length_method", "stops", "trips"]
    required = {"city", "route_id", "route_name", "length_km", "n_unique_stops", "n_trips"}
    if not required.issubset(routes.columns):
        return pd.DataFrame(columns=cols)
    d = routes.copy()
    d["length_km"] = _as_num(d["length_km"])
    d["n_unique_stops"] = _as_num(d["n_unique_stops"], 0)
    d["n_trips"] = _as_num(d["n_trips"], 0)
    valid_speed = ~d.get("speed_implausible", pd.Series(False, index=d.index)).fillna(False).astype(bool)
    if "speed_invalid" in d:
        valid_speed &= ~_as_num(d["speed_invalid"], 0).eq(1)
    if "avg_speed_kmh" in d:
        speed = _as_num(d["avg_speed_kmh"])
        valid_speed &= speed.between(3, 80)
    thresholds = d.groupby("city")["length_km"].quantile(SPLIT_LEN_Q)
    d["_city_q90"] = d["city"].map(thresholds)
    keep = (
        d["length_km"].ge(SPLIT_MIN_KM)
        & d["length_km"].ge(d["_city_q90"])
        & d["n_unique_stops"].ge(SPLIT_MIN_STOPS)
        & valid_speed
    )
    selected = d.loc[keep]
    if selected.empty:
        return pd.DataFrame(columns=cols)
    result = pd.DataFrame({
        "city": selected["city"].astype(str),
        "route": selected["route_name"].astype(str),
        "route_id": selected["route_id"].astype(str),
        "length_km": selected["length_km"].astype(float),
        "length_method": selected.get("length_method", pd.Series("unknown", index=selected.index)).astype(str),
        "stops": selected["n_unique_stops"].astype(int),
        "trips": selected["n_trips"].astype(int),
    })
    return result.sort_values(["city", "length_km"], ascending=[True, False]).reset_index(drop=True)


def frequency_candidates(routes: pd.DataFrame) -> pd.DataFrame:
    """Identify routes that fail an explicit, assumed peak-hour service standard."""
    cols = [
        "city", "route_id", "route_name", "peak_hour", "departures_in_peak_hour",
        "trips", "trips_to_add",
    ]
    required = {"city", "route_id", "n_trips", "peak_hour", "peak_hour_trips"}
    if not required.issubset(routes.columns):
        return pd.DataFrame(columns=cols)
    d = routes.copy()
    d["n_trips"] = _as_num(d["n_trips"], 0)
    d["peak_hour_trips"] = _as_num(d["peak_hour_trips"], 0)
    d["peak_hour"] = _as_num(d["peak_hour"], -1).astype(int)
    keep = d["n_trips"].ge(FREQ_MIN_TRIPS) & d["peak_hour_trips"].lt(FREQ_NEED)
    s = d.loc[keep]
    if s.empty:
        return pd.DataFrame(columns=cols)
    return pd.DataFrame({
        "city": s["city"].astype(str),
        "route_id": s["route_id"].astype(str),
        "route_name": s["route_name"].astype(str) if "route_name" in s else s["route_id"].astype(str),
        "peak_hour": s["peak_hour"].astype(int),
        "departures_in_peak_hour": s["peak_hour_trips"].astype(int),
        "trips": s["n_trips"].astype(int),
        "trips_to_add": (FREQ_NEED - s["peak_hour_trips"]).clip(lower=0).astype(int),
    }).reset_index(drop=True)


def _base_sim(routes: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in SIMCOLS if c not in routes.columns]
    if missing:
        raise ValueError(f"Simulation input is missing columns: {missing}")
    base = routes[SIMCOLS].copy().reset_index(drop=True)
    base["city"] = base["city"].astype(str).str.strip().str.lower()
    base["route_id"] = base["route_id"].astype(str)
    base["n_trips"] = _as_num(base["n_trips"], 0).astype(float)
    base["n_unique_stops"] = _as_num(base["n_unique_stops"], 0).astype(float)
    base["length_km"] = _as_num(base["length_km"], 0).astype(float)
    base["peak_hour_trips"] = _as_num(base["peak_hour_trips"], 0).astype(float)
    return base


def simulate(routes: pd.DataFrame, merges: pd.DataFrame, splits: pd.DataFrame,
             frequencies: pd.DataFrame, mode: str) -> pd.DataFrame:
    """Return a changed copy for one scenario; never changes the source table."""
    if mode not in {"merge", "split", "frequency", "combined"}:
        raise ValueError("mode must be merge, split, frequency, or combined")
    current = _base_sim(routes)
    changed = current.copy()
    used = set()

    def route_key(city, rid):
        return _key(city, rid)

    def apply_merges(frame):
        nonlocal used
        if merges.empty:
            return frame
        result = frame.copy()
        for _, m in merges.iterrows():
            absorbed = route_key(m["city"], m["absorbed_route_id"])
            target = route_key(m["city"], m["target_route_id"])
            if mode == "combined" and (absorbed in used or target in used):
                continue
            mask_a = (result["city"] == absorbed[0]) & (result["route_id"] == absorbed[1])
            mask_t = (result["city"] == target[0]) & (result["route_id"] == target[1])
            if not mask_a.any() or not mask_t.any():
                continue
            target_idx = result.index[mask_t][0]
            absorbed_idx = result.index[mask_a][0]

            # Preserve all scheduled trips from the absorbed route
            result.loc[target_idx, "n_trips"] += float(
                result.loc[absorbed_idx, "n_trips"]
            )

            result.loc[target_idx, "length_km"] += float(m["unshared_length_km"])
            result.loc[target_idx, "n_unique_stops"] += max(
                0.0, float(result.loc[mask_a, "n_unique_stops"].iloc[0])
                * (1.0 - float(m["shared_stop_share_absorbed"]))
            )
            result = result.loc[~mask_a].copy()
            used.add(absorbed); used.add(target)
        return result.reset_index(drop=True)

    def apply_splits(frame):
        nonlocal used
        if splits.empty:
            return frame
        result = frame.copy()
        additions = []
        drop_idx = []
        for _, s in splits.iterrows():
            key = route_key(s["city"], s["route_id"])
            if mode == "combined" and key in used:
                continue
            match = (result["city"] == key[0]) & (result["route_id"] == key[1])
            if not match.any():
                continue
            idx = result.index[match][0]
            row = result.loc[idx].copy()
            half_len = float(row["length_km"]) / 2.0
            stops = max(2.0, float(row["n_unique_stops"]))
            half_stops = max(2.0, math.ceil(stops / 2.0))
            for suffix in ("A", "B"):
                part = row.copy()
                part["route_id"] = f"{key[1]}_{suffix}"
                part["route_name"] = f"{row['route_name']} - part {suffix}"
                part["length_km"] = half_len
                part["n_unique_stops"] = half_stops
                additions.append(part)
            drop_idx.append(idx)
            used.add(key)
        if drop_idx:
            result = result.drop(index=drop_idx)
        if additions:
            result = pd.concat([result, pd.DataFrame(additions)], ignore_index=True)
        return result.reset_index(drop=True)

    def apply_frequency(frame):
        result = frame.copy()
        if frequencies.empty:
            return result
        for _, f in frequencies.iterrows():
            key = route_key(f["city"], f["route_id"])
            if mode == "combined" and key in used:
                continue
            match = (result["city"] == key[0]) & (result["route_id"] == key[1])
            if not match.any():
                continue
            idx = result.index[match][0]
            result.loc[idx, "n_trips"] += int(f["trips_to_add"])
            result.loc[idx, "peak_hour_trips"] = FREQ_NEED
            used.add(key)
        return result.reset_index(drop=True)

    if mode in {"merge", "combined"}:
        changed = apply_merges(changed)
    if mode in {"split", "combined"}:
        changed = apply_splits(changed)
    if mode in {"frequency", "combined"}:
        changed = apply_frequency(changed)
    return changed.reset_index(drop=True)


def metrics(network: pd.DataFrame) -> dict:
    """Calculate comparable schedule/network summary metrics for a scenario."""
    if network.empty:
        return {
            "routes": 0, "scheduled_trips": 0, "est_route_distance_km": 0.0,
            "avg_route_length_km": 0.0, "scheduled_trip_km": 0.0,
            "avg_trips_per_route": 0.0, "routes_over_40km": 0,
            "routes_with_under_2_departures_in_peak_hour": 0,
        }
    trips = _as_num(network["n_trips"], 0)
    lengths = _as_num(network["length_km"], 0)
    peak = _as_num(network["peak_hour_trips"], 0)
    return {
        "routes": int(len(network)),
        "scheduled_trips": int(trips.sum()),
        "est_route_distance_km": float(lengths.sum()),
        "avg_route_length_km": float(lengths.mean()),
        "scheduled_trip_km": float((trips * lengths).sum()),
        "avg_trips_per_route": float(trips.mean()),
        "routes_over_40km": int(lengths.gt(40).sum()),
        "routes_with_under_2_departures_in_peak_hour": int((trips.ge(FREQ_MIN_TRIPS) & peak.lt(FREQ_NEED)).sum()),
    }
