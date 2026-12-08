"""Interactive Plotly charts for existing RouteRanker data and outputs."""
from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from config import PALETTE


def theme_figure(fig):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": "Segoe UI, Inter, Arial, sans-serif", "color": PALETTE["text"]},
        colorway=PALETTE["cluster"],
        transition={"duration": 260, "easing": "cubic-in-out"},
        margin={"l": 12, "r": 12, "t": 44, "b": 16},
        legend={"bgcolor": "rgba(0,0,0,0)"},
    )
    fig.update_xaxes(gridcolor=PALETTE["grid"], zerolinecolor=PALETTE["grid"])
    fig.update_yaxes(gridcolor=PALETTE["grid"], zerolinecolor=PALETTE["grid"])
    return fig


def city_route_counts(routes: pd.DataFrame):
    if routes.empty or "city" not in routes or "route_id" not in routes:
        return None
    counts = routes.groupby("city", dropna=False)["route_id"].nunique().reset_index(name="routes")
    fig = px.bar(counts, x="city", y="routes", color="city", title="Route records by city")
    return theme_figure(fig)


def feature_histogram(routes: pd.DataFrame, feature: str):
    if routes.empty or feature not in routes:
        return None
    values = pd.to_numeric(routes[feature], errors="coerce").dropna()
    if values.empty:
        return None
    frame = pd.DataFrame({feature: values})
    return theme_figure(px.histogram(frame, x=feature, nbins=40, title=f"Distribution · {feature}", color_discrete_sequence=[PALETTE["primary"]]))


def correlation_heatmap(routes: pd.DataFrame, features: list[str]):
    features = [feature for feature in features if feature in routes]
    if len(features) < 2 or routes.empty:
        return None
    numeric = routes[features].apply(pd.to_numeric, errors="coerce")
    corr = numeric.corr(min_periods=3)
    if corr.empty:
        return None
    fig = go.Figure(go.Heatmap(z=corr.values, x=corr.columns, y=corr.index, zmin=-1, zmax=1, colorscale="Bluered", colorbar={"title": "r"}))
    fig.update_layout(title="Feature correlation · pairwise available values")
    return theme_figure(fig)


def hourly_service(hourly: pd.DataFrame):
    if hourly.empty or not {"hour", "trips_all"}.issubset(hourly.columns):
        return None
    frame = hourly.copy()
    frame["hour"] = pd.to_numeric(frame["hour"], errors="coerce")
    frame["trips_all"] = pd.to_numeric(frame["trips_all"], errors="coerce")
    frame = frame.dropna(subset=["hour", "trips_all"])
    if frame.empty:
        return None
    group_cols = ["hour"] + (["city"] if "city" in frame else [])
    summary = frame.groupby(group_cols, dropna=False)["trips_all"].sum().reset_index()
    fig = px.line(summary, x="hour", y="trips_all", color="city" if "city" in summary else None, markers=True, title="Scheduled trips by service hour")
    fig.update_xaxes(dtick=1, title="GTFS service hour (values may exceed 24)")
    fig.update_yaxes(title="Scheduled trips")
    return theme_figure(fig)


def stop_coordinates(stops: pd.DataFrame, city: str | None = None):
    if stops.empty or not {"stop_lat", "stop_lon"}.issubset(stops.columns):
        return None
    frame = stops.copy()
    if city and city.casefold() != "all cities" and "city" in frame:
        frame = frame.loc[frame["city"].astype("string").str.casefold().eq(city.casefold())]
    if frame.empty:
        return None
    hover = [column for column in ("stop_id", "stop_name", "city") if column in frame]
    fig = px.scatter(frame, x="stop_lon", y="stop_lat", color="city" if "city" in frame else None, hover_data=hover, title="Available GTFS stop coordinates · points only")
    fig.update_xaxes(title="Longitude", scaleanchor="y", scaleratio=1)
    fig.update_yaxes(title="Latitude")
    return theme_figure(fig)


def cluster_donut(counts: pd.DataFrame, title: str):
    if counts.empty or not {"cluster", "routes"}.issubset(counts.columns):
        return None
    return theme_figure(px.pie(counts, names="cluster", values="routes", hole=.62, title=title, color_discrete_sequence=PALETTE["cluster"]))


def cluster_bar_comparison(counts: pd.DataFrame):
    if counts.empty:
        return None
    return theme_figure(px.bar(counts, x="cluster", y="routes", color="algorithm", barmode="group", title="Saved cluster assignment counts", color_discrete_sequence=[PALETTE["primary"], PALETTE["cyan"]]))


def cluster_profile_chart(profile: pd.DataFrame, cluster_column: str, feature: str):
    if profile.empty or cluster_column not in profile or feature not in profile:
        return None
    return theme_figure(px.bar(profile, x=cluster_column, y=feature, color=cluster_column, title=f"Mean {feature} by cluster · descriptive only", color_discrete_sequence=PALETTE["cluster"]))


def pca_scatter(coordinates: pd.DataFrame, color: str):
    if coordinates.empty or not {"pca_1", "pca_2", color}.issubset(coordinates.columns):
        return None
    return theme_figure(px.scatter(coordinates, x="pca_1", y="pca_2", color=color, hover_data=[column for column in ("city", "route_id") if column in coordinates], title="PCA projection for visualization only", opacity=.72, color_discrete_sequence=PALETTE["cluster"]))


def ranked_routes(frame: pd.DataFrame, feature: str, lowest: bool = False):
    if frame.empty or feature not in frame or "route_id" not in frame:
        return None
    work = frame.copy()
    work[feature] = pd.to_numeric(work[feature], errors="coerce")
    work = work.dropna(subset=[feature]).sort_values(feature, ascending=lowest).head(20)
    if work.empty:
        return None
    work["route"] = work["route_id"].astype("string")
    if "route_name" in work:
        name = work["route_name"].astype("string").fillna("")
        work["route"] = work["route"] + " · " + name
    return theme_figure(px.bar(work, x=feature, y="route", orientation="h", title=f"Routes ranked by {feature}", color_discrete_sequence=[PALETTE["cyan"]]))


def metric_comparison(metrics: pd.DataFrame, metric_name: str):
    row = metrics.loc[metrics["metric"].eq(metric_name)] if not metrics.empty and "metric" in metrics else pd.DataFrame()
    if row.empty:
        return None
    row = row.iloc[0]
    long = pd.DataFrame({"Scenario": ["Current", "Simulated / Proposed"], "Value": [row["current_value"], row["simulated_value"]]})
    return theme_figure(px.bar(long, x="Value", y="Scenario", orientation="h", text="Value", title=f"{metric_name} · {row.get('unit', '')}", color="Scenario", color_discrete_sequence=[PALETTE["primary"], PALETTE["cyan"]]))
