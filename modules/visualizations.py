"""
Reusable chart, image gallery, and geographic map helpers for RouteRanker (Module 7).

Applies one shared Soft UI (Neumorphic) Altair and Matplotlib template matching
the #E0E5EC matte surface, zero heavy gridlines, accessible color palette,
title + labelled axes with units, and explicit provenance badges.
"""

from __future__ import annotations

from pathlib import Path

import altair as alt
import matplotlib.pyplot as plt
import pandas as pd
import pydeck as pdk
from PIL import Image
import streamlit as st

from modules.data_validation import badge_html, esc
from modules.styles import CHART_PALETTE, NEUMO_TOKENS

PROVENANCE_BAR_COLORS: dict[str, str] = {
    "ACTUAL": "#15588A",
    "PREDICTED": "#5A308C",
    "ESTIMATED": "#8F4500",
    "SIMULATED": "#0A614F",
}


def _format_axis_label(label: str, unit: str | None) -> str:
    """Format an axis label cleanly with explicit units."""
    clean_unit = (unit or "").strip()
    return f"{label} ({clean_unit})" if clean_unit else label


def style_soft_altair(chart: alt.TopLevelMixin) -> alt.TopLevelMixin:
    """Apply the unified Neumorphic Soft-UI Altair chart template."""
    return (
        chart.properties(background=NEUMO_TOKENS["surface"])
        .configure_view(stroke=None)
        .configure_axis(
            grid=True,
            gridColor="#CBD5E1",
            gridOpacity=0.45,
            domainColor="#A3B1C6",
            tickColor="#A3B1C6",
            labelColor=NEUMO_TOKENS["text_secondary"],
            titleColor=NEUMO_TOKENS["text_primary"],
            labelFontSize=12,
            titleFontSize=13,
            labelFont="Segoe UI, system-ui, -apple-system, Roboto, sans-serif",
            titleFont="Segoe UI, system-ui, -apple-system, Roboto, sans-serif",
        )
        .configure_title(
            color=NEUMO_TOKENS["text_primary"],
            fontSize=14,
            font="Segoe UI, system-ui, -apple-system, Roboto, sans-serif",
            anchor="start",
        )
        .configure_legend(
            labelColor=NEUMO_TOKENS["text_primary"],
            titleColor=NEUMO_TOKENS["text_primary"],
            labelFontSize=12,
            titleFontSize=12,
            orient="top",
        )
        .configure_range(category=CHART_PALETTE)
    )


@st.cache_data(show_spinner=False)
def _load_verified_image_bytes(path_str: str, mtime_ns: int) -> tuple[bytes | None, str | None]:
    """Verify and cache PNG/image bytes keyed by path and mtime to avoid repeated PIL decode."""
    _ = mtime_ns
    p = Path(path_str)
    try:
        with Image.open(p) as im:
            im.verify()
        return p.read_bytes(), None
    except Exception as exc:
        return None, str(exc)


def render_image_safe(img_path: str | Path, caption: str, tag: str = "ACTUAL") -> None:
    """Safely verify and display a pre-rendered PNG chart inside a raised container."""
    p = Path(img_path)
    if not p.exists():
        st.info(f"Visualization not available: `{p}`")
        return
    raw_bytes, err = _load_verified_image_bytes(str(p.resolve()), p.stat().st_mtime_ns)
    if err is not None or raw_bytes is None:
        st.warning(f"Image `{p.name}` could not be verified: {err}")
        return
    st.markdown(f"{badge_html(tag)} **{esc(caption)}**", unsafe_allow_html=True)
    st.image(raw_bytes, width="stretch")


def render_html_map_safe(
    html_path: str | Path, title: str, tag: str = "ACTUAL", height: int = 520
) -> None:
    """Safely embed an existing interactive Folium HTML map inside a raised container."""
    p = Path(html_path)
    if not p.exists():
        st.info(f"HTML map not available: `{p}`")
        return
    st.markdown(f"{badge_html(tag)} **{esc(title)}**", unsafe_allow_html=True)
    try:
        st.iframe(p, width="stretch", height=height)
    except Exception as exc:
        st.warning(f"Could not render map `{p.name}`: {exc}")


