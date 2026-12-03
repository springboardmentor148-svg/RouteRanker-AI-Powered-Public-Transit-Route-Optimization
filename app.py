from __future__ import annotations

from pathlib import Path
from typing import Iterable
import base64
import mimetypes

import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
FAVICON_PATH = ASSETS / "routeranker_favicon.png"
BUS_BACKGROUND_PATH = ASSETS / "routebus_background.jpg"


BUS_BG_DATA_URI = ""
if BUS_BACKGROUND_PATH.is_file():
    _bus_mime = mimetypes.guess_type(BUS_BACKGROUND_PATH.name)[0] or "image/jpeg"
    _bus_b64 = base64.b64encode(BUS_BACKGROUND_PATH.read_bytes()).decode("ascii")
    BUS_BG_DATA_URI = f"data:{_bus_mime};base64,{_bus_b64}"

st.set_page_config(
    page_title="RouteRanker | Transit Intelligence",
    page_icon=str(FAVICON_PATH) if FAVICON_PATH.is_file() else "🚌",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA = ROOT / "data"
PROCESSED = DATA / "processed"
INFERENCE = DATA / "inference"
SIMULATED = DATA / "simulated"
REPORTS = ROOT / "reports"
TABLES = REPORTS / "tables"
FIGURES = REPORTS / "figures"

CITIES = ["ahmedabad", "bengaluru", "chennai", "delhi", "hyderabad", "kochi", "pune"]
CITY_LABELS = {city: city.title() for city in CITIES}
SCENARIO_ORDER = [
    "current network", "merge only", "split only", "frequency standard only", "combined"
]

st.markdown(
    """
    <style>
      :root {
        --rr-navy: #101D35;
        --rr-blue: #176B87;
        --rr-teal: #19B6A4;
        --rr-light: #E8EEF5;
        --rr-white: #FFFFFF;
        --rr-border: rgba(232,238,245,.16);
        --rr-surface: #142A43;
      }

      html, body, .stApp {
        background: var(--rr-navy) !important;
        color: var(--rr-light) !important;
      }

      /* Shorter toolbar + smaller content padding remove the large top gap. */
      header[data-testid="stHeader"] {
        height: 2rem !important;
        background: rgba(16,29,53,.97) !important;
      }

      [data-testid="stAppViewBlockContainer"],
      .block-container,
      section.main > div.block-container {
        padding-top: .45rem !important;
        padding-bottom: 2.4rem !important;
        max-width: 1580px;
      }

      .rr-hero {
        box-sizing: border-box;
        position: relative;
        width: 100%;
        min-height: 248px;
        padding: 1.8rem 2rem 1.65rem;
        border-radius: 22px;
        margin: 0 0 1.05rem;
        border: 1px solid rgba(25,182,164,.43);
        box-shadow: 0 14px 34px rgba(0,0,0,.22);
        overflow: hidden;
        background-color: var(--rr-navy);
        background-image:
          linear-gradient(
            90deg,
            rgba(16,29,53,.98) 0%,
            rgba(16,29,53,.91) 30%,
            rgba(16,29,53,.68) 58%,
            rgba(16,29,53,.48) 100%
          ),
          url("__BUS_BG_DATA_URI__");
        background-position: center, right 48%;
        /* Wide, locally supplied bus banner fills the hero while keeping
           the left side dark enough for the title and supporting text. */
        background-size: cover, auto 165%;
        background-repeat: no-repeat;
      }

      .rr-hero-grid {
        display: grid;
        grid-template-columns: minmax(0,1fr) minmax(230px,.72fr);
        gap: 1.5rem;
        align-items: center;
        min-height: 210px;
        position: relative;
        z-index: 1;
      }

      .rr-hero-copy { min-width: 0; }

      .rr-eyebrow {
        display: block;
        font-size: .72rem;
        font-weight: 750;
        letter-spacing: .16em;
        text-transform: uppercase;
        line-height: 1.55;
        color: var(--rr-teal);
        margin: 0 0 .7rem;
      }

      .rr-hero h1 {
        font-size: clamp(2.15rem, 4vw, 3rem);
        font-weight: 790;
        letter-spacing: -.035em;
        color: var(--rr-white);
        margin: 0 0 .7rem;
        padding: .06rem 0 .12rem;
        line-height: 1.24;
        overflow: visible;
      }

      .rr-hero p {
        font-size: 1.02rem;
        line-height: 1.62;
        color: var(--rr-light);
        opacity: .96;
        margin: 0;
        max-width: 65ch;
      }

      .rr-hero-meta {
        margin-top: 1.05rem;
        font-size: .8rem;
        color: var(--rr-light);
        opacity: .78;
        line-height: 1.5;
      }

      .rr-hero-stats {
        display: grid;
        grid-template-columns: repeat(2,minmax(0,1fr));
        gap: .65rem;
      }

      .rr-hero-stat {
        padding: .9rem 1rem;
        border: 1px solid rgba(232,238,245,.25);
        border-radius: 14px;
        background: rgba(16,29,53,.82);
        backdrop-filter: blur(5px);
        min-width: 0;
        box-shadow: 0 8px 22px rgba(0,0,0,.14);
      }

      .rr-hero-stat strong {
        display: block;
        font-size: 1.55rem;
        line-height: 1.2;
        color: var(--rr-white);
        font-weight: 760;
      }

      .rr-hero-stat span {
        display: block;
        font-size: .75rem;
        color: var(--rr-light);
        opacity: .86;
        margin-top: .25rem;
        line-height: 1.35;
      }

      .rr-note {
        padding: .85rem 1.05rem;
        border-left: 3px solid var(--rr-teal);
        border-radius: 8px;
        background: rgba(23,107,135,.22);
        color: var(--rr-light);
        font-size: .9rem;
        line-height: 1.55;
        margin: .3rem 0 1rem;
      }

      div[data-testid="stMetric"] {
        border: 1px solid var(--rr-border);
        padding: .78rem .95rem;
        border-radius: 13px;
        background: rgba(23,107,135,.16);
      }

      div[data-testid="stMetricLabel"] { color: var(--rr-light); opacity: .83; }
      div[data-testid="stMetricValue"] { color: var(--rr-white); }

      section[data-testid="stSidebar"] {
        background: #0C172B;
        border-right: 1px solid rgba(25,182,164,.20);
      }

      section[data-testid="stSidebar"] .stCheckbox { padding: .08rem 0; }
      section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] { gap: .5rem; }
      .stCheckbox label p { color: var(--rr-light) !important; }

      .rr-sidebar-brand {
        display: flex;
        align-items: center;
        gap: .72rem;
        padding: .2rem .05rem 1.15rem;
        margin-bottom: .55rem;
      }

      .rr-sidebar-brand img {
        width: 42px;
        height: 42px;
        object-fit: contain;
        border-radius: 11px;
        flex: 0 0 auto;
      }

      .rr-sidebar-title {
        font-size: 1.22rem;
        font-weight: 760;
        color: var(--rr-white);
        line-height: 1.25;
      }

      .rr-sidebar-subtitle {
        font-size: .75rem;
        color: var(--rr-light);
        opacity: .7;
        margin-top: .18rem;
      }

      div[data-testid="stTabs"] button {
        font-weight: 650;
        color: var(--rr-light);
      }

      .stTabs [data-baseweb="tab-highlight"] {
        background-color: var(--rr-teal) !important;
      }

      .stTabs [data-baseweb="tab-border"] {
        background-color: rgba(232,238,245,.12) !important;
      }

      .stButton button, .stDownloadButton button {
        border-radius: 10px;
        border-color: rgba(25,182,164,.35);
      }

      .stButton button:hover, .stDownloadButton button:hover {
        border-color: var(--rr-teal);
        color: var(--rr-teal);
      }

      .rr-section { font-size: 1.1rem; font-weight: 650; margin: .2rem 0 .6rem 0; }
      .rr-muted { opacity: .72; font-size: .84rem; }

      @media (max-width: 850px) {
        .rr-hero { padding: 1.35rem 1.25rem; background-size: cover, auto 100%; }
        .rr-hero-grid { grid-template-columns: 1fr; gap: 1rem; }
        .rr-hero-stats { max-width: 440px; }
      }
    </style>
    """.replace("__BUS_BG_DATA_URI__", BUS_BG_DATA_URI),
    unsafe_allow_html=True,
)


# -----------------------------------------------------------------------------
# Data helpers
# -----------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def read_csv_safe(path_string: str, dtype: dict | None = None) -> pd.DataFrame:
    path = Path(path_string)
    if not path.is_file():
        return pd.DataFrame()
    try:
        return pd.read_csv(path, dtype=dtype, low_memory=False)
    except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError, OSError) as exc:
        st.warning(f"Could not read `{path.name}`: {exc}")
        return pd.DataFrame()


