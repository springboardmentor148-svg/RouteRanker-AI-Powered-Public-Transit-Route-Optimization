"""One-time cinematic bus intro gate for the existing Streamlit dashboard."""
from __future__ import annotations

from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components


_INTRO_FRONTEND = Path(__file__).resolve().parents[1] / "assets" / "route_ranker_intro"
_bus_intro = components.declare_component(
    "route_ranker_cinematic_bus_intro",
    path=str(_INTRO_FRONTEND),
)


def render_intro_gate() -> None:
    """Show the intro once per Streamlit browser session, then yield to app.py."""
    if st.session_state.get("rr_intro_completed", False):
        return

    # Keep the first screen immersive; the original dashboard chrome is restored
    # automatically when the intro component sets its value and Streamlit reruns.
    st.markdown(
        """
        <style>
          [data-testid="stHeader"], [data-testid="stToolbar"],
          [data-testid="stDecoration"], [data-testid="stStatusWidget"],
          [data-testid="stSidebar"], footer { display:none !important; }
          .stApp, [data-testid="stAppViewContainer"], section.main,
          section.main > div, .main .block-container {
            margin:0 !important; padding:0 !important; max-width:none !important;
          }
          [data-testid="stMainBlockContainer"] { padding:0 !important; max-width:none !important; }
          .stApp { overflow:hidden; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    action = _bus_intro(key="rr_cinematic_bus_intro", default=False)
    if action == "enter":
        st.session_state["rr_intro_completed"] = True
        st.rerun()

    # The dashboard renderer is intentionally not called until the component
    # finishes its departure animation and sends the enter event.
    st.stop()
