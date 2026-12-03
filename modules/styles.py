"""
Centralized Neumorphic ("Soft UI") design tokens and Streamlit 1.67.0 CSS stylesheet.

Palette & WCAG 2.1 AA contrast ratios against base surface #E0E5EC:
- Primary text (#2F3550):   9.50:1  (AAA normal & large text)
- Secondary text (#5B6482): 4.62:1  (AA normal text >= 4.5:1; kept at >= 14px)
- Accent focus/UI (#4F6BED): 3.56:1 (AA UI components / focus rings >= 3:1)
- Accent text (#364FC7):    5.35:1  (AA text links, active nav text, button labels)
Note: #4F6BED is reserved strictly for non-text focus rings, active borders, and
slider accents because 3.56:1 is below 4.5:1 for small text; #364FC7 is used for text.
"""

from __future__ import annotations

import streamlit as st

# Single source of truth for Soft UI design tokens
NEUMO_TOKENS: dict[str, str] = {
    "surface": "#E0E5EC",
    "surface_soft": "#E6EBF1",
    "light_shadow": "#FFFFFF",
    "dark_shadow": "#A3B1C6",
    "text_primary": "#2F3550",
    "text_secondary": "#5B6482",
    "accent": "#4F6BED",
    "accent_text": "#364FC7",
    "font_family": '"Segoe UI", system-ui, -apple-system, Roboto, sans-serif',
    "radius_sm": "12px",
    "radius_md": "18px",
    "radius_lg": "22px",
}

# Accessible, color-blind-friendly tag styles (color + distinct symbol + >= 5.4:1 contrast on #E0E5EC)
RESULT_TAG_META: dict[str, dict[str, str]] = {
    "ACTUAL": {
        "symbol": "◉",
        "color": "#15588A",
        "desc": "Directly observed from published GTFS schedules, stops, or trip counts.",
    },
    "PREDICTED": {
        "symbol": "◆",
        "color": "#5A308C",
        "desc": "Model output (K-Means, DBSCAN, or Module 5 RF/XGBoost validation).",
    },
    "ESTIMATED": {
        "symbol": "≈",
        "color": "#8F4500",
        "desc": "Approximated where GTFS shapes.txt is absent (stop-chord distance km).",
    },
    "SIMULATED": {
        "symbol": "⟳",
        "color": "#0A614F",
        "desc": "What-if scenario computed on isolated copies of scheduled routes.",
    },
    "PIPELINE": {
        "symbol": "⚙",
        "color": "#364FC7",
        "desc": "Frozen preprocessing artifact fitted strictly on training split.",
    },
}

CHART_PALETTE: list[str] = [
    "#15588A",  # ACTUAL blue
    "#8F4500",  # ESTIMATED orange
    "#5A308C",  # PREDICTED purple
    "#0A614F",  # SIMULATED teal
    "#364FC7",  # Accent indigo
    "#8F1D24",  # Unseen crimson
    "#0369A1",  # Sky dark
    "#48506B",  # Slate
    "#9A3412",  # Rust
]