def bar_chart(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    title: str,
    tag: str,
    x_label: str,
    y_label: str,
    x_unit: str = "",
    y_unit: str = "",
    color_col: str | None = None,
    height: int = 340,
    selectable_key: str | None = None,
):
    """Render an interactive Soft-UI Altair bar chart with legend filtering & optional click selection."""
    if df is None or df.empty or x_col not in df.columns or y_col not in df.columns:
        st.info(f"Chart `{title}` skipped: required data or columns unavailable.")
        return None
    st.markdown(f"{badge_html(tag)} **{esc(title)}**", unsafe_allow_html=True)
    x_title = _format_axis_label(x_label, x_unit)
    y_title = _format_axis_label(y_label, y_unit)
    enc_kwargs = {
        "x": alt.X(f"{x_col}:N", title=x_title, sort=None),
        "y": alt.Y(f"{y_col}:Q", title=y_title),
        "tooltip": [c for c in [x_col, y_col, color_col] if c and c in df.columns],
    }
    params = []
    if color_col and color_col in df.columns:
        leg = alt.selection_point(fields=[color_col], bind="legend")
        params.append(leg)
        enc_kwargs["color"] = alt.Color(f"{color_col}:N", title=color_col)
        enc_kwargs["opacity"] = alt.condition(leg, alt.value(0.95), alt.value(0.2))
        mark = alt.Chart(df, title=title).mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5)
    else:
        fill = PROVENANCE_BAR_COLORS.get(tag.upper(), "#15588A")
        mark = alt.Chart(df, title=title).mark_bar(color=fill, cornerRadiusTopLeft=5, cornerRadiusTopRight=5)

    if selectable_key:
        pick = alt.selection_point(name="pick", on="click", fields=[x_col])
        params.append(pick)
        mark = mark.add_params(*params)
        chart = style_soft_altair(mark.encode(**enc_kwargs).properties(height=height))
        return st.altair_chart(chart, width="stretch", key=selectable_key, on_select="rerun")

    if params:
        mark = mark.add_params(*params)
    chart = style_soft_altair(mark.encode(**enc_kwargs).properties(height=height))
    st.altair_chart(chart, width="stretch")
    return None


def line_chart(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    title: str,
    tag: str,
    x_label: str,
    y_label: str,
    x_unit: str = "",
    y_unit: str = "",
    color_col: str | None = None,
    height: int = 340,
) -> None:
    """Render an interactive Soft-UI Altair line chart with zoom/pan and legend highlight."""
    if df is None or df.empty or x_col not in df.columns or y_col not in df.columns:
        st.info(f"Chart `{title}` skipped: required data or columns unavailable.")
        return
    st.markdown(f"{badge_html(tag)} **{esc(title)}**", unsafe_allow_html=True)
    x_title = _format_axis_label(x_label, x_unit)
    y_title = _format_axis_label(y_label, y_unit)
    is_numeric_x = pd.api.types.is_numeric_dtype(df[x_col])
    enc_kwargs = {
        "x": alt.X(f"{x_col}:{'Q' if is_numeric_x else 'O'}", title=x_title),
        "y": alt.Y(f"{y_col}:Q", title=y_title),
        "tooltip": [c for c in [x_col, y_col, color_col] if c and c in df.columns],
    }
    if color_col and color_col in df.columns:
        leg = alt.selection_point(fields=[color_col], bind="legend")
        enc_kwargs["color"] = alt.Color(f"{color_col}:N", title=color_col)
        enc_kwargs["opacity"] = alt.condition(leg, alt.value(0.95), alt.value(0.18))
        mark = alt.Chart(df, title=title).mark_line(point=True, strokeWidth=2.5).add_params(leg)
    else:
        stroke = PROVENANCE_BAR_COLORS.get(tag.upper(), "#15588A")
        mark = alt.Chart(df, title=title).mark_line(point=True, strokeWidth=2.5, color=stroke)
    chart = style_soft_altair(mark.encode(**enc_kwargs).interactive().properties(height=height))
    st.altair_chart(chart, width="stretch")
    st.caption("Interactive view: hover for exact values, drag/scroll to pan & zoom, click legend to toggle series, double-click to reset view.")


