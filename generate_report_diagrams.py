import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.lines import Line2D

# Set global styles
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Helvetica']
plt.rcParams['axes.edgecolor'] = '#333333'
plt.rcParams['axes.linewidth'] = 0.8

output_dir = 'visualizations/report_figures'
os.makedirs(output_dir, exist_ok=True)

# -----------------------------------------------------------------------------
# Figure 1: End-to-End Pipeline Workflow Architecture
# -----------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(12, 7), dpi=300)
ax.set_xlim(0, 12)
ax.set_ylim(0, 7)
ax.axis('off')

# Stage boxes
stages = [
    ("Stage 1: Data Collection", "• 8 Indian Cities (GTFS)\n• 9,915 Routes, 244k Trips\n• 37.6k Stops, 7.8M Stop-Times\n[Pandas, Pathlib]", 0.5, 4.2, 2.3, 2.2, '#E3F2FD', '#1976D2'),
    ("Stage 2: Data Understanding\n& Quality Inspection", "• Schema & Foreign Keys (0 orphans)\n• 39,059 Times >= 24h Handled\n• 682 Unscheduled Routes Isolated\n• 27 BMTC Shape Spikes Flagged", 3.3, 4.2, 2.6, 2.2, '#E8F5E9', '#388E3C'),
    ("Stage 3: Feature Engineering\n& Route Profiling", "• 12 Analytical Dimensions\n• Temporal Bins & Cumulative Sec\n• Headways & Haversine Distance\n• 9,233 Active Route Profiles", 6.4, 4.2, 2.6, 2.2, '#FFF3E0', '#F57C00'),
    ("Stage 4: Exploratory Analysis\n& Visualization", "• Bimodal Diurnal Peaks (08:00, 17:00)\n• 8,241 High-Overlap Stop Pairs\n• Correlation & Outlier Audits\n[Matplotlib, Seaborn, Folium]", 9.5, 4.2, 2.2, 2.2, '#F3E5F5', '#7B1FA2'),
    ("Stage 5: Data Preprocessing", "• 80:20 Stratified Train/Val Split\n• BMTC 99th Pct Capping (82.6km)\n• np.log1p Skew Correction\n• RobustScaler (IQR) & One-Hot", 1.8, 0.8, 2.6, 2.3, '#E0F7FA', '#0097A7'),
    ("Stage 6: Machine Learning\n(Unsupervised Clustering)", "• K-Means (K=5 Archetypes)\n• DBSCAN (eps=1.0, MinPts=10)\n• 478 Valid Specialized Noise Routes\n• 2D PCA Projection (76.5% Var)", 4.9, 0.8, 2.7, 2.3, '#FBE9E7', '#D84315'),
    ("Stage 7: Supervised Modeling\n& Decision Support", "• Target: Planned Service Tier\n• Leakage Elimination (Drop Trips)\n• RF (76.5%) & XGBoost (77.1% Acc)\n• Candidate Planning Recommendations", 8.1, 0.8, 2.7, 2.3, '#EDE7F6', '#512DA8')
]

for title, text, x, y, w, h, bg, border in stages:
    rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.1,rounding_size=0.15",
                                 facecolor=bg, edgecolor=border, linewidth=1.5)
    ax.add_patch(rect)
    ax.text(x + w/2, y + h - 0.35, title, ha='center', va='center', fontsize=9.5, fontweight='bold', color=border)
    ax.text(x + 0.15, y + (h - 0.7)/2, text, ha='left', va='center', fontsize=7.8, color='#212121', linespacing=1.35)

# Connectors top row
arrow_kw = dict(arrowstyle="->", lw=1.8, color='#455A64')
ax.annotate("", xy=(3.3, 5.3), xytext=(2.8, 5.3), arrowprops=arrow_kw)
ax.annotate("", xy=(6.4, 5.3), xytext=(5.9, 5.3), arrowprops=arrow_kw)
ax.annotate("", xy=(9.5, 5.3), xytext=(9.0, 5.3), arrowprops=arrow_kw)

# Connector from top right to bottom left
ax.annotate("", xy=(3.1, 3.1), xytext=(10.6, 4.2),
            arrowprops=dict(arrowstyle="->", lw=1.8, color='#455A64', connectionstyle="arc3,rad=-0.15"))

# Connectors bottom row
ax.annotate("", xy=(4.9, 1.95), xytext=(4.4, 1.95), arrowprops=arrow_kw)
ax.annotate("", xy=(8.1, 1.95), xytext=(7.6, 1.95), arrowprops=arrow_kw)

