"""Shared visual components for all dashboard sections."""
from __future__ import annotations

from typing import Iterable

import pandas as pd
import streamlit as st

from config import PALETTE


def apply_app_styles(motion_enabled: bool = True) -> None:
    motion_rule = "" if motion_enabled else "* { animation:none !important; transition:none !important; scroll-behavior:auto !important; }"
    st.markdown(
        f"""
        <style>
        :root {{ --rr-bg:{PALETTE['background']}; --rr-surface:{PALETTE['surface']}; --rr-primary:{PALETTE['primary']}; --rr-cyan:{PALETTE['cyan']}; }}
        .stApp {{ background: radial-gradient(ellipse at 10% 0%, #15224b 0%, var(--rr-bg) 55%); }}
        [data-testid="stSidebar"] {{ background: linear-gradient(180deg, #101a38 0%, #0d1530 100%); border-right:1px solid #243257; }}
        h1, h2, h3 {{ letter-spacing:-.025em; }}
        .rr-eyebrow {{ color:{PALETTE['cyan']}; text-transform:uppercase; letter-spacing:.16em; font-size:.72rem; font-weight:750; margin-bottom:.45rem; }}
        .rr-subtitle {{ color:{PALETTE['muted']}; margin-top:-.45rem; }}
        .rr-card {{ background:linear-gradient(145deg, rgba(27,34,56,.94), rgba(17,27,58,.94)); border:1px solid #28365d; border-radius:18px; padding:1.05rem 1.15rem; box-shadow:0 14px 35px rgba(2,8,25,.20); }}
        .rr-card-label {{ color:{PALETTE['muted']}; font-size:.82rem; margin-bottom:.25rem; }}
        .rr-card-value {{ color:{PALETTE['text']}; font-size:1.72rem; font-weight:720; line-height:1.2; }}
        .rr-chip {{ display:inline-block; padding:.25rem .6rem; border-radius:999px; border:1px solid #30416f; color:{PALETTE['muted']}; font-size:.76rem; margin:.12rem .22rem .12rem 0; }}
        .rr-status {{ display:inline-block; padding:.25rem .62rem; border-radius:999px; font-size:.75rem; font-weight:700; background:rgba(34,211,238,.12); color:{PALETTE['cyan']}; border:1px solid rgba(34,211,238,.3); }}
        .rr-ticket {{ border-left:3px solid {PALETTE['cyan']}; background:linear-gradient(135deg,#111b3a,#192548); border-radius:12px; padding:.9rem 1.1rem; }}
        .rr-table-wrap {{ border:1px solid #28365d; border-radius:12px; overflow:auto; background:rgba(17,27,58,.66); }}
        .rr-static-table {{ border-collapse:collapse; width:100%; color:{PALETTE['text']}; font-size:.82rem; }}
        .rr-static-table th {{ position:sticky; top:0; z-index:1; background:#1b294e; color:{PALETTE['cyan']}; text-align:left; }}
        .rr-static-table th, .rr-static-table td {{ padding:.5rem .65rem; border-bottom:1px solid #28365d; white-space:nowrap; }}
        .rr-motion {{ position:relative; overflow:hidden; min-height:72px; border-radius:18px; border:1px solid #26365f; background:linear-gradient(105deg,rgba(47,107,255,.18),rgba(34,211,238,.09),rgba(34,197,94,.06)); }}
        .rr-motion:before {{ content:''; position:absolute; inset:-70% -20%; background:linear-gradient(110deg,transparent 42%,rgba(34,211,238,.18) 50%,transparent 58%); animation:rr-sweep 9s linear infinite; }}
        .rr-motion:after {{ content:''; position:absolute; width:42%; height:2px; left:-45%; top:50%; background:linear-gradient(90deg,transparent,{PALETTE['cyan']},transparent); box-shadow:0 0 14px {PALETTE['cyan']}; animation:rr-line 8s ease-in-out infinite; }}
        @keyframes rr-sweep {{ from {{ transform:translateX(-16%); }} to {{ transform:translateX(16%); }} }}
        @keyframes rr-line {{ 0% {{ left:-45%; }} 80%,100% {{ left:105%; }} }}
        .rr-motion-label {{ position:relative; z-index:1; padding:1.45rem 1.1rem; color:#c4d2f2; font-size:.8rem; }}
        {motion_rule}
        div.stButton > button {{ border-radius:10px; transition:transform .15s ease, box-shadow .15s ease; }}
        div.stButton > button:hover {{ transform:translateY(-1px); box-shadow:0 0 0 1px rgba(34,211,238,.38),0 6px 20px rgba(47,107,255,.16); }}
        @media (prefers-reduced-motion: reduce) {{ *, *::before, *::after {{ animation-duration:.01ms !important; animation-iteration-count:1 !important; transition-duration:.01ms !important; scroll-behavior:auto !important; }} }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_header(title: str, subtitle: str, eyebrow: str = "ROUTERANKER / MODULE 7") -> None:
    st.markdown(f'<div class="rr-eyebrow">{eyebrow}</div>', unsafe_allow_html=True)
    st.title(title)
    st.markdown(f'<div class="rr-subtitle">{subtitle}</div>', unsafe_allow_html=True)


def metric_cards(items: Iterable[tuple[str, object, str | None]]) -> None:
    items = list(items)
    if not items:
        return
    columns = st.columns(len(items))
    for column, (label, value, delta) in zip(columns, items):
        with column:
            st.markdown('<div class="rr-card">', unsafe_allow_html=True)
            st.metric(label, value, delta=delta, border=False)
            st.markdown('</div>', unsafe_allow_html=True)


def actual_badge() -> None:
    st.markdown('<span class="rr-status">Actual • saved dataset/output</span>', unsafe_allow_html=True)


def render_chart(figure, key: str | None = None) -> None:
    if figure is None:
        st.info("There is not enough valid data to draw this chart.")
    else:
        st.plotly_chart(figure, width="stretch", key=key, config={"displaylogo": False, "responsive": True})


def render_table(frame: pd.DataFrame, *, height: int = 420, key: str | None = None) -> None:
    if frame is None or frame.empty:
        st.info("No rows match the current selection.")
        return
    try:
        st.dataframe(frame, width="stretch", height=height, hide_index=True, key=key)
    except (ImportError, OSError):
        # Streamlit's native table needs PyArrow. Some managed Windows policies
        # block its wheel DLLs; retain page usability with a safe static preview.
        st.caption("Interactive table support is unavailable in this Python environment; showing a preview. Use the page download for the full CSV.")
        preview = frame.head(700).to_html(index=False, border=0, classes="rr-static-table", escape=True)
        st.markdown(
            f'<div class="rr-table-wrap" style="max-height:{int(height)}px">{preview}</div>',
            unsafe_allow_html=True,
        )


def download_csv(frame: pd.DataFrame, label: str, filename: str, key: str) -> None:
    if frame is None or frame.empty:
        st.caption("There are no rows to download.")
        return
    st.download_button(label, frame.to_csv(index=False).encode("utf-8-sig"), filename, "text/csv", key=key)