def normalise_keys(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    if "city" in out.columns:
        out["city"] = out["city"].astype("string").str.strip().str.lower()
    if "route_id" in out.columns:
        out["route_id"] = out["route_id"].astype("string").str.strip()
    return out


def load_route_features() -> tuple[pd.DataFrame, str]:
    dtype = {"city": "string", "route_id": "string", "route_name": "string"}
    master = read_csv_safe(str(PROCESSED / "all_cities_route_features.csv"), dtype)
    if not master.empty:
        return normalise_keys(master), "Module 2 combined route features"

    frames: list[pd.DataFrame] = []
    for city in CITIES:
        part = read_csv_safe(str(PROCESSED / city / "route_features.csv"), dtype)
        if not part.empty:
            if "city" not in part.columns:
                part["city"] = city
            frames.append(part)
    if frames:
        return normalise_keys(pd.concat(frames, ignore_index=True, sort=False)), f"{len(frames)} city route-feature files"
    return pd.DataFrame(), "No data found"


def load_table(name: str) -> pd.DataFrame:
    return normalise_keys(read_csv_safe(
        str(TABLES / name), dtype={"city": "string", "route_id": "string", "absorbed_route_id": "string", "target_route_id": "string"}
    ))


def numeric(df: pd.DataFrame, col: str) -> pd.Series:
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce")


def available_numeric_columns(df: pd.DataFrame) -> list[str]:
    cols = []
    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]) and numeric(df, col).notna().any():
            cols.append(col)
    return cols


def city_label(city: str) -> str:
    return CITY_LABELS.get(str(city).lower(), str(city).title())


def set_city_checks(cities: list[str], selected: bool) -> None:
    """Update all city checkbox states before their widgets are rendered."""
    for city in cities:
        st.session_state[f"rr_city_{city}"] = selected


def filter_cities(df: pd.DataFrame, cities: list[str]) -> pd.DataFrame:
    if df.empty or "city" not in df.columns:
        return df.copy()
    return df[df["city"].astype(str).str.lower().isin(cities)].copy()


def fmt_num(value, decimals: int = 0) -> str:
    try:
        if pd.isna(value):
            return "—"
        return f"{float(value):,.{decimals}f}"
    except (TypeError, ValueError):
        return "—"


def pretty_column(col: str) -> str:
    labels = {
        "n_trips": "Scheduled trips", "n_unique_stops": "Distinct stops", "length_km": "Estimated route length (km)",
        "median_headway_min": "Median scheduled headway (min)", "peak_hour_trips": "Departures in busiest hour",
        "avg_speed_kmh": "Estimated scheduled speed (km/h)", "service_span_h": "Service span (hours)",
        "trips_per_active_hour": "Trips per active hour", "max_stop_overlap": "Maximum stop overlap",
        "share_morning": "Morning trip share", "share_afternoon": "Afternoon trip share", "share_evening": "Evening trip share",
        "routes": "Route records", "scheduled_trips": "Scheduled trips", "est_route_distance_km": "Estimated route distance (km)",
        "scheduled_trip_km": "Schedule-based trip-km proxy", "avg_route_length_km": "Average route length (km)",
        "avg_trips_per_route": "Average route-trip assignments per route", "routes_over_40km": "Route records over 40 km",
    }
    return labels.get(col, col.replace("_", " ").title())


def style_fig(fig, height: int = 350):
    fig.update_layout(
        template="plotly_dark", height=height,
        margin=dict(l=12, r=12, t=54, b=12),
        font=dict(size=12, color="#E8EEF5"),
        legend=dict(orientation="h", y=-0.2, title_text=""),
        colorway=["#19B6A4", "#176B87", "#E8EEF5", "#5B9DB4", "#7BD6C9", "#FFFFFF"],
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        hoverlabel=dict(font_size=12),
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="rgba(128,150,160,.17)")
    return fig


def show_chart(fig, key: str | None = None, height: int | None = None):
    """Display a Plotly chart with an optional per-chart height override."""
    styled = style_fig(fig, height=height or 350)
    st.plotly_chart(styled, use_container_width=True, key=key)