ax.set_title("RouteRanker: Comprehensive End-to-End Transit Research Pipeline Architecture",
             fontsize=12, fontweight='bold', pad=15, color='#1A237E')
plt.tight_layout()
fig.savefig(f'{output_dir}/fig01_pipeline_workflow.png', dpi=300)
plt.close()
print("Saved fig01_pipeline_workflow.png")

# -----------------------------------------------------------------------------
# Figure 2: GTFS Relational Schema Diagram
# -----------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(11, 6.5), dpi=300)
ax.set_xlim(0, 11)
ax.set_ylim(0, 6.5)
ax.axis('off')

tables = [
    ("agency.txt", ["agency_id (PK)", "agency_name", "agency_url", "agency_timezone"], 0.6, 4.0, 2.2, 1.8, '#E8EAF6', '#3F51B5'),
    ("routes.txt / .csv", ["route_id (PK)", "agency_id (FK)", "route_short_name", "route_long_name", "route_type"], 3.5, 4.0, 2.3, 2.0, '#E1F5FE', '#0288D1'),
    ("trips.txt / .csv", ["trip_id (PK)", "route_id (FK)", "service_id (FK)", "shape_id (FK)", "trip_headsign"], 6.5, 4.0, 2.3, 2.0, '#E8F5E9', '#2E7D32'),
    ("calendar.txt / .csv", ["service_id (PK)", "monday...sunday", "start_date", "end_date"], 9.3, 4.0, 1.5, 1.8, '#FFF8E1', '#FFA000'),
    ("shapes.txt (Optional)", ["shape_id (PK)", "shape_pt_lat", "shape_pt_lon", "shape_pt_sequence"], 9.3, 1.0, 1.5, 1.8, '#FBE9E7', '#D84315'),
    ("stop_times.txt / .csv", ["trip_id (FK)", "stop_id (FK)", "arrival_time", "departure_time", "stop_sequence"], 6.5, 0.8, 2.3, 2.1, '#F3E5F5', '#7B1FA2'),
    ("stops.txt / .csv", ["stop_id (PK)", "stop_name", "stop_lat", "stop_lon", "zone_id"], 3.5, 0.8, 2.3, 2.1, '#EDE7F6', '#512DA8')
]

for name, fields, x, y, w, h, bg, border in tables:
    rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08,rounding_size=0.12",
                                 facecolor=bg, edgecolor=border, linewidth=1.5)
    ax.add_patch(rect)
    ax.text(x + w/2, y + h - 0.25, name, ha='center', va='center', fontsize=9, fontweight='bold', color=border)
    f_text = "\n".join(fields)
    ax.text(x + 0.15, y + (h - 0.5)/2, f_text, ha='left', va='center', fontsize=7.6, color='#263238', linespacing=1.3)

# Connectors
def draw_rel(x1, y1, x2, y2, label):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="->", lw=1.5, color='#37474F'))
    mid_x, mid_y = (x1 + x2)/2, (y1 + y2)/2
    ax.text(mid_x, mid_y + 0.1, label, ha='center', va='bottom', fontsize=7.2, fontweight='bold', color='#37474F')

draw_rel(2.8, 4.8, 3.5, 4.8, "1 : N")
draw_rel(5.8, 5.0, 6.5, 5.0, "1 : N")
draw_rel(9.3, 4.8, 8.8, 4.8, "1 : N")
draw_rel(7.6, 4.0, 7.6, 2.9, "1 : N")
draw_rel(6.5, 1.8, 5.8, 1.8, "N : 1")
draw_rel(8.8, 4.2, 9.3, 2.4, "N : 1")

ax.set_title("GTFS Relational Schema and Entity Interconnections Across Public Transit Feeds",
             fontsize=12, fontweight='bold', pad=15, color='#1A237E')
plt.tight_layout()
fig.savefig(f'{output_dir}/fig02_gtfs_er_diagram.png', dpi=300)
plt.close()
print("Saved fig02_gtfs_er_diagram.png")

# -----------------------------------------------------------------------------
# Figure 3: India Map of 8 Transit Systems
# -----------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(9, 8.5), dpi=300)
ax.set_xlim(67, 92)
ax.set_ylim(8, 34)

