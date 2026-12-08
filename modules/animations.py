"""Optional local Jitter assets with lightweight, accessible visual fallbacks."""
from __future__ import annotations

from pathlib import Path

import streamlit as st

from config import ANIMATION_ASSETS


def show_motion(root: Path, asset_key: str, enabled: bool = True, caption: str = "Decorative motion") -> None:
    """Use a local export when present; otherwise show a CSS-only decoration."""
    if not enabled:
        st.markdown('<div class="rr-motion"><div class="rr-motion-label">Motion is off</div></div>', unsafe_allow_html=True)
        return
    relative = ANIMATION_ASSETS.get(asset_key)
    asset = root / relative if relative else None
    if asset is not None and asset.is_file():
        if asset.suffix.casefold() == ".mp4":
            st.video(str(asset), loop=True, autoplay=True, muted=True, subtitles=None)
        else:
            st.image(str(asset), caption=caption, use_container_width=True)
        return
    st.markdown(
        f'<div class="rr-motion" role="img" aria-label="Decorative route-inspired visual. It contains no data." aria-hidden="true">'
        f'<div class="rr-motion-label">{caption} · CSS fallback</div></div>',
        unsafe_allow_html=True,
    )