def scatter_chart(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    title: str,
    tag: str,
    x_label: str,
    y_label: str,
    x_unit: str = "",
    y_unit: str = "",
    color_col: str | None = None,
    tooltip_cols: list[str] | None = None,
    height: int = 360,
    selectable_key: str | None = None,
):
    """Render an interactive Soft-UI Altair scatter plot with legend click, zoom/pan, and point selection."""
    if df is None or df.empty or x_col not in df.columns or y_col not in df.columns:
        st.info(f"Chart `{title}` skipped: required data or columns unavailable.")
        return None
    st.markdown(f"{badge_html(tag)} **{esc(title)}**", unsafe_allow_html=True)
    x_title = _format_axis_label(x_label, x_unit)
    y_title = _format_axis_label(y_label, y_unit)
    tips = [c for c in (tooltip_cols or [x_col, y_col]) if c in df.columns]
    enc_kwargs = {
        "x": alt.X(f"{x_col}:Q", title=x_title),
        "y": alt.Y(f"{y_col}:Q", title=y_title),
        "tooltip": tips,
    }
    params = []
    if color_col and color_col in df.columns:
        leg = alt.selection_point(fields=[color_col], bind="legend")
        params.append(leg)
        enc_kwargs["color"] = alt.Color(f"{color_col}:N", title=color_col)
        enc_kwargs["opacity"] = alt.condition(leg, alt.value(0.85), alt.value(0.12))

    base = alt.Chart(df, title=title).mark_circle(size=55)
    if selectable_key:
        pick_fields = [c for c in (tips or [x_col, y_col]) if c in df.columns][:5]
        pick = alt.selection_point(name="pick", on="click", fields=pick_fields)
        params.append(pick)
        chart = style_soft_altair(base.add_params(*params).encode(**enc_kwargs).interactive().properties(height=height))
        ev = st.altair_chart(chart, width="stretch", key=selectable_key, on_select="rerun")
        st.caption("Interactive view: click any point to inspect details, click legend to highlight, drag/scroll to zoom, double-click to reset view.")
        return ev

    if params:
        base = base.add_params(*params)
    chart = style_soft_altair(base.encode(**enc_kwargs).interactive().properties(height=height))
    st.altair_chart(chart, width="stretch")
    st.caption("Interactive view: drag/scroll to zoom & pan, click legend to toggle series, double-click to reset view.")
    return None


def matplotlib_bar_chart(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    title: str,
    tag: str,
    x_label: str,
    y_label: str,
    x_unit: str = "",
    y_unit: str = "",
    color: str | None = None,
) -> None:
    """Render a Soft-UI Matplotlib bar chart using surface #E0E5EC and clean typography."""
    if df is None or df.empty or x_col not in df.columns or y_col not in df.columns:
        st.info(f"Chart `{title}` skipped: required data or columns unavailable.")
        return
    st.markdown(f"{badge_html(tag)} **{esc(title)}**", unsafe_allow_html=True)
    bar_color = color or PROVENANCE_BAR_COLORS.get(tag.upper(), "#15588A")
    fig, ax = plt.subplots(figsize=(8, 4))
    fig.patch.set_facecolor(NEUMO_TOKENS["surface"])
    ax.set_facecolor(NEUMO_TOKENS["surface"])
    ax.bar(df[x_col].astype(str), pd.to_numeric(df[y_col], errors="coerce").fillna(0), color=bar_color)
    ax.set_title(title, fontsize=11, fontweight="bold", color=NEUMO_TOKENS["text_primary"])
    ax.set_xlabel(_format_axis_label(x_label, x_unit), fontsize=10, color=NEUMO_TOKENS["text_primary"])
    ax.set_ylabel(_format_axis_label(y_label, y_unit), fontsize=10, color=NEUMO_TOKENS["text_primary"])
    ax.tick_params(axis="x", rotation=25, colors=NEUMO_TOKENS["text_secondary"])
    ax.tick_params(axis="y", colors=NEUMO_TOKENS["text_secondary"])
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    ax.spines["left"].set_color(NEUMO_TOKENS["dark_shadow"])
    ax.spines["bottom"].set_color(NEUMO_TOKENS["dark_shadow"])
    ax.grid(axis="y", linestyle="--", alpha=0.35, color="#A3B1C6")
    fig.tight_layout()
    st.pyplot(fig, width="stretch")
    plt.close(fig)


