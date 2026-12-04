
from pathlib import Path

import pandas as pd
import streamlit as st


# ==================================================
# PROJECT ROOT DIRECTORY
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent


# ==================================================
# PROJECT DATA FILES
# ==================================================

DATA_FILES = {

    # Module 3 / Module 5 route features
    "route_features": (
        BASE_DIR
        / "reports"
        / "combined_route_features.csv"
    ),

    # Module 6 route predictions
    "predictions": (
        BASE_DIR
        / "outputs"
        / "module6"
        / "module6_inference_predictions.csv"
    ),

    # Module 6 route investigation
    "investigation": (
        BASE_DIR
        / "outputs"
        / "module6"
        / "module6_route_investigation.csv"
    ),

    # Module 3 optimization recommendations
    "recommendations": (
        BASE_DIR
        / "reports"
        / "milestone3_optimization_recommendations.csv"
    ),

    # Module 6 model inference summary
    "inference_summary": (
        BASE_DIR
        / "outputs"
        / "module6"
        / "module6_inference_summary.csv"
    ),

    # Module 6 city investigation summary
    "city_investigation_summary": (
        BASE_DIR
        / "outputs"
        / "module6"
        / "module6_city_investigation_summary.csv"
    )
}


# ==================================================
# LOAD CSV FILE
# ==================================================

@st.cache_data
def load_csv(file_path):

    """
    Load a CSV file and report missing files clearly.
    """

    path = Path(file_path)

    if not path.exists():

        return None

    try:

        return pd.read_csv(
            path,
            low_memory=False
        )

    except Exception as error:

        st.error(
            f"Could not load {path.name}: {error}"
        )

        return None


# ==================================================
# LOAD ALL PROJECT DATA
# ==================================================

def load_project_data():

    """
    Load all available RouteRanker datasets.
    """

    return {
        name: load_csv(path)
        for name, path in DATA_FILES.items()
    }


# ==================================================
# FILTER DATA BY CITY
# ==================================================

def filter_by_city(dataframe, selected_cities):

    """
    Filter a dataframe by city while preserving
    all records when no city filter is selected.
    """

    if dataframe is None or dataframe.empty:

        return dataframe

    if (
        not selected_cities
        or "city" not in dataframe.columns
    ):

        return dataframe

    return dataframe[
        dataframe["city"].astype(str).isin(
            [str(city) for city in selected_cities]
        )
    ].copy()


# ==================================================
# GET AVAILABLE CITIES
# ==================================================

def get_available_cities(dataframes):

    """
    Get the combined list of available cities
    from datasets containing a city column.
    """

    cities = set()

    for dataframe in dataframes.values():

        if (
            dataframe is not None
            and not dataframe.empty
            and "city" in dataframe.columns
        ):

            cities.update(
                dataframe["city"]
                .dropna()
                .astype(str)
                .unique()
            )

    return sorted(cities)