# City coordinates and metadata
cities_meta = [
    ("Delhi", 77.2090, 28.6139, 1187, 50381, "DTC / DIMTS", "top"),
    ("Mumbai", 72.8777, 19.0760, 1115, 43456, "BEST", "left"),
    ("Pune", 73.8567, 18.5204, 628, 14047, "PMPML", "right"),
    ("Bengaluru", 77.5946, 12.9716, 4416, 83099, "BMTC", "right"),
    ("Ahmedabad", 72.5714, 23.0225, 972, 20404, "AMTS / BRTS", "left"),
    ("Rajkot", 70.8022, 22.3039, 271, 5458, "RMTS / BRTS", "bottom"),
    ("HDBRT", 75.1240, 15.3647, 630, 8926, "NWKRTC / BRTS", "left"),
    ("Davangere", 75.9218, 14.4644, 14, 586, "Municipal Transit", "bottom")
]

# Simple India outline approximation for spatial orientation
# Draw lat/lon grid
ax.grid(True, linestyle='--', alpha=0.4, color='#B0BEC5')
ax.set_facecolor('#F9FBE7')

# Plot cities
for name, lon, lat, routes, trips, agency, align in cities_meta:
    # Size scaled by route count
    size = np.sqrt(routes) * 18 + 50
    ax.scatter(lon, lat, s=size, color='#1565C0', alpha=0.65, edgecolors='#0D47A1', linewidth=1.5, zorder=5)
    
    # Label formatting
    info_str = f"{name}\n({agency})\n{routes:,} routes | {trips:,} trips"
    
    # Offset positioning
    dx = 0.6 if align == 'right' else (-0.6 if align == 'left' else 0)
    dy = 0.6 if align == 'top' else (-0.6 if align == 'bottom' else 0)
    ha = 'left' if align == 'right' else ('right' if align == 'left' else 'center')
    va = 'bottom' if align == 'top' else ('top' if align == 'bottom' else 'center')
    
    ax.annotate(info_str, xy=(lon, lat), xytext=(lon + dx, lat + dy),
                ha=ha, va=va, fontsize=8, fontweight='bold', color='#1A237E',
                bbox=dict(boxstyle="round,pad=0.25", facecolor='white', edgecolor='#90CAF9', alpha=0.9),
                arrowprops=dict(arrowstyle="->", color='#546E7A', lw=1), zorder=6)

ax.set_xlabel("Longitude (°E)", fontsize=10, fontweight='bold')
ax.set_ylabel("Latitude (°N)", fontsize=10, fontweight='bold')
ax.set_title("Geographic Distribution and Network Scale of the Eight Analyzed Indian Transit Systems",
             fontsize=11.5, fontweight='bold', pad=12, color='#1A237E')
plt.tight_layout()
fig.savefig(f'{output_dir}/fig03_india_transit_systems_map.png', dpi=300)
plt.close()
print("Saved fig03_india_transit_systems_map.png")

# -----------------------------------------------------------------------------
# Figure 4 & 5: Pune Real Spatial Geometry (Stops & Trajectory Shapes)
# -----------------------------------------------------------------------------
pune_stops_path = 'RAW DATASET/GTFS PUNE/stops.txt'
pune_shapes_path = 'RAW DATASET/GTFS PUNE/shapes.txt'

if os.path.exists(pune_stops_path):
    df_pune_stops = pd.read_csv(pune_stops_path)
    fig, ax = plt.subplots(figsize=(8.5, 7.5), dpi=300)
    ax.set_facecolor('#FAFAFA')
    ax.scatter(df_pune_stops['stop_lon'], df_pune_stops['stop_lat'],
               s=4, color='#C62828', alpha=0.35, edgecolors='none', rasterized=True)
    ax.set_xlabel("Longitude (°E)", fontsize=9.5, fontweight='bold')
    ax.set_ylabel("Latitude (°N)", fontsize=9.5, fontweight='bold')
    ax.set_title(f"Pune Metropolitan Transit Network (PMPML): Spatial Stop Density ({len(df_pune_stops):,} Physical Stops)",
                 fontsize=11, fontweight='bold', pad=12, color='#1A237E')
    ax.grid(True, linestyle='--', alpha=0.3)
    plt.tight_layout()
    fig.savefig(f'{output_dir}/fig04_pune_stop_connectivity_map.png', dpi=300)
    plt.close()
    print("Saved fig04_pune_stop_connectivity_map.png")

