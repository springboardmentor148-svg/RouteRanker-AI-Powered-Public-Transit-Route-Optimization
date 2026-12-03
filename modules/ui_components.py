"""
Reusable Soft-UI (Neumorphic) components for RouteRanker (Module 7).

Centralizes result-type pills, city-role badges, section headers with usage hints,
raised cards, metric cards with tooltips, provenance legend cards, and friendly
empty states with reset-filter buttons so pages do not duplicate raw HTML.
"""

from __future__ import annotations

import html
from typing import Iterable

import pandas as pd
import streamlit as st

from modules.styles import NEUMO_TOKENS, RESULT_TAG_META

UNSEEN_CITY_ID = "chennai"


def safe_str(val: object, default: str = "") -> str:
    """Convert scalar possibly holding pandas.NA/NaN/None safely into string."""
    if val is None or bool(pd.isna(val)):
        return default
    text = str(val).strip()
    return default if not text or text.lower() in {"nan", "<na>", "none"} else text


def safe_float(val: object, default: float = 0.0) -> float:
    """Convert scalar possibly holding pandas.NA/NaN/None safely into float."""
    if val is None or bool(pd.isna(val)):
        return default
    try:
        return float(val)
    except (TypeError, ValueError):
        return default

PAGE_ITEMS: list[tuple[str, str]] = [
    ("home", "Home"),
    ("dataset_overview", "Dataset Overview"),
    ("eda", "EDA"),
    ("route_analysis", "Route Analysis"),
    ("clustering", "Clustering Results"),
    ("predictions", "Model Predictions"),
    ("optimization", "Route Optimization"),
    ("metrics_comparison", "Metrics Comparison"),
    ("about", "About"),
]

PAGE_KEYS: list[str] = [k for k, _ in PAGE_ITEMS]
PAGE_LABELS: dict[str, str] = dict(PAGE_ITEMS)

PAGE_ICONS: dict[str, str] = {
    "Home": "🏠",
    "Dataset Overview": "🗂️",
    "EDA": "📊",
    "Route Analysis": "🚌",
    "Clustering Results": "🧩",
    "Model Predictions": "🎯",
    "Route Optimization": "🛠️",
    "Metrics Comparison": "⚖️",
    "About": "ℹ️",
}

PAGE_DESCRIPTIONS: dict[str, str] = {
    "Dataset Overview": "Explore schemas, missingness audits, filters, GTFS sources, and upload CSVs.",
    "EDA": "Inspect distributions, 24h normalized shares, correlations, outliers, and maps.",
    "Route Analysis": "Search/sort routes, inspect hourly profiles, and compare corridors side by side.",
    "Clustering Results": "Review K-Means archetypes, DBSCAN noise, and unseen Chennai projections.",
    "Model Predictions": "Inspect Module 5 RF/XGBoost scores, target audit, and Chennai cluster summary.",
    "Route Optimization": "Triage 440 flagged Chennai routes across merge, split, and frequency queues.",
    "Metrics Comparison": "Compare Baseline [ACTUAL] vs. isolated schedules [SIMULATED] & export CSVs.",
    "About": "Read methodology, pinned runtime dependencies, GTFS sources, and limitations.",
}


SHARED_SCOPE_OPTIONS: list[str] = ["All Cities", "Training Cities (8)", "Unseen: Chennai MTC"]


def init_widget_from_persisted(persist_key: str, widget_key: str, default_val):
    """Initialize or sync a widget's session key from its cross-page persisted value."""
    if persist_key not in st.session_state:
        st.session_state[persist_key] = default_val
    target_val = st.session_state[persist_key]
    if st.session_state.get(widget_key) != target_val:
        st.session_state[widget_key] = target_val
    return st.session_state[widget_key]


def save_persisted_widget(persist_key: str, widget_key: str) -> None:
    """Persist a widget's value into cross-page session state on change."""
    val = st.session_state.get(widget_key)
    if val is not None:
        st.session_state[persist_key] = val


def resolve_page_key(page_ref: object) -> str:
    """Resolve an internal page key, display label, or legacy emoji label to a canonical page key."""
    text = safe_str(page_ref, "")
    if not text:
        return "home"
    if text in PAGE_LABELS:
        return text
    lower = text.lower()
    for key, label in PAGE_ITEMS:
        icon = PAGE_ICONS.get(label, "")
        if lower == label.lower() or (icon and text == f"{icon}  {label}") or lower.endswith(label.lower()):
            return key
    return "home"