def render_chennai_stop_map(
    df: pd.DataFrame, title: str = "Chennai (MTC) Stop Coverage", tag: str = "ACTUAL"
) -> None:
    """Render a PyDeck ScatterplotLayer map from validated stop latitude/longitude columns."""
    req = {"stop_lat", "stop_lon"}
    if df is None or df.empty or not req.issubset(df.columns):
        st.info("Stop coordinates (`stop_lat`, `stop_lon`) unavailable for map rendering.")
        return
    valid = df.dropna(subset=["stop_lat", "stop_lon"]).copy()
    if valid.empty:
        st.info("No stops match the current filter selection.")
        return
    st.markdown(f"{badge_html(tag)} **{esc(title)}**", unsafe_allow_html=True)
    center_lat = float(valid["stop_lat"].mean())
    center_lon = float(valid["stop_lon"].mean())
    layer = pdk.Layer(
        "ScatterplotLayer",
        data=valid,
        get_position="[stop_lon, stop_lat]",
        get_fill_color=[21, 88, 138, 170],
        get_radius=95,
        pickable=True,
    )
    view = pdk.ViewState(latitude=center_lat, longitude=center_lon, zoom=10.5, pitch=0)
    tooltip = {
        "html": "<b>{stop_name}</b><br/>Routes serving stop: {routes_serving}",
        "style": {"backgroundColor": "#E0E5EC", "color": "#2F3550"},
    }
    st.pydeck_chart(
        pdk.Deck(layers=[layer], initial_view_state=view, tooltip=tooltip),
        width="stretch",
    )


