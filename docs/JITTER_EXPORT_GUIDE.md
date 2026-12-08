# Jitter export guide

No Jitter export is included yet. The dashboard works without these files using a lightweight CSS/native fallback. Export only the visuals you are licensed to use, check your Jitter plan's export limits and watermark terms, and keep every animation decorative. Plotly charts remain the data visualization source.

| Jitter template / concept | Target filename and folder | Format | Dashboard section | Fallback while absent | Palette to apply |
|---|---|---|---|---|---|
| The Route: Destinations Map | `assets/route_animations/destinations_map.gif` | GIF | Home, optimization | CSS route-line hero | `#0A1128`, `#2F6BFF`, `#22D3EE` |
| Cities | `assets/route_animations/cities.gif` | GIF | Home, dataset | City counts computed from loaded data; CSS fallback | `#2F6BFF`, `#22D3EE`, `#22C55E` |
| Departures Board | `assets/route_animations/departures_board.gif` | GIF | Route analysis | Local schedule feature cards | `#0A1128`, `#111B3A`, `#22D3EE` |
| Morphing Icons | `assets/route_animations/morphing_icons.gif` | GIF | Route analysis, optimization | Static system-font icon/label | `#2F6BFF`, `#22D3EE`, `#22C55E` |
| Destinations Carousel | `assets/route_animations/destinations_carousel.gif` | GIF | Route analysis | Route selector and comparison chart | `#111B3A`, `#2F6BFF`, `#22D3EE` |
| Boarding Pass | `assets/route_animations/boarding_pass.gif` | GIF | Dataset, route analysis | Native route detail card | `#111B3A`, `#22D3EE`, `#F4F7FF` |
| Logo Reveal | `assets/route_animations/logo_reveal.mp4` | MP4, muted loop | Home | Text wordmark | `#0A1128`, `#2F6BFF`, `#22D3EE` |
| Animated Line Chart (Blue) | `assets/chart_animations/animated_line_chart.gif` | GIF | EDA, optimization | Plotly line chart with transitions | `#2F6BFF`, `#22D3EE` |
| Animated Bar Chart | `assets/chart_animations/animated_bar_chart.gif` | GIF | EDA, clustering | Plotly chart transitions on real data | `#2F6BFF`, `#22D3EE`, `#22C55E` |
| Animated Donut Chart | `assets/chart_animations/animated_donut_chart.gif` | GIF | Clustering | Interactive Plotly donut | `#2F6BFF`, `#22D3EE`, `#22C55E`, `#F59E0B` |
| Horizontal Bar Chart: Metrics | `assets/chart_animations/metrics_chart.gif` | GIF | Current vs optimized | Interactive Plotly comparison | `#2F6BFF`, `#22D3EE` |
| Stacked Bar Chart | `assets/chart_animations/stacked_bar_chart.gif` | GIF | EDA | Plotly bar chart with existing series | `#2F6BFF`, `#22D3EE`, `#22C55E` |
| Morph: Line to Radar | `assets/chart_animations/line_to_radar.gif` | GIF | Clustering | Feature profile chart from saved features | `#2F6BFF`, `#22D3EE`, `#22C55E` |
| Animated Search Bar | `assets/ui_animations/search.gif` | GIF | Dataset, route analysis | Native Streamlit route search | `#111B3A`, `#2F6BFF`, `#22D3EE` |
| Navigation Bar | `assets/ui_animations/navigation.gif` | GIF | All sections | Native Streamlit sidebar navigation | `#0A1128`, `#111B3A`, `#22D3EE` |
| Loading Spinner: Infinite Loop | `assets/ui_animations/loading.gif` | GIF | Data/model loading | `st.spinner` | `#2F6BFF`, `#22D3EE` |
| Loading Spinner: Success Animation | `assets/ui_animations/success.gif` | GIF | Upload/status feedback | `st.success` / `st.toast` | `#22C55E`, `#111B3A`, `#F4F7FF` |
| Counter: Progress Ring | `assets/ui_animations/progress.gif` | GIF | Home, dataset | Metric computed from actual loaded rows | `#2F6BFF`, `#22D3EE`, `#111B3A` |
| Progress Bar | `assets/ui_animations/progress_bar.gif` | GIF | Loading/inference | Native `st.progress` only during real work | `#2F6BFF`, `#22D3EE` |
| Interactive Button: Glow | `assets/ui_animations/button_glow.gif` | GIF | Download/upload controls | CSS hover focus treatment | `#2F6BFF`, `#22D3EE` |
| Simple Notification [iOS] | `assets/ui_animations/notification.gif` | GIF | Upload/status feedback | Native Streamlit notice | `#111B3A`, `#22D3EE`, `#22C55E` |
| Gradient Background Loop | `assets/backgrounds/gradient_loop.mp4` | MP4, muted loop | Home | CSS radial gradient | `#0A1128`, `#2F6BFF`, `#22D3EE` |
| Moving Dots | `assets/backgrounds/moving_dots.gif` | GIF | Home | CSS dots/gradient, disabled by motion toggle | `#2F6BFF`, `#22D3EE` |
| Moving Lines | `assets/backgrounds/moving_lines.gif` | GIF | Home, optimization | CSS route line, disabled by motion toggle | `#2F6BFF`, `#22D3EE` |
| Geometric Morph | `assets/backgrounds/geometric_morph.gif` | GIF | Section transitions | Native Streamlit navigation | `#0A1128`, `#111B3A`, `#2F6BFF` |
| Gradient Haze | `assets/backgrounds/gradient_haze.gif` | GIF | Home | CSS radial gradient | `#0A1128`, `#2F6BFF`, `#22D3EE` |

All exports are optional. Do not put counts, route names, predictions or chart data into static animation files. Confirm accessibility contrast and that exported text is not required to understand dashboard results.