if os.path.exists(pune_shapes_path):
    df_pune_shapes = pd.read_csv(pune_shapes_path)
    fig, ax = plt.subplots(figsize=(8.5, 7.5), dpi=300)
    ax.set_facecolor('#FAFAFA')
    # Plot sample 50 distinct shapes to show network corridors
    sample_shapes = df_pune_shapes['shape_id'].drop_duplicates().head(60)
    for sid in sample_shapes:
        s_data = df_pune_shapes[df_pune_shapes['shape_id'] == sid].sort_values('shape_pt_sequence')
        ax.plot(s_data['shape_pt_lon'], s_data['shape_pt_lat'], lw=0.8, alpha=0.45, color='#0277BD')
    ax.set_xlabel("Longitude (°E)", fontsize=9.5, fontweight='bold')
    ax.set_ylabel("Latitude (°N)", fontsize=9.5, fontweight='bold')
    ax.set_title("Pune Metropolitan Transit Network: Sample Route Trajectory Shapes from High-Resolution GTFS",
                 fontsize=11, fontweight='bold', pad=12, color='#1A237E')
    ax.grid(True, linestyle='--', alpha=0.3)
    plt.tight_layout()
    fig.savefig(f'{output_dir}/fig05_pune_route_trajectories_map.png', dpi=300)
    plt.close()
    print("Saved fig05_pune_route_trajectories_map.png")

# -----------------------------------------------------------------------------
# Figure 6: K-Means Geometric Partitioning Concept
# -----------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(7.5, 5.5), dpi=300)
np.random.seed(42)
c1 = np.random.randn(40, 2) * 0.4 + [1.5, 3.5]
c2 = np.random.randn(40, 2) * 0.5 + [4.5, 4.0]
c3 = np.random.randn(40, 2) * 0.45 + [3.0, 1.5]

ax.scatter(c1[:, 0], c1[:, 1], color='#1E88E5', alpha=0.7, s=30, label='Cluster 1 Routes')
ax.scatter(c2[:, 0], c2[:, 1], color='#43A047', alpha=0.7, s=30, label='Cluster 2 Routes')
ax.scatter(c3[:, 0], c3[:, 1], color='#FB8C00', alpha=0.7, s=30, label='Cluster 3 Routes')

# Centroids
mu1 = [1.5, 3.5]
mu2 = [4.5, 4.0]
mu3 = [3.0, 1.5]
ax.scatter([mu1[0]], [mu1[1]], marker='X', s=160, color='#0D47A1', edgecolors='black', linewidth=1.5, zorder=10, label='Centroids ($\mu_k$)')
ax.scatter([mu2[0]], [mu2[1]], marker='X', s=160, color='#1B5E20', edgecolors='black', linewidth=1.5, zorder=10)
ax.scatter([mu3[0]], [mu3[1]], marker='X', s=160, color='#E65100', edgecolors='black', linewidth=1.5, zorder=10)

# Distance vectors
p_sample = c1[5]
ax.plot([p_sample[0], mu1[0]], [p_sample[1], mu1[1]], 'k--', lw=1.2, alpha=0.7)
ax.text((p_sample[0]+mu1[0])/2 - 0.35, (p_sample[1]+mu1[1])/2 + 0.1, r'$d(x_i, \mu_1)$', fontsize=8.5, fontweight='bold')

ax.set_xlabel("Latent Feature Dimension 1 ($z_1$)", fontsize=9.5, fontweight='bold')
ax.set_ylabel("Latent Feature Dimension 2 ($z_2$)", fontsize=9.5, fontweight='bold')
ax.set_title("Conceptual Illustration: K-Means Geometric Centroid Partitioning in Feature Space",
             fontsize=10.5, fontweight='bold', pad=10, color='#1A237E')
ax.legend(loc='upper right', frameon=True, fontsize=8)
ax.grid(True, linestyle='--', alpha=0.3)
plt.tight_layout()
fig.savefig(f'{output_dir}/fig06_kmeans_concept.png', dpi=300)
plt.close()
print("Saved fig06_kmeans_concept.png")

# -----------------------------------------------------------------------------
# Figure 7: DBSCAN Density Reachability Concept
# -----------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(7.5, 5.5), dpi=300)
ax.set_xlim(0, 10)
ax.set_ylim(0, 7.5)
ax.set_aspect('equal')

# Core point at (4, 4) with eps = 1.8
core = (3.8, 3.8)
eps = 1.8
circle = plt.Circle(core, eps, color='#BBDEFB', alpha=0.45, ec='#1976D2', lw=1.5, ls='--')
ax.add_patch(circle)