def histogram_chart(
    df: pd.DataFrame,
    col: str,
    title: str,
    tag: str,
    x_label: str,
    x_unit: str = "",
    y_label: str = "Route Count",
    y_unit: str = "routes",
    bins: int = 25,
    upper_percentile_clip: float | None = None,
    height: int = 320,
) -> None:
    """Render an interactive Soft-UI pre-binned Altair histogram with title, axes, and units."""
    if df is None or df.empty or col not in df.columns:
        st.info(f"Histogram `{title}` skipped: column `{col}` unavailable.")
        return
    vals = pd.to_numeric(df[col], errors="coerce").dropna()
    if vals.empty:
        st.info(f"Histogram `{title}` has zero finite values for `{col}`.")
        return

    import numpy as np

    clipped_note = ""
    plot_vals = vals
    if upper_percentile_clip is not None and 0 < upper_percentile_clip < 100 and len(vals) > 10:
        cap = float(np.percentile(vals, upper_percentile_clip))
        plot_vals = vals[vals <= cap]
        if len(plot_vals) < len(vals):
            clipped_note = f" (visualized <= {upper_percentile_clip:.0f}th pct `{cap:.1f}`)"

    counts, edges = np.histogram(plot_vals, bins=min(bins, max(5, int(plot_vals.nunique()))))
    hist_df = pd.DataFrame(
        {
            "bin_start": [round(float(edges[i]), 2) for i in range(len(counts))],
            "bin_end": [round(float(edges[i + 1]), 2) for i in range(len(counts))],
            "bin_range": [f"{edges[i]:.1f}–{edges[i + 1]:.1f}" for i in range(len(counts))],
            "count": counts.astype(int),
        }
    )

    st.markdown(f"{badge_html(tag)} **{esc(title)}{esc(clipped_note)}**", unsafe_allow_html=True)
    x_title = _format_axis_label(x_label, x_unit)
    y_title = _format_axis_label(y_label, y_unit)
    fill = PROVENANCE_BAR_COLORS.get(tag.upper(), "#15588A")
    chart = style_soft_altair(
        alt.Chart(hist_df, title=title)
        .mark_bar(color=fill, cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
        .encode(
            x=alt.X("bin_range:N", sort=None, title=x_title, axis=alt.Axis(labelAngle=-35)),
            y=alt.Y("count:Q", title=y_title),
            tooltip=["bin_range", "count"],
        )
        .properties(height=height)
    )
    st.altair_chart(chart, width="stretch")


def boxplot_chart(
    df: pd.DataFrame,
    category_col: str,
    value_col: str,
    title: str,
    tag: str,
    x_label: str,
    y_label: str,
    y_unit: str = "",
    height: int = 340,
) -> None:
    """Render an interactive Soft-UI quantile box-and-whisker chart by category."""
    if df is None or df.empty or category_col not in df.columns or value_col not in df.columns:
        st.info(f"Box plot `{title}` skipped: required data or columns unavailable.")
        return
    clean = df[[category_col, value_col]].copy()
    clean[value_col] = pd.to_numeric(clean[value_col], errors="coerce")
    clean = clean.dropna(subset=[category_col, value_col])
    if clean.empty:
        st.info(f"Box plot `{title}` has zero finite values.")
        return

    stats = (
        clean.groupby(category_col, as_index=False)[value_col]
        .agg(
            count="count",
            min="min",
            q25=lambda s: float(s.quantile(0.25)),
            median="median",
            q75=lambda s: float(s.quantile(0.75)),
            p95=lambda s: float(s.quantile(0.95)),
            max="max",
        )
    )
    for c in ["min", "q25", "median", "q75", "p95", "max"]:
        stats[c] = stats[c].round(2)

    st.markdown(f"{badge_html(tag)} **{esc(title)}**", unsafe_allow_html=True)
    y_title = _format_axis_label(y_label, y_unit)
    accent_fill = PROVENANCE_BAR_COLORS.get(tag.upper(), "#15588A")

    whisker = (
        alt.Chart(stats)
        .mark_rule(color=NEUMO_TOKENS["text_secondary"], strokeWidth=1.5)
        .encode(
            x=alt.X(f"{category_col}:N", title=x_label),
            y=alt.Y("min:Q", title=y_title),
            y2="p95:Q",
            tooltip=[category_col, "count", "min", "q25", "median", "q75", "p95", "max"],
        )
    )
    box = (
        alt.Chart(stats)
        .mark_bar(size=22, color="#93B7D6", stroke=accent_fill, cornerRadius=4)
        .encode(
            x=alt.X(f"{category_col}:N", title=x_label),
            y="q25:Q",
            y2="q75:Q",
            tooltip=[category_col, "count", "min", "q25", "median", "q75", "p95", "max"],
        )
    )
    med = (
        alt.Chart(stats)
        .mark_tick(color=NEUMO_TOKENS["text_primary"], thickness=2.5, size=22)
        .encode(
            x=alt.X(f"{category_col}:N", title=x_label),
            y="median:Q",
        )
    )
    chart = style_soft_altair(
        (whisker + box + med).properties(
            title=f"{title} (Whiskers show Min–95th pct; Tooltip includes Max)",
            height=height,
        )
    )
    st.altair_chart(chart, width="stretch")


def heatmap_chart(
    corr_matrix: pd.DataFrame,
    title: str,
    tag: str,
    x_label: str = "Numerical Model Feature",
    y_label: str = "Numerical Model Feature",
    height: int = 420,
) -> None:
    """Render an interactive Soft-UI correlation heatmap with exact coefficient labels."""
    if corr_matrix is None or corr_matrix.empty:
        st.info(f"Correlation heatmap `{title}` skipped: matrix empty.")
        return

    st.markdown(f"{badge_html(tag)} **{esc(title)}**", unsafe_allow_html=True)
    melted = (
        corr_matrix.reset_index()
        .melt(id_vars="index", var_name="feature_x", value_name="corr")
        .rename(columns={"index": "feature_y"})
    )
    melted["corr"] = pd.to_numeric(melted["corr"], errors="coerce").round(2)

    base = alt.Chart(melted, title=title).encode(
        x=alt.X("feature_x:N", title=x_label, sort=None),
        y=alt.Y("feature_y:N", title=y_label, sort=None),
    )
    rects = base.mark_rect().encode(
        color=alt.Color("corr:Q", scale=alt.Scale(scheme="redblue", domain=[-1, 1]), title="Corr"),
        tooltip=["feature_x", "feature_y", "corr"],
    )
    text = base.mark_text(fontSize=11).encode(
        text=alt.Text("corr:Q", format=".2f"),
        color=alt.condition("abs(datum.corr) > 0.50", alt.value("white"), alt.value(NEUMO_TOKENS["text_primary"])),
    )
    st.altair_chart(style_soft_altair((rects + text).properties(height=height)), width="stretch")
