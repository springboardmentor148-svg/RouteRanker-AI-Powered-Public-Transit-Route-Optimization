"""Smoke and unit tests for the RouteRanker Module 7 dashboard."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

from config import SECTIONS, find_project_root
from modules.data_loader import load_dashboard_data, load_raw_routes
from modules.data_validation import read_uploaded_table, validate_route_frame
from modules.optimization import comparison_view
from modules.route_analysis import filter_routes


APP_ROOT = Path(__file__).resolve().parents[1]


def project_root() -> Path:
    return find_project_root(APP_ROOT)


def test_existing_project_data_and_saved_assignments_load():
    data = load_dashboard_data(project_root())
    assert not data.routes.empty, "Existing route feature CSVs should load."
    assert {"city", "route_id"}.issubset(data.routes.columns)
    assert len(data.network) == len(data.routes)
    assert "kmeans_cluster" in data.assignments.columns
    assert "dbscan_cluster" in data.assignments.columns
    assert len(data.model_metadata["model_index"]["feature_columns"]) == 29


def test_each_dashboard_section_renders():
    at = AppTest.from_file(str(APP_ROOT / "app.py"), default_timeout=90).run()
    assert not at.exception, "Initial app run failed: " + "\n".join(str(err) for err in at.exception)
    for section in SECTIONS:
        at.radio(key="rr_navigation").set_value(section).run()
        assert not at.exception, f"Section {section!r} failed: " + "\n".join(str(err) for err in at.exception)


def test_route_key_validation_accepts_unique_route_records():
    frame = pd.DataFrame({"city": ["Pune", "Delhi"], "route_id": ["A1", "D2"], "n_trips": [3, 7]})
    report = validate_route_frame(frame)
    assert report.valid
    assert report.row_count == 2


def test_route_key_validation_rejects_missing_columns_and_duplicates():
    missing = validate_route_frame(pd.DataFrame({"route_id": ["A1"]}))
    duplicate = validate_route_frame(pd.DataFrame({"city": ["Pune", "pune"], "route_id": ["A1", "A1"]}))
    assert not missing.valid and missing.missing_columns == ("city",)
    assert not duplicate.valid and duplicate.duplicate_route_keys == 2


def test_bad_upload_returns_validation_message():
    frame, report, error = read_uploaded_table("bad.csv", b"not,a,route,table\n1,2,3,4\n")
    assert frame is not None
    assert report is not None and not report.valid
    assert error is not None


def test_empty_route_filter_is_safe():
    frame = pd.DataFrame({"city": ["pune"], "route_id": ["A1"], "route_name": ["One"]})
    assert filter_routes(frame, city="Delhi").empty
    assert filter_routes(pd.DataFrame(), query="x").empty


def test_comparison_percentage_is_derived_from_saved_values():
    source = pd.DataFrame({"metric": ["trips"], "current_value": [100], "simulated_value": [125], "delta": [25]})
    result = comparison_view(source)
    assert result.loc[0, "delta_percent"] == 25


def test_missing_raw_input_returns_a_friendly_warning(tmp_path: Path):
    frame, warnings = load_raw_routes(str(tmp_path))
    assert frame.empty
    assert warnings and "route_features" in warnings[0].casefold()