def nav_label(page_ref: str) -> str:
    """Return the plain text sidebar navigation label (no emoji) for a page key or title."""
    key = resolve_page_key(page_ref)
    return PAGE_LABELS.get(key, "Home")


def page_from_nav_label(label: str) -> str:
    """Resolve any sidebar label or key back to its canonical display title."""
    return PAGE_LABELS[resolve_page_key(label)]


def navigate_to(page_ref: str, toast_msg: str | None = None) -> None:
    """Switch the synced sidebar navigation page key safely from a button callback."""
    key = resolve_page_key(page_ref)
    st.session_state["nav_page"] = key
    if toast_msg:
        label = PAGE_LABELS[key]
        st.toast(toast_msg, icon=PAGE_ICONS.get(label))


def render_sidebar_brand() -> None:
    """Render the compact top-aligned RouteRanker sidebar brand with inline SVG mark."""
    st.markdown(
        """
        <div class="rr-brand">
          <div class="rr-brand-row">
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" aria-hidden="true">
              <rect x="2" y="3" width="20" height="15" rx="4" stroke="#4F6BED" stroke-width="2.2"/>
              <path d="M2 12H22" stroke="#4F6BED" stroke-width="1.8"/>
              <circle cx="7" cy="15.5" r="1.4" fill="#364FC7"/>
              <circle cx="17" cy="15.5" r="1.4" fill="#364FC7"/>
              <path d="M7 18V21M17 18V21" stroke="#2F3550" stroke-width="2" stroke-linecap="round"/>
            </svg>
            <span class="rr-brand-title">RouteRanker</span>
          </div>
          <div class="rr-brand-sub">Scheduled Transit Supply Analytics</div>
          <div class="rr-divider"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def esc(text: object) -> str:
    """Safely HTML-escape any raw GTFS/model string before HTML embedding."""
    return html.escape("" if text is None else str(text), quote=True)


def result_tag(result_type: str, custom_label: str | None = None) -> str:
    """
    Return an accessible raised pill badge with BOTH symbol + text label + color
    for ACTUAL / PREDICTED / ESTIMATED / SIMULATED / PIPELINE.
    """
    raw = str(result_type).strip().upper()
    key = "ACTUAL"
    for candidate in ("SIMULATED", "ESTIMATED", "PREDICTED", "PIPELINE", "ACTUAL"):
        if candidate in raw:
            key = candidate
            break
    meta = RESULT_TAG_META[key]
    label_txt = esc(custom_label or raw or key)
    return (
        f"<span class='rr-pill' style='color:{meta['color']};' "
        f"title='{esc(meta['desc'])}'>"
        f"<span aria-hidden='true'>{meta['symbol']}</span> {label_txt}</span>"
    )


def city_badge(city_name: str) -> str:
    """Return a raised city-role pill with symbol + text (TRAINING vs UNSEEN)."""
    c_low = str(city_name).strip().lower()
    if c_low in {"chennai", "chennai (mtc)", "chennai mtc", "unseen"}:
        return (
            "<span class='rr-pill' style='color:#8F1D24;' "
            "title='Held-out unseen city evaluated out-of-sample in Module 6'>"
            "<span aria-hidden='true'>◈</span> UNSEEN CITY: Chennai MTC</span>"
        )
    return (
        "<span class='rr-pill' style='color:#1E4E79;' "
        "title='Included in the 8-city training and validation corpus (Modules 1-5)'>"
        "<span aria-hidden='true'>▣</span> TRAINING CITY</span>"
    )


def neumorphic_card(title: str, body: str, tags: Iterable[str] | None = None) -> None:
    """Render a raised Neumorphic card with optional result-type pill tags."""
    pills = " ".join(result_tag(t) for t in (tags or []))
    st.markdown(
        f"""
        <div class="rr-card">
          <div class="rr-card-title">{esc(title)} {pills}</div>
          <div class="rr-card-body">{body}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def metric_card(
    col,
    label: str,
    value: str,
    delta: str | None = None,
    result_type: str = "ACTUAL",
    help_text: str | None = None,
) -> None:
    """Render a raised st.metric card paired with an explicit result_tag badge and tooltip."""
    with col:
        st.markdown(result_tag(result_type), unsafe_allow_html=True)
        st.metric(
            label=label,
            value=value,
            delta=delta,
            help=help_text or f"Provenance: {result_type} — {RESULT_TAG_META.get(result_type, RESULT_TAG_META['ACTUAL'])['desc']}",
        )


def section_header(
    title: str,
    subtitle: str = "",
    tags: Iterable[str] = ("ACTUAL",),
    usage_hint: str = "",
) -> None:
    """Render a standardized page header with provenance pills and a one-line usage hint."""
    pills = " ".join(result_tag(t) for t in tags)
    st.markdown(f"# {esc(title)} {pills}", unsafe_allow_html=True)
    if subtitle:
        st.caption(subtitle)
    if usage_hint:
        st.markdown(
            f"<div class='rr-card' style='padding:10px 16px;margin-bottom:12px;'>"
            f"<span style='font-weight:700;color:{NEUMO_TOKENS['accent_text']};'>How to use this page:</span> "
            f"<span style='color:{NEUMO_TOKENS['text_primary']};font-size:0.90rem;'>{esc(usage_hint)}</span>"
            f"</div>",
            unsafe_allow_html=True,
        )


def provenance_legend_card() -> None:
    """Render the persistent raised result-type legend & scheduled-supply guardrail."""
    pills_html = " ".join(
        f"{result_tag(k)} <span style='font-size:0.86rem;color:{NEUMO_TOKENS['text_primary']};margin-right:10px;'>{esc(v['desc'])}</span>"
        for k, v in RESULT_TAG_META.items()
        if k != "PIPELINE"
    )
    st.markdown(
        f"""
        <div class="rr-card" style="padding:12px 16px;margin-bottom:14px;">
          <div style="font-size:0.78rem;font-weight:700;letter-spacing:0.04em;color:{NEUMO_TOKENS['text_secondary']};margin-bottom:6px;">
            RESULT-TYPE LEGEND &amp; SCHEDULE-ONLY GUARDRAIL
          </div>
          <div style="line-height:1.9;">{pills_html}</div>
          <div style="font-size:0.86rem;color:{NEUMO_TOKENS['text_secondary']};margin-top:6px;">
            <b style="color:{NEUMO_TOKENS['text_primary']};">Scheduled Service Only:</b> GTFS records reflect planned bus supply —
            zero passenger counts, demand, or capacity telemetry exist. Clusters group routes with similar scheduled features
            (not efficiency ratings); flagged items are strictly <i>candidates for further investigation</i>.
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_empty_state(
    message: str = "No routes match these filters.",
    reset_keys: list[str] | None = None,
    button_key: str = "reset_filters_btn",
) -> None:
    """Show a friendly empty-filter card with an optional Reset filters action button."""
    st.info(f"**Empty Selection:** {message}")
    if reset_keys:
        if st.button("Reset filters", key=button_key, help="Clear or reset active filter controls to default."):
            for k in reset_keys:
                if k in st.session_state:
                    del st.session_state[k]
            st.toast("Filters reset", icon="🔄")
            st.rerun()


def render_how_to_read(title: str, tips: list[str]) -> None:
    """Render a compact guided-help expander ('How to read this page')."""
    with st.expander(f"How to read {title}"):
        for tip in tips:
            st.markdown(f"- {tip}")


def render_quick_tour_expander() -> None:
    """Render an optional 3-step Quick Tour expander explaining badges on Home."""
    with st.expander("Quick tour: How to read result-type pills and city badges (3 steps)"):
        st.markdown(
            """
            1. **Check the Dataset Role Badge (`▣ TRAINING CITY` vs. `◈ UNSEEN CITY: Chennai MTC`):**
               Models and scalers were fitted on the **8 training cities** only; **Chennai (MTC)** metrics
               come from frozen out-of-sample inference (Module 6).
            2. **Read the Result-Type Pill (`◉ ACTUAL`, `≈ ESTIMATED`, `◆ PREDICTED`, `⟳ SIMULATED`):**
               Hover over any pill to inspect its definition. `route_length_km` is tagged `ESTIMATED`
               where `shapes.txt` was absent in raw GTFS feeds.
            3. **Remember Supply-Only Scope:**
               GTFS feeds describe planned timetables with zero ridership or capacity data. Clusters group
               routes with similar scheduled attributes, and flagged rows are strictly **candidates for further investigation**.
            """
        )


def _format_route_detail_body(row: pd.Series) -> str:
    """Format standardized HTML details for the shared Route Detail Card."""
    rid = esc(safe_str(row.get("route_id"), "N/A"))
    short_n = esc(safe_str(row.get("route_short_name"), "—"))
    long_n = esc(safe_str(row.get("route_long_name"), "—"))
    trips = int(row["trip_count"]) if pd.notna(row.get("trip_count")) else 0
    stops = int(row["stop_count"]) if pd.notna(row.get("stop_count")) else "N/A"
    len_km = f"{float(row['route_length_km']):.2f} km" if pd.notna(row.get("route_length_km")) else (
        f"{float(row['route_length_km_ESTIMATE']):.2f} km" if pd.notna(row.get("route_length_km_ESTIMATE")) else "N/A"
    )
    hw = f"{float(row['median_headway_min']):.1f} min" if pd.notna(row.get("median_headway_min")) else "N/A"
    span = f"{float(row['service_span_hours']):.1f} h" if pd.notna(row.get("service_span_hours")) else "N/A"

    km_val = safe_str(row.get("kmeans_cluster_MODEL_PREDICTION", row.get("cluster_label")), "N/A")
    km_dist = row.get("dist_to_centroid_MODEL_PREDICTION")
    km_dist_str = f" (centroid dist: {float(km_dist):.3f})" if pd.notna(km_dist) else ""

    db_val = safe_str(row.get("dbscan_cluster_MODEL_PREDICTION"), "N/A")
    flags = esc(safe_str(row.get("triggered_indicators"), "None flagged"))

    return (
        f"<b>Route ID:</b> <code>{rid}</code> &nbsp;|&nbsp; <b>Short:</b> {short_n} &nbsp;|&nbsp; <b>Corridor:</b> {long_n}<br/>"
        f"<b>Scheduled Trips {result_tag('ACTUAL')}:</b> {trips:,} &nbsp;|&nbsp; "
        f"<b>Stops {result_tag('ACTUAL')}:</b> {stops} &nbsp;|&nbsp; "
        f"<b>Length {result_tag('ESTIMATED')}:</b> {len_km} &nbsp;|&nbsp; "
        f"<b>Headway {result_tag('ACTUAL')}:</b> {hw} &nbsp;|&nbsp; <b>Span:</b> {span}<br/>"
        f"<b>K-Means {result_tag('PREDICTED')}:</b> {esc(km_val)}{km_dist_str} &nbsp;|&nbsp; "
        f"<b>DBSCAN {result_tag('PREDICTED')}:</b> {esc(db_val)}<br/>"
        f"<b>Investigation / Quality Flags:</b> {flags}"
    )


def render_route_detail_card(
    row: pd.Series,
    key_prefix: str = "shared_route",
    allow_dialog: bool = True,
) -> None:
    """
    Render the consistent, shared Route Detail Card everywhere a route is inspected
    (inline raised Neumorphic card + optional @st.dialog pop-out button).
    """
    city_str = str(row.get("city", "chennai"))
    rid = str(row.get("route_id", ""))
    body_html = _format_route_detail_body(row)

    st.markdown(
        f"""
        <div class="rr-card">
          <div class="rr-card-title">
            Shared Route Detail Card — <code>{esc(rid)}</code> &nbsp; {city_badge(city_str)}
          </div>
          <div class="rr-card-body">{body_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if allow_dialog and hasattr(st, "dialog"):
        if st.button(
            f"Open Detail Dialog ({rid})",
            key=f"{key_prefix}_dlg_btn_{rid}",
            help="Open the full linked route summary in a pop-up dialog.",
        ):
            @st.dialog(f"Route Detail: {rid}")
            def _show_route_dialog() -> None:
                st.markdown(city_badge(city_str), unsafe_allow_html=True)
                st.markdown(body_html, unsafe_allow_html=True)
                periods = {
                    "Morning (06–11)": row.get("trips_morning"),
                    "Afternoon (12–16)": row.get("trips_afternoon"),
                    "Evening (17–21)": row.get("trips_evening"),
                    "Night (22–05)": row.get("trips_night"),
                }
                if any(pd.notna(v) for v in periods.values()):
                    st.markdown("**Scheduled Trips by Period (`ACTUAL`):**")
                    st.dataframe(
                        pd.DataFrame(
                            [{"Period": k, "Scheduled Trips": 0 if pd.isna(v) else int(v)} for k, v in periods.items()]
                        ),
                        width="stretch",
                        hide_index=True,
                    )
            _show_route_dialog()