def show_table(df: pd.DataFrame, height: int = 360, columns: list[str] | None = None):
    """Render a table after removing repeated field names (PyArrow requires unique names)."""
    if df.empty:
        st.info("No rows are available for the current selection.")
        return

    # Some views add a user-selected metric to a fixed list of columns. If the
    # metric is already in that list (for example n_trips), the selection can
    # contain the same name twice. Remove duplicates before Streamlit/Arrow.
    source = df.loc[:, ~df.columns.duplicated()].copy()
    if columns:
        unique_columns = list(dict.fromkeys(col for col in columns if col in source.columns))
        display = source.loc[:, unique_columns].copy()
    else:
        display = source

    st.dataframe(display, use_container_width=True, hide_index=True, height=height)


def csv_download(df: pd.DataFrame, filename: str, label: str = "Download CSV"):
    if not df.empty:
        st.download_button(label, df.to_csv(index=False).encode("utf-8"), filename, "text/csv")


def aggregate_selected_metrics(frame: pd.DataFrame, selected_cities: list[str], all_cities: list[str]) -> pd.DataFrame:
    """Select the precomputed all-city row or aggregate individual city rows safely."""
    if frame.empty:
        return frame
    if set(selected_cities) == set(all_cities):
        out = frame[frame["city"].astype(str).str.upper() == "ALL CITIES"].copy()
    else:
        out = frame[frame["city"].astype(str).str.lower().isin(selected_cities)].copy()
        if out.empty:
            return out
        sum_cols = [c for c in ["routes", "scheduled_trips", "est_route_distance_km", "scheduled_trip_km", "routes_over_40km", "routes_with_under_2_departures_in_peak_hour"] if c in out]
        out = out.groupby("scenario", as_index=False)[sum_cols].sum(min_count=1)
        if "routes" in out and "est_route_distance_km" in out:
            out["avg_route_length_km"] = out["est_route_distance_km"] / out["routes"].replace(0, np.nan)
        if "routes" in out and "scheduled_trips" in out:
            out["avg_trips_per_route"] = out["scheduled_trips"] / out["routes"].replace(0, np.nan)
        out["city"] = "Selected cities"
    if "scenario" in out:
        out["scenario"] = pd.Categorical(out["scenario"], categories=SCENARIO_ORDER, ordered=True)
        out = out.sort_values("scenario")
        out["scenario"] = out["scenario"].astype(str)
    return out


def data_status(path: Path) -> tuple[bool, str]:
    return path.is_file(), f"{path.stat().st_size / 1024:,.0f} KB" if path.is_file() else "Missing"


# -----------------------------------------------------------------------------
# Load the user's existing project outputs
# -----------------------------------------------------------------------------
routes, route_source = load_route_features()
predictions = normalise_keys(read_csv_safe(str(INFERENCE / "inference_predictions.csv"),
                                            {"city": "string", "route_id": "string"}))
metrics = read_csv_safe(str(TABLES / "module6_current_vs_simulated_metrics.csv"))
if "city" in metrics:
    metrics["city"] = metrics["city"].astype("string").str.strip()
if "scenario" in metrics:
    metrics["scenario"] = metrics["scenario"].astype("string").str.strip()

investigation = load_table("module6_investigation_candidates.csv")
merge_suggestions = load_table("module6_merge_suggestions.csv")
split_suggestions = load_table("module6_split_suggestions.csv")
frequency_suggestions = load_table("module6_frequency_suggestions.csv")
kmeans_profile = read_csv_safe(str(TABLES / "module5_kmeans_cluster_profile.csv"))
classification = read_csv_safe(str(TABLES / "module5_classification_results.csv"))
dbscan_grid = read_csv_safe(str(TABLES / "module5_dbscan_parameter_grid.csv"))
simulated_network = normalise_keys(read_csv_safe(str(SIMULATED / "simulated_network.csv"), {"city": "string", "route_id": "string"}))

if routes.empty:
    st.error("Route feature data was not found. Expected `data/processed/all_cities_route_features.csv` or `data/processed/<city>/route_features.csv`.")
    st.stop()

if "city" not in routes.columns:
    st.error("The route-feature table must contain a `city` column.")
    st.stop()

routes = normalise_keys(routes)
all_available_cities = [c for c in CITIES if c in set(routes["city"].dropna().astype(str))]
if not all_available_cities:
    all_available_cities = sorted(routes["city"].dropna().astype(str).unique())

# -----------------------------------------------------------------------------
# Sidebar and global filters
# -----------------------------------------------------------------------------
# Give every city a persistent checkbox state. All cities are selected on first launch.
for _city in all_available_cities:
    st.session_state.setdefault(f"rr_city_{_city}", True)