def build_neumorphic_css() -> str:
    """Return CSS targeting Streamlit 1.67.0 real data-testid selectors and custom cards."""
    t = NEUMO_TOKENS
    return f"""
<style>
:root {{
  --rr-surface: {t['surface']};
  --rr-surface-soft: {t['surface_soft']};
  --rr-light: {t['light_shadow']};
  --rr-dark: {t['dark_shadow']};
  --rr-text: {t['text_primary']};
  --rr-muted: {t['text_secondary']};
  --rr-accent: {t['accent']};
  --rr-accent-text: {t['accent_text']};
  --rr-font: {t['font_family']};
  --rr-radius-sm: {t['radius_sm']};
  --rr-radius-md: {t['radius_md']};
  --rr-radius-lg: {t['radius_lg']};
  --rr-raised: 8px 8px 16px {t['dark_shadow']}, -8px -8px 16px {t['light_shadow']};
  --rr-raised-sm: 4px 4px 8px {t['dark_shadow']}, -4px -4px 8px {t['light_shadow']};
  --rr-inset: inset 4px 4px 8px {t['dark_shadow']}, inset -4px -4px 8px {t['light_shadow']};
  --rr-inset-sm: inset 2px 2px 5px {t['dark_shadow']}, inset -2px -2px 5px {t['light_shadow']};
}}

/* Group 1: Global canvas, typography (>= 14-15px body), and header bar */
html, body, [data-testid="stApp"] {{
  background-color: var(--rr-surface) !important;
  color: var(--rr-text) !important;
  font-family: var(--rr-font) !important;
  font-size: 15px;
  line-height: 1.55;
}}

[data-testid="stMain"] {{
  background-color: var(--rr-surface) !important;
}}

[data-testid="stMainBlockContainer"] {{
  padding-top: 3.8rem !important;
  padding-bottom: 3rem !important;
  max-width: 1380px;
}}

header[data-testid="stHeader"] {{
  background-color: var(--rr-surface) !important;
  box-shadow: 0 4px 10px rgba(163, 177, 198, 0.35);
}}

[data-testid="stHeading"] h1,
[data-testid="stHeading"] h2,
[data-testid="stHeading"] h3 {{
  color: var(--rr-text) !important;
  letter-spacing: -0.01em;
}}

[data-testid="stCaptionContainer"] {{
  color: var(--rr-muted) !important;
  font-size: 0.90rem !important;
}}

a {{
  color: var(--rr-accent-text) !important;
  text-decoration: underline;
}}

/* Group 2: Raised Sidebar, Top-Aligned Brand Header & Inset Active Navigation */
section[data-testid="stSidebar"] {{
  background-color: var(--rr-surface) !important;
  box-shadow: 8px 0 18px rgba(163, 177, 198, 0.55) !important;
  border-right: none !important;
}}

section[data-testid="stSidebar"] [data-testid="stSidebarHeader"] {{
  height: auto !important;
  min-height: 28px !important;
  padding: 10px 14px 0 14px !important;
  margin-bottom: 0 !important;
}}

section[data-testid="stSidebar"] [data-testid="stLogoSpacer"] {{
  display: none !important;
}}

section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] {{
  opacity: 1 !important;
  visibility: visible !important;
  margin-left: auto !important;
}}

section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {{
  padding: 4px 15px 20px 15px !important;
  margin-top: 0 !important;
}}

.rr-brand {{
  display: flex;
  flex-direction: column;
  gap: 3px;
  padding: 2px 0 8px 0;
  margin: 0;
}}

.rr-brand-row {{
  display: flex;
  align-items: center;
  gap: 8px;
}}

.rr-brand-title {{
  font-size: 1.32rem;
  font-weight: 800;
  color: var(--rr-text);
  letter-spacing: -0.02em;
  line-height: 1.2;
}}

.rr-brand-sub {{
  font-size: 0.88rem;
  color: var(--rr-muted);
  line-height: 1.3;
}}

.rr-divider {{
  height: 4px;
  border-radius: 999px;
  background-color: var(--rr-surface);
  box-shadow: inset 1px 1px 2px var(--rr-dark), inset -1px -1px 2px var(--rr-light);
  margin: 8px 0 12px 0;
}}

section[data-testid="stSidebar"] [data-testid="stRadio"] [data-testid="stRadioGroup"] {{
  gap: 8px !important;
}}

section[data-testid="stSidebar"] [data-testid="stRadio"] label[data-testid="stRadioOption"] {{
  background-color: var(--rr-surface) !important;
  border-radius: var(--rr-radius-sm) !important;
  padding: 8px 12px !important;
  border-left: 4px solid transparent !important;
  box-shadow: var(--rr-raised-sm) !important;
  color: var(--rr-text) !important;
  transition: box-shadow 170ms ease, transform 170ms ease, color 170ms ease;
  margin: 0 !important;
  width: 100% !important;
  display: flex !important;
  align-items: center !important;
  cursor: pointer !important;
}}

section[data-testid="stSidebar"] [data-testid="stRadio"] label[data-testid="stRadioOption"]:hover {{
  box-shadow: 6px 6px 12px var(--rr-dark), -6px -6px 12px var(--rr-light) !important;
  transform: translateY(-1px);
}}

section[data-testid="stSidebar"] [data-testid="stRadio"] label[data-testid="stRadioOption"]:active {{
  box-shadow: var(--rr-inset-sm) !important;
  transform: translateY(0);
}}

section[data-testid="stSidebar"] [data-testid="stRadio"] label[data-testid="stRadioOption"]:has(input:checked) {{
  box-shadow: var(--rr-inset-sm) !important;
  color: var(--rr-accent-text) !important;
  font-weight: 700 !important;
  border-left: 4px solid var(--rr-accent) !important;
  transform: none !important;
}}

/* Group 3: Metric Cards, Interactive Action Cards & Pills */
[data-testid="stMetric"] {{
  background-color: var(--rr-surface) !important;
  border-radius: var(--rr-radius-md) !important;
  padding: 14px 16px !important;
  box-shadow: var(--rr-raised) !important;
  border: none !important;
  margin-bottom: 10px !important;
  transition: box-shadow 170ms ease, transform 170ms ease;
}}

[data-testid="stMetric"]:hover {{
  box-shadow: 10px 10px 20px var(--rr-dark), -10px -10px 20px var(--rr-light) !important;
  transform: translateY(-1px);
}}

[data-testid="stMetricLabel"] {{
  color: var(--rr-muted) !important;
  font-size: 0.88rem !important;
  font-weight: 600 !important;
}}

[data-testid="stMetricValue"] {{
  color: var(--rr-text) !important;
  font-weight: 700 !important;
}}

[data-testid="stMetricValue"] * {{
  font-size: 1.45rem !important;
  white-space: normal !important;
  text-overflow: clip !important;
  overflow: visible !important;
  overflow-wrap: anywhere !important;
  line-height: 1.2 !important;
}}

[data-testid="stMetricDelta"] {{
  font-size: 0.80rem !important;
  font-weight: 600 !important;
}}

[data-testid="stMetricDelta"] * {{
  white-space: normal !important;
  text-overflow: clip !important;
  overflow: visible !important;
  overflow-wrap: anywhere !important;
}}

.rr-card {{
  background-color: var(--rr-surface);
  border-radius: var(--rr-radius-md);
  padding: 16px 20px;
  box-shadow: var(--rr-raised);
  margin-bottom: 14px;
  color: var(--rr-text);
  transition: box-shadow 170ms ease, transform 170ms ease;
}}

.rr-card-interactive:hover {{
  box-shadow: 10px 10px 20px var(--rr-dark), -10px -10px 20px var(--rr-light);
  transform: translateY(-2px);
}}

.rr-card-title {{
  font-size: 0.96rem;
  font-weight: 700;
  color: var(--rr-text);
  margin-bottom: 6px;
}}

.rr-card-body {{
  font-size: 0.92rem;
  color: var(--rr-text);
  line-height: 1.55;
}}

.rr-pill {{
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 3px 10px;
  border-radius: 999px;
  font-size: 0.78rem;
  font-weight: 700;
  letter-spacing: 0.02em;
  background-color: var(--rr-surface);
  box-shadow: 3px 3px 6px var(--rr-dark), -3px -3px 6px var(--rr-light);
  margin: 2px 5px 4px 0;
  vertical-align: middle;
  white-space: nowrap;
}}

/* Group 4: Buttons & Download Buttons (raised -> flat hover -> inset active + focus ring) */
button[data-testid="stBaseButton-secondary"],
button[data-testid="stBaseButton-primary"],
[data-testid="stDownloadButton"] > button {{
  background-color: var(--rr-surface) !important;
  color: var(--rr-accent-text) !important;
  font-weight: 700 !important;
  border: none !important;
  border-radius: var(--rr-radius-sm) !important;
  box-shadow: var(--rr-raised-sm) !important;
  padding: 0.45rem 1rem !important;
  transition: box-shadow 150ms ease, transform 150ms ease;
}}

button[data-testid="stBaseButton-secondary"]:hover,
button[data-testid="stBaseButton-primary"]:hover,
[data-testid="stDownloadButton"] > button:hover {{
  box-shadow: 6px 6px 12px var(--rr-dark), -6px -6px 12px var(--rr-light) !important;
  transform: translateY(-1px);
}}

button[data-testid="stBaseButton-secondary"]:active,
button[data-testid="stBaseButton-primary"]:active,
[data-testid="stDownloadButton"] > button:active {{
  box-shadow: var(--rr-inset-sm) !important;
  transform: translateY(0);
}}

[data-testid="stSegmentedControl"] > div,
[data-testid="stSegmentedControl"] [role="radiogroup"] {{
  background-color: var(--rr-surface) !important;
  border-radius: var(--rr-radius-md) !important;
  box-shadow: var(--rr-inset-sm) !important;
  padding: 4px !important;
  border: none !important;
  flex-wrap: wrap !important;
  max-width: 100% !important;
}}

[data-testid="stSegmentedControl"] button {{
  border-radius: var(--rr-radius-sm) !important;
  color: var(--rr-text) !important;
  font-weight: 600 !important;
  transition: box-shadow 160ms ease, color 160ms ease;
}}

[data-testid="stSegmentedControl"] button[aria-checked="true"],
[data-testid="stSegmentedControl"] button[aria-pressed="true"] {{
  background-color: var(--rr-surface) !important;
  color: var(--rr-accent-text) !important;
  box-shadow: var(--rr-raised-sm) !important;
  font-weight: 700 !important;
}}

button:focus-visible,
input:focus-visible,
[tabindex]:focus-visible {{
  outline: 2px solid var(--rr-accent) !important;
  outline-offset: 2px !important;
}}

/* Group 5: Inset Form Controls (text input, selectbox, multiselect, slider, uploader) */
[data-testid="stTextInputRootElement"] {{
  background-color: var(--rr-surface) !important;
  border: none !important;
  border-radius: var(--rr-radius-sm) !important;
  box-shadow: var(--rr-inset-sm) !important;
}}

[data-testid="stTextInputRootElement"] input {{
  color: var(--rr-text) !important;
  font-size: 0.92rem !important;
}}

[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
[data-testid="stMultiSelect"] div[data-baseweb="select"] > div {{
  background-color: var(--rr-surface) !important;
  border: none !important;
  border-radius: var(--rr-radius-sm) !important;
  box-shadow: var(--rr-inset-sm) !important;
  color: var(--rr-text) !important;
}}

[data-testid="stMultiSelectTagsContainer"] span[data-baseweb="tag"] {{
  background-color: var(--rr-surface) !important;
  color: var(--rr-accent-text) !important;
  border: none !important;
  box-shadow: 2px 2px 4px var(--rr-dark), -2px -2px 4px var(--rr-light) !important;
  border-radius: 10px !important;
  font-weight: 600 !important;
}}

[data-testid="stWidgetLabel"] p {{
  color: var(--rr-text) !important;
  font-weight: 600 !important;
  font-size: 0.90rem !important;
}}

[data-testid="stSlider"] [role="slider"] {{
  background-color: var(--rr-accent) !important;
  box-shadow: var(--rr-raised-sm) !important;
}}

[data-testid="stFileUploaderDropzone"] {{
  background-color: var(--rr-surface) !important;
  border: 2px dashed rgba(79, 107, 237, 0.45) !important;
  border-radius: var(--rr-radius-md) !important;
  box-shadow: var(--rr-inset-sm) !important;
}}

/* Group 6: Tabs & Expanders */
[data-testid="stTabs"] [role="tablist"] {{
  background-color: var(--rr-surface) !important;
  border-radius: var(--rr-radius-md) !important;
  padding: 6px 8px !important;
  box-shadow: var(--rr-inset-sm) !important;
  gap: 8px !important;
  border-bottom: none !important;
}}

[data-testid="stTabs"] [data-testid="stTab"] {{
  background-color: transparent !important;
  color: var(--rr-muted) !important;
  border-radius: var(--rr-radius-sm) !important;
  padding: 6px 14px !important;
  font-weight: 600 !important;
  border: none !important;
}}

[data-testid="stTabs"] [data-testid="stTab"][aria-selected="true"] {{
  background-color: var(--rr-surface) !important;
  color: var(--rr-accent-text) !important;
  box-shadow: var(--rr-raised-sm) !important;
  font-weight: 700 !important;
}}

[data-testid="stExpander"] details {{
  background-color: var(--rr-surface) !important;
  border: none !important;
  border-radius: var(--rr-radius-md) !important;
  box-shadow: var(--rr-raised-sm) !important;
  padding: 4px 10px !important;
}}

[data-testid="stExpander"] summary {{
  color: var(--rr-text) !important;
  font-weight: 600 !important;
}}

/* Group 7: Inset DataFrame & Table Containers */
[data-testid="stDataFrame"] {{
  background-color: var(--rr-surface) !important;
  border-radius: var(--rr-radius-md) !important;
  padding: 10px !important;
  box-shadow: var(--rr-inset) !important;
  overflow-x: auto !important;
}}

[data-testid="stDataFrameResizable"] {{
  border-radius: var(--rr-radius-sm) !important;
  border: none !important;
}}

/* Group 8: Accessible Alerts (st.info / st.warning / st.success / st.error) */
[data-testid="stAlertContainer"] {{
  background-color: var(--rr-surface) !important;
  border-radius: var(--rr-radius-md) !important;
  box-shadow: var(--rr-raised-sm) !important;
  border: none !important;
  color: var(--rr-text) !important;
}}

[data-testid="stAlertContentInfo"] {{
  border-left: 5px solid #15588A !important;
  padding-left: 12px !important;
  color: var(--rr-text) !important;
}}

[data-testid="stAlertContentWarning"] {{
  border-left: 5px solid #8F4500 !important;
  padding-left: 12px !important;
  color: var(--rr-text) !important;
}}

[data-testid="stAlertContentSuccess"] {{
  border-left: 5px solid #0A614F !important;
  padding-left: 12px !important;
  color: var(--rr-text) !important;
}}

[data-testid="stAlertContentError"] {{
  border-left: 5px solid #8F1D24 !important;
  padding-left: 12px !important;
  color: var(--rr-text) !important;
}}

/* Group 9: Raised Containers for Charts, Images, Maps & Iframes */
[data-testid="stVegaLiteChart"],
[data-testid="stImage"],
[data-testid="stDeckGlJsonChart"],
iframe {{
  background-color: var(--rr-surface) !important;
  border-radius: var(--rr-radius-md) !important;
  padding: 12px !important;
  box-shadow: var(--rr-raised) !important;
  margin-bottom: 12px !important;
  box-sizing: border-box !important;
  max-width: 100% !important;
  overflow-x: auto !important;
  overflow-y: hidden !important;
}}

/* Group 10: Responsive Wrapping & Reduced-Motion Accessibility */
@media (max-width: 900px) {{
  [data-testid="stHorizontalBlock"] {{
    flex-wrap: wrap !important;
    gap: 10px !important;
  }}
  [data-testid="stColumn"] {{
    min-width: 240px !important;
    flex: 1 1 240px !important;
  }}
  [data-testid="stMainBlockContainer"] {{
    padding-left: 1rem !important;
    padding-right: 1rem !important;
  }}
}}

@media (prefers-reduced-motion: reduce) {{
  *, *::before, *::after {{
    transition: none !important;
    animation: none !important;
    transform: none !important;
  }}
}}
</style>
"""


def inject_neumorphic_css() -> None:
    """Inject the unified Neumorphic CSS theme block once per page run."""
    st.markdown(build_neumorphic_css(), unsafe_allow_html=True)
