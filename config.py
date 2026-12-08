"""Project paths and design tokens for the RouteRanker dashboard."""
from __future__ import annotations

import os
from pathlib import Path

APP_TITLE = "RouteRanker"
APP_SUBTITLE = "Transit network intelligence"
APP_ICON = "🚌"

PALETTE = {
    "background": "#0A1128",
    "surface": "#111B3A",
    "surface_alt": "#1B2238",
    "primary": "#2F6BFF",
    "cyan": "#22D3EE",
    "green": "#22C55E",
    "warning": "#F59E0B",
    "error": "#EF4444",
    "text": "#F4F7FF",
    "muted": "#A9B5D1",
    "grid": "#2A365A",
    "cluster": ["#2F6BFF", "#22D3EE", "#22C55E", "#F59E0B", "#A78BFA", "#FB7185"],
}

SECTIONS = [
    "Home",
    "Dataset Overview",
    "Exploratory Data Analysis",
    "Route Analysis",
    "Clustering Results",
    "Machine Learning Predictions",
    "Route Optimization",
    "Current vs Optimized Results",
    "About / Project Information",
]

TEAM_CREDITS = "Team member names were not present in the supplied project files."
TECHNOLOGIES = ["Python", "Streamlit", "Pandas", "NumPy", "Plotly", "Scikit-learn", "K-Means", "DBSCAN", "XGBoost (optional artifact support)"]

ANIMATION_ASSETS = {
    "destinations_map": "assets/route_animations/destinations_map.gif",
    "cities": "assets/route_animations/cities.gif",
    "departures_board": "assets/route_animations/departures_board.gif",
    "morphing_icons": "assets/route_animations/morphing_icons.gif",
    "destinations_carousel": "assets/route_animations/destinations_carousel.gif",
    "boarding_pass": "assets/route_animations/boarding_pass.gif",
    "logo_reveal": "assets/route_animations/logo_reveal.mp4",
    "animated_line_chart": "assets/chart_animations/animated_line_chart.gif",
    "animated_bar_chart": "assets/chart_animations/animated_bar_chart.gif",
    "animated_donut_chart": "assets/chart_animations/animated_donut_chart.gif",
    "metrics_chart": "assets/chart_animations/metrics_chart.gif",
    "stacked_bar_chart": "assets/chart_animations/stacked_bar_chart.gif",
    "line_to_radar": "assets/chart_animations/line_to_radar.gif",
    "loading": "assets/ui_animations/loading.gif",
    "success": "assets/ui_animations/success.gif",
    "progress": "assets/ui_animations/progress.gif",
    "search": "assets/ui_animations/search.gif",
    "navigation": "assets/ui_animations/navigation.gif",
    "progress_bar": "assets/ui_animations/progress_bar.gif",
    "button_glow": "assets/ui_animations/button_glow.gif",
    "notification": "assets/ui_animations/notification.gif",
    "boarding_pass": "assets/route_animations/boarding_pass.gif",
    "cities": "assets/route_animations/cities.gif",
    "departures_board": "assets/route_animations/departures_board.gif",
    "destinations_carousel": "assets/route_animations/destinations_carousel.gif",
    "morphing_icons": "assets/route_animations/morphing_icons.gif",
    "gradient_loop": "assets/backgrounds/gradient_loop.mp4",
    "moving_dots": "assets/backgrounds/moving_dots.gif",
    "moving_lines": "assets/backgrounds/moving_lines.gif",
    "geometric_morph": "assets/backgrounds/geometric_morph.gif",
    "gradient_haze": "assets/backgrounds/gradient_haze.gif",
}


def find_project_root(start: Path | None = None) -> Path:
    """Find the existing ROUT folder without changing its source artifacts."""
    override = os.environ.get("ROUTERANKER_ROOT", "").strip()
    candidates: list[Path] = []
    if override:
        candidates.append(Path(override).expanduser())
    if start is not None:
        candidates.append(start.expanduser())
    candidates.extend([Path(__file__).resolve().parent, Path.cwd()])

    seen: set[Path] = set()
    for candidate in candidates:
        try:
            candidate = candidate.resolve()
        except OSError:
            continue
        if candidate.is_file():
            candidate = candidate.parent
        for root in (candidate, *candidate.parents):
            if root in seen:
                continue
            seen.add(root)
            direct_data = root / "data" / "processed" / "routes_ml_ready.csv"
            module6_data = root / "Module6_Submission" / "data" / "processed" / "routes_ml_ready.csv"
            if direct_data.is_file() or module6_data.is_file():
                return root
    raise FileNotFoundError(
        "RouteRanker data was not found. Open the ROUT project folder or set "
        "ROUTERANKER_ROOT to the folder containing data/processed/routes_ml_ready.csv."
    )
