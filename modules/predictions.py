"""Honest availability checks for supervised Module 5 classifiers."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from modules.data_loader import module6_root


CLASSIFIERS = {
    "Random Forest": ("random_forest.joblib", "random_forest.pkl", "rf_model.joblib"),
    "XGBoost": ("xgboost.joblib", "xgboost_model.joblib", "xgb_model.joblib"),
}


@st.cache_resource(show_spinner=False)
def inspect_classifier_artifacts(root_string: str) -> dict[str, dict[str, object]]:
    """Detect existing models without attempting to train or fabricate labels."""
    root = Path(root_string)
    model_dir = root / "models"
    found: dict[str, dict[str, object]] = {}
    for name, filenames in CLASSIFIERS.items():
        path = next((model_dir / filename for filename in filenames if (model_dir / filename).is_file()), None)
        found[name] = {"path": path, "available": path is not None, "status": "MODEL_NOT_FOUND" if path is None else "MODEL_FOUND"}
    return found


def classifier_status(root: Path, saved_status: pd.DataFrame) -> pd.DataFrame:
    artifacts = inspect_classifier_artifacts(str(root))
    records: list[dict[str, str]] = []
    saved_by_name: dict[str, dict[str, object]] = {}
    if not saved_status.empty and "model" in saved_status:
        saved_by_name = {str(row["model"]): row.to_dict() for _, row in saved_status.iterrows()}
    for name, artifact in artifacts.items():
        saved = saved_by_name.get(name, {})
        status = str(saved.get("status", ""))
        note = str(saved.get("note", ""))
        if not artifact["available"]:
            status = status or "MODEL_NOT_FOUND"
            note = note or "No trained classifier artifact is present in models/."
        elif not status:
            status = "MODEL_FOUND_REQUIRES_VALIDATION"
            note = "A model file exists. Prediction is withheld until its saved feature order and label mapping can be verified."
        records.append({"model": name, "status": status, "artifact": str(artifact["path"] or ""), "note": note})
    return pd.DataFrame(records)


def prepared_features_for_route(prepared: pd.DataFrame, city: str, route_id: str) -> pd.DataFrame:
    if prepared.empty or not {"city", "route_id"}.issubset(prepared.columns):
        return pd.DataFrame()
    mask = prepared["city"].astype("string").str.casefold().eq(city.casefold())
    mask &= prepared["route_id"].astype("string").str.replace(r"\.0$", "", regex=True).eq(str(route_id))
    return prepared.loc[mask].copy()