with st.sidebar:
    st.markdown(
        """
        <div class="rr-sidebar-brand">
          <img src="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAQAAAAEACAYAAABccqhmAAAKx0lEQVR4nO3doY4dRxbG8XZkMmxewMBSQEg0WmBpofmi5VYUZpZRHsABzgNENhsWReaLlhuGRSMTA0sG+wJhZuuApOWb8b23q6tO1Tmnvv8PxpOe6lvnfFXV02Pfu3zw6OMCQNIX3gMA4IcAAIQRAIAwAgAQRgAAwggAQBgBAAi77z2AHi5urr2HgEl9ePrCewim7mV/EYhmh7fMoZAyAGh6RJUtDNIEAE2PbDKEQegAoOkxi6hhEDIAaHzMKloQhAoAGh8qogRBmPcAaH4oiVLv7juAXh9ElITFPGasVdcAsPpAaXZ4yV7DLgFg8aHR9IgmY10PD4CWD4mmRxZZ6nxoANR+KDQ+sope88MCoOaDoPExi6j13z0Aot444CFaP3R9DyDazQLeauq75zsD3XYAewdN40NNhB4J8SYgzQ9FEeq+SwDsSbYIHwLgZU/99zgKmB8BSgdJ4wN/59E7pjsAmh+oV9oXljsBswCg+YF2o0Ng6ENAmh/YNrJPTAIgyu82A0os+q45ANj6A/ZGHQWGHAFofmC/EX3TFAAl6UPzA/VK+qdlF1AdAJz7gThq+7HrEYDVH2gX7rcB2foDY/U6CoT4ZSAAPnYHAKs/4KPHLoAdACDMPABY/YF+rPvr/p4vzvajv7e3r72HgEl8dfXYewjFLm6ui4NiVwBs8V79aXj0cre2PAPhw9MXZouxaQB4ofEx2lpzmXYGxxQ/A4i4/X97+5rmh6uoNVjar2YPAUdv/yN+6NA1uh6t+i3dEYDGR1QZjwVFO4Ao23+aHxlEqdOSvjXZAYzY/td8qFfPXtoPBJJuf/xu19e/vX3dfSdg8dOAFEeAPc1P06OHw7oqDYMRIdAqfACUNj+Nj1HWWisJgughMMXvAtD88DBD3W0GgOcDwJLVf4ZJQF4l9ef5UHCrf5t3AL0eANL8yMIzBFr7L+0RgOZHJFnrMWQAbKVl1g8bc9uqyyjvBxwK/1OAu2qbf+/PcVv1CKlfvv/W/JpWvvnpZ/Nret1vy71cPXs5vNZahAsA65T0moz1+1oEQeTGX61jtAgC7/u1vJe7ov1YMOQR4JS9zRQhiVvH4N0Me7WON9L91o4l0xE1VQDsEaH5V7VjidQMe9SOO+L9RhyTpSkDIFLzr/aOKXvh7R1/5PuNPLZWoQLg3Pk/07YKOFevkX4aECoALERc/VelY5tlxSm9jwz3m2GMNaYLAADlCABAGAEACCMAAGEEACCMAACEEQCAMAIAEEYAAMIIAEAYAQAIIwAAYQQAIIwAAIQRAIAwAgAQRgAAwggAQBgBAAgjAABhBAAgjAAAhBEAgDACABBGAADCCABAGAEACCMAAGEEACCMAACEEQCAMAIAEEYAAMIIAEAYAQAIIwAAYQQAIIwAAIQRAIAwAgAQRgAAwggAQBgBAAibLgCunr30HsJJpWP75qef+w5kkNL7yHC/GcZYY7oAAFBuygCIuAvYO6bsK87e8Ue+38hjazVlACxLrBCoHUvWwqsdd8T7jTgmS9MGwLLECIHWMWQrwNbxRrrfSGPp5b73AHpbG/D2x+9cvq+FtRB/+f5bs2tas2wW7/tVaPzV9AGwirAbaKVUmMuid78epj4CADiPAACEEQCAMAIAEEYAAMIIAEAYAQAIIwAAYTIvAs3ki3898B5Clf//939FX3f3rc0ZXuKKih1AMlmbf1lyj31WBEAiMzTQDPcwEwIgiZkaZ6Z7yY4ASGDGhpnxnjLiIWBSH56+8B7CLhc3195DwBHsAABhBAAgjAAAhBEAgDACABBGAADCCABAGAEACCMAAGEEACCMAACEEQCAMAIAEEYAAMIIAEAYAQAIIwAAYQQAIIwAAIQRAIAwAgAQRgAAwggAQBgBAAgjAABhBAAgjAAAhBEAgDACABBGAADCCABAGAEACCMAAGEEACCMAACEEQCAMAIAEEYAAMIIAEAYAQAIIwAAYQQAIIwAAITdu3zw6OO5L7i4uT57gQ9PX5gMZOv7ALMZ1Tvnvs99kxE0oPGhaq19qyCo4RYAND7wJ88gcHkGQPMDn/PoCx4CAsKGBwCrP3Da6P5gBwAIGxoArP7AtpF9wg4AEOb+HkAmv/3z30Vf949f/9N5JLqYA1sEwBmlxbb1/1GM9ZiDvgiAI2qLbut6FGE55mAMAuCAddGduj5FeBpzMBYPAf/Su/C8vlcmzMF48jsAr0JgJfqEOfAjHQA1hffwy6/P/vn7d292j0G5AJkDX7IBUFp4W8W29fUlxahagMyBP8lnACWF9/DLr3cXXst11M6kzEEMcgFQWnjWKMBPmIM4pAJga3KtVpyW689egMxBLFIBcE7PovP8XpkwB+PJBMC5VPcohnPfc9YViDmIZ2gAeP3lh9EKr+R7z1aAzEG5kX0iswMA8LnhATB6FxB15SkZwyy7AOag3Oj+kH0RqKXwLl89P/rff3/yQ/VY9r69NgPmwJ/LEWBUylmn9+Wr5ycLr+TPa2TfBTAH5WT+XYBl+fNmvR4K1qw8e4qqpgAjbIVHYg4+8ewF94eAnjdfqqaYrFchdTPOQYTaD/MMoMsHcdu+dWspostXz6vPpIe8i6QJcxCa+w6gl7e3r5uvYbGCWFzD4l48MAfxTRsAp0Q+a0cem6XI9xl5bD00B8Cs/9iH5fkx+lk0KuZgW2v/bQbArGcfQMFW/8odAQB8QgAAwggAQJhJAMz6IBCIzKLvigJA8UGgxcsjPa6lhDloU9K3ckeAyL/xFXlsliLfZ+Sx9WAWANGOAV9dPW6+hsWqYXENi3vxwBz0Y9VvxQGgeAxYlrbiUdx29sAc7Ffar3JHgBo1RaRaeL0wB32YBkC0Y8ApNee8PcVUU3hqZ0/moJ5ln+0KgGzHAOtz2+9PfjhbWFt/XiPa2XMv5mC8PX1q/vcBXNxcpwiK9+/eVP/ml3WBZVl5rDEH+1nvsqd/BnAuvSNM+rkxZFt5TmEO4todACWre5ZnAUAmJX21d/c9/Q5gWeKuQEorD3MQU1UAZNwFRCtAxcJjDur1WP2XpfMOIFoInDOyACOceyNiDo7r2UfVAZDhSf9dW6n+/t2broVRcv1oK4815qCP2n5s2gHMdhRY9SjAkmtmLLwazEG5Xlv/1ZCHgFlDwKIIS68TrfB6Yw62jeibe5cPHn1svUjpQKMdG2r+rvetF1dqCjZa4Y3EHBw3qqdMAmBZ+m9VevH+Bx+iFZ4H5uBzo/pp6D8NFvE14XXyRxdhxKLzwhz83cgjs9kzgNLGjvY8YDWyGKIWnjfmYPxx2uwIsMr6POBQr5UoatFFpDgHHr1jHgDLsm+VVwiCyEUXncIcePZLlwBYlnlC4FBpMUYutuxmmwPvPhn6EPCUiA8Hj8lSVDObaQ4iPA/rtgNYlrobzBAEQItIfdH1TcCaQUdIRaCXSM2/LJ13AIei3TgwUtT6HxYAy1K/uhMEyCp6zQ8NgGVp2+ITBMgiS50PD4BlsTnnEwaIJmNduwTAyuqBH2EAL9lr2DUAlqXfU39CAdZmrFX3AFjx4z+oibBIhflrwSN8GMAoUeo9zA7gELsBzCpK469CBsCKIMAsojX+KnQAHCIMkE3Upj+UJgAOEQaIKkPTH0oZAIcIA3jL1vSH0gfAMYQCesnc7MdMGQAAyoR5DwDAeAQAIIwAAIQRAIAwAgAQRgAAwv4ANxZtnQiQdfQAAAAASUVORK5CYII=" alt="RouteRanker bus icon">
          <div>
            <div class="rr-sidebar-title">RouteRanker</div>
            <div class="rr-sidebar-subtitle">AI-powered public transit analytics</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("#### City filters")
    st.caption("Choose which city feeds appear across all dashboard sections.")
    btn_all, btn_none = st.columns(2)
    if btn_all.button("Select all", use_container_width=True, key="rr_select_all"):
        set_city_checks(all_available_cities, True)
    if btn_none.button("Clear", use_container_width=True, key="rr_clear_all"):
        set_city_checks(all_available_cities, False)

    # Two-column checkbox layout avoids the bulky red multi-select tags.
    city_cols = st.columns(2)
    for idx, _city in enumerate(all_available_cities):
        with city_cols[idx % 2]:
            st.checkbox(city_label(_city), key=f"rr_city_{_city}")

    selected_cities = [
        city for city in all_available_cities
        if st.session_state.get(f"rr_city_{city}", False)
    ]
    st.caption(f"{len(selected_cities)} of {len(all_available_cities)} cities selected")

    st.divider()
    st.markdown("#### Dashboard controls")
    st.caption("Refresh clears cached file reads and reloads the current project outputs.")
    if st.button("↻ Refresh data", use_container_width=True, key="rr_refresh"):
        st.cache_data.clear()
        st.rerun()

    st.divider()
    with st.expander("Data pipeline", expanded=False):
        st.caption("Module 2 · Route features")
        st.caption("Module 5 · Clustering and city diagnostic")
        st.caption("Module 6 · Inference, candidates and simulation")
    st.caption("Local dashboard · reads existing project files")

if not selected_cities:
    st.warning("Select at least one city in the sidebar.")
    st.stop()

view = filter_cities(routes, selected_cities)
pred_view = filter_cities(predictions, selected_cities)

# -----------------------------------------------------------------------------
# Header
# -----------------------------------------------------------------------------
st.markdown(
    f"""
    <section class="rr-hero">
      <div class="rr-hero-grid">
        <div class="rr-hero-copy">
          <div class="rr-eyebrow">Seven-city study · GTFS schedule analytics · Modules 1–6</div>
          <h1>RouteRanker</h1>
          <p>Explore scheduled bus-route patterns, understand model outputs and compare transparent what-if network scenarios.</p>
          <div class="rr-hero-meta">Data source: {route_source} · Analysis view updates with your city filters</div>
        </div>
        <div class="rr-hero-stats">
          <div class="rr-hero-stat"><strong>{len(selected_cities)}</strong><span>City feeds selected</span></div>
          <div class="rr-hero-stat"><strong>{len(view):,}</strong><span>Route records in view</span></div>
        </div>
      </div>
    </section>
    """,
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="rr-note"><b>Data boundary:</b> GTFS provides scheduled-service information. This project does not contain passenger counts, crowding, vehicle capacity, actual delays or operating costs. Rankings and model outputs describe schedule patterns; investigation and simulation outputs are candidates and what-if calculations, not verified operational recommendations.</div>',
    unsafe_allow_html=True,
)
if "hyderabad" in selected_cities:
    st.info("Hyderabad is included in route exploration and schedule summaries. It was excluded from the Module 4 comparable-feed training set, so its model outputs and optimisation candidates should not be interpreted as directly comparable with the other cities.")

# -----------------------------------------------------------------------------
# Main navigation
# -----------------------------------------------------------------------------
tabs = st.tabs([
    "01 · Overview", "02 · Rankings & explorer", "03 · Model insights",
    "04 · Investigations", "05 · Scenario lab", "06 · Data quality",
])

# ================================= OVERVIEW ==================================
with tabs[0]:
    st.markdown("### Network overview")
    trip_col = next((c for c in ["n_trips", "scheduled_trips", "trip_count"] if c in view.columns), None)
    length_col = next((c for c in ["length_km", "estimated_length_km", "route_length_km"] if c in view.columns), None)
    stops_col = next((c for c in ["n_unique_stops", "unique_stops", "stop_count"] if c in view.columns), None)
    headway_col = next((c for c in ["median_headway_min", "median_headway", "headway_min"] if c in view.columns), None)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Route records", f"{len(view):,}")
    c2.metric("Scheduled trip assignments", fmt_num(numeric(view, trip_col).sum(min_count=1)) if trip_col else "—")
    c3.metric("Median estimated route length", f"{fmt_num(numeric(view, length_col).median(), 1)} km" if length_col else "—")
    c4.metric("Median distinct stops", fmt_num(numeric(view, stops_col).median(), 0) if stops_col else "—")
    if headway_col:
        st.caption(f"Median scheduled headway in this selection: {numeric(view, headway_col).median():.1f} minutes. This is a timetable-derived interval, not actual waiting time.")

    if "city" in view and trip_col:
        city_stats = view.groupby("city").agg(
            route_records=("route_id", "count"),
            scheduled_trips=(trip_col, lambda s: pd.to_numeric(s, errors="coerce").sum()),
        ).reset_index()
        city_stats["city_name"] = city_stats["city"].map(city_label)
        left, right = st.columns(2)
        with left:
            fig = px.bar(city_stats.sort_values("route_records", ascending=False), x="city_name", y="route_records", color="city_name", title="Route records by city")
            show_chart(fig, "overview_routes_city")
        with right:
            fig = px.bar(city_stats.sort_values("scheduled_trips", ascending=False), x="city_name", y="scheduled_trips", color="city_name", title="Scheduled trips by city")
            show_chart(fig, "overview_trips_city")
        st.markdown("#### City summary")
        show_table(city_stats.rename(columns={"city": "city_id", "city_name": "city"}), 260)

    if length_col and trip_col and not view.empty:
        st.markdown("#### Scheduled-service profile")
        left, right = st.columns(2)
        tmp = view.copy()
        tmp[length_col] = numeric(tmp, length_col)
        tmp[trip_col] = numeric(tmp, trip_col)
        tmp = tmp.dropna(subset=[length_col, trip_col])
        with left:
            fig = px.histogram(tmp, x=length_col, color="city", nbins=36, title="Distribution of estimated route lengths", opacity=.82)
            show_chart(fig, "overview_length_dist")
        with right:
            fig = px.scatter(tmp, x=length_col, y=trip_col, color="city", hover_data=[c for c in ["route_id", "route_name"] if c in tmp], title="Scheduled trips vs estimated route length", opacity=.65)
            show_chart(fig, "overview_trip_length")

    st.markdown("#### Module output availability")
    status_paths = [
        ("Module 2 route features", PROCESSED / "all_cities_route_features.csv"),
        ("Module 4 fitted preprocessor", PROCESSED / "module4" / "preprocessor.joblib"),
        ("Module 5 KMeans model", ROOT / "models" / "module5" / "kmeans_model.joblib"),
        ("Module 5 DBSCAN model", ROOT / "models" / "module5" / "dbscan_model.joblib"),
        ("Module 6 predictions", INFERENCE / "inference_predictions.csv"),
        ("Module 6 simulated network", SIMULATED / "simulated_network.csv"),
    ]
    status = pd.DataFrame([{"Output": label, "Status": "Available" if path.is_file() else "Not found", "File size": data_status(path)[1]} for label, path in status_paths])
    show_table(status, 270)

# =========================== RANKINGS & EXPLORER =============================
with tabs[1]:
    st.markdown("### Route rankings and explorer")
    st.caption("Rankings are descriptive comparisons of scheduled-service features. Choose a metric that matches the question you are investigating.")
    numeric_cols = available_numeric_columns(view)
    preferred_metrics = [c for c in ["n_trips", "length_km", "n_unique_stops", "median_headway_min", "peak_hour_trips", "avg_speed_kmh", "service_span_h", "trips_per_active_hour", "max_stop_overlap"] if c in numeric_cols]
    metric_options = preferred_metrics + [c for c in numeric_cols if c not in preferred_metrics]
    if not metric_options:
        st.info("No numeric route features are available for ranking.")
    else:
        a, b, c = st.columns([2, 1, 1])
        rank_metric = a.selectbox("Ranking metric", metric_options, index=0, format_func=pretty_column)
        lower_is_better = b.toggle("Lower values first", value=False, help="Use this for metrics such as headway or estimated speed when appropriate.")
        top_n = c.slider("Routes to display", 5, 50, 15, 5)
        r = view.copy()
        r[rank_metric] = numeric(r, rank_metric)
        valid = r[rank_metric].dropna()
        if len(valid) > 1 and float(valid.max()) > float(valid.min()):
            lo, hi = float(valid.min()), float(valid.max())
            selected_range = st.slider("Metric range", min_value=lo, max_value=hi, value=(lo, hi), key="rank_metric_range")
            r = r[r[rank_metric].between(*selected_range)]
        search = st.text_input("Search route ID or route name", placeholder="e.g. route 500D", key="rank_search")
        if search:
            match = pd.Series(False, index=r.index)
            for col in ["route_id", "route_name"]:
                if col in r:
                    match |= r[col].astype("string").str.contains(search, case=False, na=False)
            r = r[match]
        ranked = r.dropna(subset=[rank_metric]).sort_values(rank_metric, ascending=lower_is_better).head(top_n)
        if ranked.empty:
            st.warning("No routes match the selected metric range and search.")
        else:
            ranked = ranked.copy()
            ranked["City"] = ranked["city"].map(city_label)
            ranked["Route"] = ranked.get("route_name", ranked["route_id"]).fillna(ranked["route_id"]).astype(str) + " · " + ranked["City"]
            fig = px.bar(ranked.iloc[::-1], x=rank_metric, y="Route", color="City", orientation="h", hover_data=[c for c in ["route_id", "n_trips", "n_unique_stops", "length_km"] if c in ranked], title=f"Top {len(ranked)} routes · {pretty_column(rank_metric)}")
            show_chart(fig, "route_ranking_chart")
            display_cols = list(dict.fromkeys(
                c for c in ["city", "route_id", "route_name", rank_metric, "n_trips", "n_unique_stops", "length_km", "median_headway_min", "avg_speed_kmh"]
                if c in ranked.columns
            ))
            ranking_display = ranked.loc[:, display_cols].copy()
            show_table(ranking_display, 360)
            csv_download(ranking_display, "routeranker_route_ranking.csv", "Download ranked routes")

    st.divider()
    st.markdown("#### Route detail lookup")
    if not view.empty:
        labels = view.apply(lambda row: f"{city_label(row['city'])} · {row.get('route_name', row['route_id'])} [{row['route_id']}]", axis=1)
        lookup = pd.DataFrame({"label": labels, "index": view.index}).drop_duplicates("label")
        chosen = st.selectbox("Choose a route", lookup["label"].tolist(), key="route_detail_select")
        route_idx = lookup.loc[lookup.label == chosen, "index"].iloc[0]
        route = view.loc[[route_idx]].copy()
        info_cols = [c for c in ["city", "route_id", "route_name", "n_trips", "n_unique_stops", "length_km", "length_method", "median_headway_min", "peak_hour", "peak_hour_trips", "avg_speed_kmh", "speed_implausible", "speed_invalid", "service_span_h", "max_stop_overlap", "overlap_partner", "overlap_partner_name"] if c in route]
        show_table(route[info_cols], 170)
        if predictions is not None and not predictions.empty and all(c in route for c in ["city", "route_id"]):
            joined = predictions[(predictions.city == route.iloc[0].city) & (predictions.route_id == route.iloc[0].route_id)]
            if not joined.empty:
                st.markdown("**Available model outputs for this route**")
                show_table(joined, 145)

# =============================== MODEL INSIGHTS ==============================
with tabs[2]:
    st.markdown("### Model insights")
    if pred_view.empty:
        st.info("Module 6 predictions are not available for this selection. Run `python run_module6_RouteRanker.py` first.")
    else:
        p = pred_view.copy()
        p["dbscan_label"] = numeric(p, "dbscan_label")
        noise = float((p.dbscan_label == -1).mean() * 100) if "dbscan_label" in p else np.nan
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Routes with inference", f"{len(p):,}")
        c2.metric("DBSCAN noise share", f"{noise:.1f}%" if pd.notna(noise) else "—")
        c3.metric("KMeans clusters", str(p["kmeans_cluster"].nunique()) if "kmeans_cluster" in p else "—")
        c4.metric("Mean closest-feed probability", f"{numeric(p, 'closest_feed_probability').mean():.2f}" if "closest_feed_probability" in p else "—")

        roles = p.groupby("data_role", dropna=False).agg(
            routes=("route_id", "count"),
            dbscan_noise_pct=("dbscan_label", lambda s: 100 * (pd.to_numeric(s, errors="coerce") == -1).mean()),
            mean_centroid_distance=("dist_to_centroid", "mean"),
        ).reset_index() if "data_role" in p.columns else pd.DataFrame()
        if not roles.empty:
            roles["data_role"] = roles["data_role"].astype(str)
            st.markdown("#### Inference by data role")
            show_table(roles.round(2), 220)
            st.caption("Training routes were seen by the models; validation routes were held out; Hyderabad was excluded from the Module 4 training set.")

        left, right = st.columns(2)
        if "kmeans_cluster" in p:
            cluster = p.groupby("kmeans_cluster").size().rename("routes").reset_index()
            with left:
                show_chart(px.bar(cluster, x="kmeans_cluster", y="routes", title="Routes by KMeans cluster"), "model_kmeans")
        if "dbscan_label" in p:
            p["DBSCAN result"] = np.where(p.dbscan_label == -1, "Noise (-1)", "Assigned to a cluster")
            db = p.groupby("DBSCAN result").size().rename("routes").reset_index()
            with right:
                show_chart(px.bar(db, x="DBSCAN result", y="routes", color="DBSCAN result", title="DBSCAN assignments"), "model_dbscan")

        if "data_role" in p and "dbscan_label" in p:
            city_noise = p.assign(is_noise=p.dbscan_label == -1).groupby("city").is_noise.mean().mul(100).rename("noise_pct").reset_index()
            city_noise["city_name"] = city_noise.city.map(city_label)
            show_chart(px.bar(city_noise, x="city_name", y="noise_pct", color="city_name", title="DBSCAN noise share by city/feed (%)"), "model_noise_city")

        if "closest_known_feed" in p:
            st.markdown("#### XGBoost closest-known-feed diagnostic")
            feed = p.closest_known_feed.value_counts().rename_axis("predicted_feed").reset_index(name="routes")
            feed["predicted_feed"] = feed.predicted_feed.map(city_label)
            show_chart(px.bar(feed, x="predicted_feed", y="routes", color="predicted_feed", title="Which known feed's schedule features are most similar?"), "model_feed")
            st.caption("This is a feed-comparability diagnostic. It is not a route-quality, demand or efficiency score.")

        model_cols = [c for c in ["city", "route_id", "route_name", "data_role", "kmeans_cluster", "kmeans_cluster_description", "dist_to_centroid", "dbscan_label", "dbscan_distance_to_core", "closest_known_feed", "closest_feed_probability"] if c in p]
        with st.expander("View route-level inference outputs"):
            show_table(p[model_cols], 390)
            csv_download(p[model_cols], "routeranker_model_outputs.csv", "Download model outputs")

    left, right = st.columns(2)
    if not kmeans_profile.empty:
        with left:
            with st.expander("Module 5 KMeans cluster profiles"):
                show_table(kmeans_profile, 320)
    if not classification.empty:
        with right:
            with st.expander("Module 5 city-classification diagnostics"):
                show_table(classification, 320)
                st.caption("The classifier predicts city/feed identity as a comparability diagnostic, not transport performance.")
    if not dbscan_grid.empty:
        with st.expander("DBSCAN parameter search"):
            show_table(dbscan_grid, 300)

# ============================= INVESTIGATIONS ===============================
with tabs[3]:
    st.markdown("### Routes to investigate")
    st.caption("These are screening candidates generated from timetable and approximate stop-geography evidence. They are not instructions to remove, merge or split routes.")
    cands = filter_cities(investigation, selected_cities)
    if cands.empty:
        st.info("No investigation candidate file is available, or there are no candidates for this selection.")
    else:
        k1, k2, k3 = st.columns(3)
        k1.metric("Candidates (2+ flags)", f"{len(cands):,}")
        k2.metric("Candidates (3+ flags)", f"{int((numeric(cands, 'n_evidence') >= 3).sum()):,}")
        data_check = cands.get("data_check_first", pd.Series(False, index=cands.index)).astype(str).str.lower().isin(["true", "1"])
        k3.metric("Data check first", f"{int(data_check.sum()):,}")
        a, b = st.columns([1, 2])
        min_flags = a.slider("Minimum independent evidence flags", 2, 4, 2)
        only_data = b.toggle("Only routes marked for a data-quality check first", value=False)
        filtered = cands[numeric(cands, "n_evidence") >= min_flags]
        if only_data:
            filtered = filtered[data_check.loc[filtered.index]]
        cand_cols = [c for c in ["city", "route_id", "route_name", "n_evidence", "why_listed", "n_trips", "n_unique_stops", "length_km", "max_stop_overlap", "data_check_first"] if c in filtered]
        show_table(filtered.sort_values("n_evidence", ascending=False), 380, cand_cols)
        csv_download(filtered[cand_cols], "routeranker_investigation_candidates.csv", "Download investigation candidates")

    st.divider()
    suggestion_tabs = st.tabs(["Merge candidates", "Split candidates", "Frequency checks"])
    with suggestion_tabs[0]:
        d = filter_cities(merge_suggestions, selected_cities)
        st.caption("Merge screening uses shared-stop overlap, relative schedule counts and estimated length. Demand, capacity, route purpose and actual stop coverage need external verification.")
        st.metric("Merge candidate pairs", f"{len(d):,}")
        cols = [c for c in ["city", "absorbed_route", "target_route", "absorbed_route_id", "target_route_id", "stop_overlap_jaccard", "trips_absorbed", "trips_target", "length_absorbed_km", "length_target_km", "reason", "must_verify_first"] if c in d]
        show_table(d[cols] if cols else d, 320)
        csv_download(d, "routeranker_merge_candidates.csv", "Download merge candidates")
    with suggestion_tabs[1]:
        d = filter_cities(split_suggestions, selected_cities)
        st.caption("Split screening identifies long, many-stop routes with plausible estimated scheduled speed. The scenario does not model actual stop sequence, passenger journeys or transfer burden.")
        st.metric("Split candidate routes", f"{len(d):,}")
        cols = [c for c in ["city", "route", "route_id", "length_km", "length_method", "stops", "trips", "reason", "must_verify_first"] if c in d]
        show_table(d[cols] if cols else d, 320)
        csv_download(d, "routeranker_split_candidates.csv", "Download split candidates")
    with suggestion_tabs[2]:
        d = filter_cities(frequency_suggestions, selected_cities)
        st.caption("An assumed timetable-frequency check, not a demand-based recommendation. Two departures in an hour is only a nominal 30-minute frequency proxy, not a guaranteed maximum gap.")
        st.metric("Frequency-check candidates", f"{len(d):,}")
        cols = [c for c in ["city", "route_id", "route_name", "peak_hour", "departures_in_peak_hour", "trips", "trips_to_add", "reason", "must_verify_first"] if c in d]
        show_table(d[cols] if cols else d, 320)
        csv_download(d, "routeranker_frequency_checks.csv", "Download frequency checks")

# ================================ SCENARIO LAB ===============================
with tabs[4]:
    st.markdown("### Current versus simulated network")
    st.caption("What-if calculations only. Fewer route records or lower estimated distance does not automatically mean a better transport network.")
    sim_metrics = aggregate_selected_metrics(metrics, selected_cities, all_available_cities) if not metrics.empty else pd.DataFrame()
    if sim_metrics.empty:
        st.info("Module 6 simulation metrics were not found. Run `python run_module6_RouteRanker.py` first.")
    else:
        base_rows = sim_metrics[sim_metrics.scenario == "current network"]
        combined_rows = sim_metrics[sim_metrics.scenario == "combined"]
        if not base_rows.empty and not combined_rows.empty:
            base = base_rows.iloc[0]
            combined = combined_rows.iloc[0]
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Current route records", fmt_num(base.get("routes")))
            c2.metric("Combined route records", fmt_num(combined.get("routes")), delta=f"{int(combined.get('routes', 0) - base.get('routes', 0)):+,}", delta_color="inverse")
            c3.metric("Combined route-trip assignments", fmt_num(combined.get("scheduled_trips")), delta=f"{int(combined.get('scheduled_trips', 0) - base.get('scheduled_trips', 0)):+,}", delta_color="off")
            pct_trip_km = 100 * (combined.get("scheduled_trip_km", np.nan) / base.get("scheduled_trip_km", np.nan) - 1) if base.get("scheduled_trip_km", 0) else np.nan
            c4.metric("Change in schedule-based trip-km", f"{pct_trip_km:+.2f}%" if pd.notna(pct_trip_km) else "—", delta_color="off")

        metric_cols = [c for c in ["routes", "scheduled_trips", "est_route_distance_km", "scheduled_trip_km", "routes_over_40km"] if c in sim_metrics]
        labels = {
            "routes": "Route records", "scheduled_trips": "Route-level trip assignments",
            "est_route_distance_km": "Estimated total route distance (km)",
            "scheduled_trip_km": "Schedule-based trip-km proxy", "routes_over_40km": "Route records over 40 km",
        }
        if metric_cols:
            chosen_metric = st.selectbox("Compare scenarios using", metric_cols, format_func=lambda x: labels.get(x, x))
            fig = px.bar(sim_metrics, x="scenario", y=chosen_metric, color="scenario", title=labels[chosen_metric])
            show_chart(fig, "simulation_metric_chart")
        show_table(sim_metrics, 330)
        st.caption("In split scenarios, both route parts inherit the original route's scheduled-trip count. The resulting route-trip assignments are not unique physical departures. The dashboard reports the same accounting convention as Module 6.")

    if not simulated_network.empty:
        st.markdown("#### Combined simulated route records")
        sim_view = filter_cities(simulated_network, selected_cities)
        with st.expander("Inspect the simulated network table"):
            show_table(sim_view, 370)
            csv_download(sim_view, "routeranker_simulated_network.csv", "Download simulated network")

# =============================== DATA QUALITY ===============================
with tabs[5]:
    st.markdown("### Data quality and feature inspection")
    st.caption("This section describes the loaded route-feature table. Missingness or an unusual value is a prompt for review, not proof that a service is wrong.")
    q = view.copy()
    health = pd.DataFrame({
        "column": q.columns,
        "data_type": [str(q[c].dtype) for c in q.columns],
        "missing_values": [int(q[c].isna().sum()) for c in q.columns],
        "missing_percent": [(100 * q[c].isna().mean()).round(2) for c in q.columns],
        "unique_values": [int(q[c].nunique(dropna=True)) for c in q.columns],
    }).sort_values(["missing_percent", "column"], ascending=[False, True])
    a, b, c = st.columns(3)
    a.metric("Rows inspected", f"{len(q):,}")
    b.metric("Columns", f"{len(q.columns):,}")
    c.metric("Cells missing", f"{int(q.isna().sum().sum()):,}")
    left, right = st.columns([3, 2])
    with left:
        show_table(health, 420)
    with right:
        missing_plot = health[health.missing_percent > 0].head(18)
        if not missing_plot.empty:
            fig = px.bar(missing_plot.sort_values("missing_percent"), x="missing_percent", y="column", orientation="h", title="Columns with most missing values (%)")
            show_chart(fig, "missingness_chart")
        else:
            st.success("No missing values in the selected route-feature rows.")

    quality_cols = [c for c in ["speed_implausible", "speed_invalid", "length_method"] if c in q]
    if quality_cols:
        st.markdown("#### Existing quality indicators")
        for col in quality_cols:
            if col == "length_method":
                counts = q[col].fillna("Missing").astype(str).value_counts().rename_axis("length_method").reset_index(name="routes")
                show_chart(px.bar(counts, x="length_method", y="routes", color="length_method", title="How route length was estimated"), "length_method_chart")
            else:
                flags = q[col].fillna(False).astype(str).str.lower().isin(["true", "1", "yes"])
                st.metric(f"{pretty_column(col)} flagged", f"{int(flags.sum()):,}")

    num_cols = available_numeric_columns(q)
    corr_cols = [c for c in num_cols if q[c].nunique(dropna=True) > 1][:18]
    if len(corr_cols) >= 2:
        with st.expander("Explore feature correlations"):
            corr = q[corr_cols].corr(numeric_only=True).round(2)
            fig = px.imshow(corr, text_auto=True, aspect="auto", color_continuous_scale="RdBu_r", zmin=-1, zmax=1, title="Correlation matrix of numeric schedule features")
            show_chart(fig, "feature_corr_matrix", 600)
            st.caption("Correlation indicates association between columns; it does not establish causation.")
    with st.expander("View raw route-feature rows"):
        show_table(q, 420)
        csv_download(q, "routeranker_filtered_route_features.csv", "Download selected route features")


st.divider()
st.caption("RouteRanker · Module 7 dashboard · Local GTFS schedule analytics.")
