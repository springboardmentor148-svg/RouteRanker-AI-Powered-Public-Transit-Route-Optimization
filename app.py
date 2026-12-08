"""RouteRanker Module 7 Streamlit application entry point."""
from __future__ import annotations

import streamlit as st

from config import APP_ICON, APP_TITLE
from modules.app_shell import run_dashboard
from modules.intro_page import render_intro_gate


st.set_page_config(
    page_title=f"{APP_TITLE} | Module 7",
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

render_intro_gate()
run_dashboard()
