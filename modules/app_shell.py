"""Streamlit shell: shared loading, sidebar filters, and nine-section routing."""
from __future__ import annotations

import streamlit as st

from config import APP_SUBTITLE, PALETTE, SECTIONS
from modules.dashboard_pages import PAGE_RENDERERS
from modules.data_loader import load_dashboard_data
from modules.ui_components import apply_app_styles


def run_dashboard() -> None:
    with st.spinner("Loading the saved RouteRanker data and model outputs…"):
        try:
            data = load_dashboard_data()
        except Exception as exc:
            st.error(f"RouteRanker could not be opened: {exc}")
            st.info("Open the ROUT folder in VS Code or set ROUTERANKER_ROOT to its absolute path.")
            st.stop()

    with st.sidebar:
        st.markdown("### 🚌 RouteRanker")
        st.caption(APP_SUBTITLE)
        page = st.radio("Dashboard", SECTIONS, key="rr_navigation", label_visibility="collapsed")
        st.divider()
        cities = sorted(data.routes["city"].dropna().astype(str).unique().tolist()) if "city" in data.routes else []
        city_options = ["All cities", *cities]
        city = st.selectbox("City", city_options, key="rr_city")
        query = st.text_input("Find a route", placeholder="Route ID or name", key="rr_route_search")
        animation_enabled = st.toggle("Animations on/off", value=True, key="rr_motion_toggle", help="Turn off CSS/Jitter decorations. Data charts remain unchanged.")
        st.divider()
        st.caption("Data describes scheduled service, not passenger demand or ridership.")
        st.caption(f"Project folder: `{data.root.name}`")

    apply_app_styles(animation_enabled)

    if data.warnings:
        with st.expander(f"Data and artifact notes ({len(data.warnings)})", expanded=False):
            for message in data.warnings:
                st.warning(message)

    filters = {"city": city, "query": query, "animation_enabled": animation_enabled}
    renderer = PAGE_RENDERERS.get(page)
    if renderer is None:
        st.error("This dashboard section is not configured.")
    else:
        renderer(data, filters)