# Neighbors inside circle (MinPts = 5)
pts_inside = [(3.8, 3.8), (4.4, 4.3), (3.2, 4.5), (4.7, 3.2), (3.0, 3.1), (4.2, 2.5)]
for x, y in pts_inside:
    ax.scatter(x, y, s=50, color='#1565C0', zorder=5)

# Border point
border = (5.3, 4.2)
ax.scatter(border[0], border[1], s=55, color='#43A047', zorder=5)
circle_b = plt.Circle(border, eps, color='#C8E6C9', alpha=0.25, ec='#388E3C', lw=1.2, ls=':')
ax.add_patch(circle_b)

# Noise points
noise1 = (8.5, 6.0)
noise2 = (1.5, 1.2)
ax.scatter([noise1[0], noise2[0]], [noise1[1], noise2[1]], s=55, color='#D32F2F', marker='s', zorder=5)

# Annotations
ax.text(core[0]-0.2, core[1]-0.4, "Core Point $P$\n($N_\epsilon(P) \geq$ MinPts)", fontsize=8.2, fontweight='bold', color='#0D47A1')
ax.text(border[0]+0.2, border[1]+0.2, "Border Point $B$\n(Within $\epsilon$ of Core,\n$< $ MinPts)", fontsize=8.2, fontweight='bold', color='#1B5E20')
ax.text(noise1[0]-0.4, noise1[1]-0.5, "Noise Point $N_1$\n(Outlier: Density < MinPts)", fontsize=8.2, fontweight='bold', color='#B71C1C')

ax.annotate("", xy=(core[0] + eps, core[1]), xytext=(core[0], core[1]),
            arrowprops=dict(arrowstyle="<->", color='#0D47A1', lw=1.2))
ax.text(core[0] + eps/2, core[1] + 0.15, r"$\epsilon$ radius", fontsize=8.5, fontweight='bold', color='#0D47A1')

ax.set_title("Conceptual Illustration: DBSCAN Density Reachability (Core, Border, and Noise Points)",
             fontsize=10.5, fontweight='bold', pad=10, color='#1A237E')
ax.axis('off')
plt.tight_layout()
fig.savefig(f'{output_dir}/fig07_dbscan_concept.png', dpi=300)
plt.close()
print("Saved fig07_dbscan_concept.png")

# -----------------------------------------------------------------------------
# Figure 8: Jaccard Stop Overlap Concept
# -----------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(7.5, 4.5), dpi=300)
ax.set_xlim(0, 10)
ax.set_ylim(0, 5)
ax.axis('off')

# Route 1 Circle
c1 = plt.Circle((3.8, 2.5), 1.8, color='#90CAF9', alpha=0.55, ec='#1565C0', lw=2)
# Route 2 Circle
c2 = plt.Circle((6.2, 2.5), 1.8, color='#A5D6A7', alpha=0.55, ec='#2E7D32', lw=2)
ax.add_patch(c1)
ax.add_patch(c2)

ax.text(2.6, 2.5, "Route $R_1$\nExclusive Stops\n$S_1 \setminus S_2$", ha='center', va='center', fontsize=8.5, fontweight='bold', color='#0D47A1')
ax.text(7.4, 2.5, "Route $R_2$\nExclusive Stops\n$S_2 \setminus S_1$", ha='center', va='center', fontsize=8.5, fontweight='bold', color='#1B5E20')
ax.text(5.0, 2.5, "Shared Stops\n$S_1 \cap S_2$\n(Intersection)", ha='center', va='center', fontsize=8.8, fontweight='bold', color='#37474F')

ax.text(5.0, 0.5, r"$J(R_1, R_2) = \frac{|S_1 \cap S_2|}{|S_1 \cup S_2|} = \frac{|S_1 \cap S_2|}{|S_1| + |S_2| - |S_1 \cap S_2|}$",
        ha='center', va='center', fontsize=11, fontweight='bold', color='#1A237E',
        bbox=dict(boxstyle="round,pad=0.4", facecolor='#F5F5F5', edgecolor='#BDBDBD'))

ax.set_title("Conceptual Illustration: Jaccard Stop Overlap Index for Candidate Transit Corridor Screening",
             fontsize=10.5, fontweight='bold', pad=10, color='#1A237E')
plt.tight_layout()
fig.savefig(f'{output_dir}/fig08_jaccard_concept.png', dpi=300)
plt.close()
print("Saved fig08_jaccard_concept.png")
print("All 8 supplementary diagrams generated successfully!")
