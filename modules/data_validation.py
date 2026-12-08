"""Schema validation for project datasets and optional dashboard uploads."""
from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO

import pandas as pd


@dataclass(frozen=True)
class ValidationReport:
    valid: bool
    row_count: int
    missing_columns: tuple[str, ...]
    blank_route_keys: int
    duplicate_route_keys: int
    note: str


ROUTE_KEY_COLUMNS = ("city", "route_id")


def validate_route_frame(frame: pd.DataFrame) -> ValidationReport:
    """Validate without silently dropping or filling any supplied values."""
    missing = tuple(column for column in ROUTE_KEY_COLUMNS if column not in frame.columns)
    if missing:
        return ValidationReport(
            False, len(frame), missing, 0, 0,
            "A route table must include city and route_id columns. No rows were changed.",
        )

    city = frame["city"].astype("string").str.strip()
    route_id = frame["route_id"].astype("string").str.strip()
    blank = city.isna() | route_id.isna() | city.eq("") | route_id.eq("")
    key_frame = pd.DataFrame({"city": city.str.casefold(), "route_id": route_id.str.replace(r"\.0$", "", regex=True)})
    duplicate = key_frame.duplicated(keep=False) & ~blank
    valid = not missing and int(blank.sum()) == 0 and int(duplicate.sum()) == 0
    note = "Schema is valid. Original values are preserved."
    if blank.any() or duplicate.any():
        note = "Route keys contain blank or duplicate values. Review the rows; the dashboard will not repair them automatically."
    return ValidationReport(valid, len(frame), missing, int(blank.sum()), int(duplicate.sum()), note)


def read_uploaded_table(name: str, content: bytes) -> tuple[pd.DataFrame | None, ValidationReport | None, str | None]:
    """Read CSV/XLSX upload and return a friendly error rather than crashing."""
    suffix = name.casefold().rsplit(".", 1)[-1] if "." in name else ""
    try:
        if suffix == "csv":
            frame = pd.read_csv(BytesIO(content), dtype={"city": "string", "route_id": "string"})
        elif suffix == "xlsx":
            frame = pd.read_excel(BytesIO(content), dtype={"city": "string", "route_id": "string"})
        else:
            return None, None, "Upload a CSV or Excel workbook (.xlsx). Legacy .xls files are not supported."
    except Exception as exc:  # pandas reports format-specific parser exceptions
        return None, None, f"The file could not be read: {exc}"

    report = validate_route_frame(frame)
    if not report.valid:
        return frame, report, report.note
    return frame, report, None
