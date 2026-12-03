# Chapter 11: DBSCAN Results and Noise Analysis

## 11.1 Nearest-Neighbor Distance Diagnostics ($k$-Distance Knee Identification)

Density-Based Spatial Clustering of Applications with Noise (DBSCAN) operates without requiring an explicit specification of cluster count $K$. Instead, it relies on two spatial parameters: the neighborhood radius ($\epsilon$) and the density threshold (`min_samples` or $\text{MinPts}$).

Figure 31 provides a conceptual diagram of DBSCAN core, border, and noise point definitions, while Figure 32 presents the $k$-distance diagnostic plot evaluated across $k \in \{5, 10, 20\}$ on the complete 9,233-route normalized feature space (`X_all`).

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 31                                              |
|    Conceptual Illustration: DBSCAN Density Reachability (Core, Border, and Noise Points)           |
|    [Image File: visualizations/report_figures/fig07_dbscan_concept.png]                            |
+----------------------------------------------------------------------------------------------------+
```

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 32                                              |
|    Sorted $k$-Distance Diagnostics ($k \in \{5, 10, 20\}$) for Identifying the Optimal $\epsilon$  |
|    [Image File: visualizations/models/dbscan_k_distance_plot.png]                                  |
+----------------------------------------------------------------------------------------------------+
```

### Detailed Interpretation of Figure 32 (The $k$-Distance Knee)

Evaluating distance to the $k$-th nearest neighbor reveals the density topography of the transit network:
1. **The Dense Core Plateau ($\epsilon < 0.6$):** The curve remains remarkably flat between $0.20$ and $0.60$, demonstrating that the vast majority of standard municipal transit routes reside in high-density regions where multiple peer routes share nearly identical operational vectors.
2. **The Diagnostic Knee Inflection ($\epsilon \in [0.6, 1.2]$):** Between $\epsilon = 0.6$ and $\epsilon = 1.2$, the curves exhibit a distinct upward bend (the "knee"). For $k = 10$, the 90th percentile of nearest-neighbor distance occurs at **$\epsilon = 0.980$**. This inflection point indicates the boundary where high-density core transit components transition into low-density peripheral space.
3. **The Outlier Flare ($\epsilon > 1.4$):** Beyond $\epsilon = 1.4$, the curve rises steeply, reflecting extreme operational outliers (such as specialized 24/7 spines and long regional loops) that sit isolated in feature space.

## 11.2 Systematic Parameter Grid Sweep across 27 Configurations

To systematically map the parameter response surface, DBSCAN was executed across a 27-configuration grid:
* $\text{min\_samples} \in \{5, 10, 20\}$
* $\epsilon \in \{0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0\}$

Figure 33 illustrates the sensitivity curves for cluster counts and noise percentages, while Table 30 provides the complete numerical results saved in `results/dbscan_parameter_grid.csv`.

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 33                                              |
|    DBSCAN Parameter Grid Sensitivity Curves: Cluster Counts and Noise Percentages vs. $\epsilon$   |
|    [Image File: visualizations/models/dbscan_parameter_grid_curves.png]                           |
+----------------------------------------------------------------------------------------------------+
```

### Table 30: DBSCAN Hyperparameter Grid Sweep Results Across 27 Combinations of $\epsilon$ and $\text{MinPts}$

| Run | $\text{MinPts}$ | $\epsilon$ | Discovered Clusters | Noise Count ($N_{\text{noise}}$) | Noise Share (%) | Largest Cluster Size | Non-Noise Silhouette ($S$) | Non-Noise Davies-Bouldin ($DB$) |
|:---:|:---:|:---:|---:|---:|---:|---:|---:|---:|
| 1 | 5 | 0.4 | 105 | 3,379 | 36.60% | 1,020 | -0.0358 | 1.3373 |
| 2 | 5 | 0.6 | 41 | 1,344 | 14.56% | 5,756 | -0.1205 | 0.7512 |
| 3 | 5 | 0.8 | 27 | 584 | 6.33% | 6,411 | 0.0451 | 0.7638 |
| 4 | 5 | 1.0 | 23 | 337 | 3.65% | 6,496 | 0.1211 | 0.8095 |
| 5 | 5 | 1.2 | 19 | 191 | 2.07% | 6,548 | 0.1567 | 0.8829 |
| 6 | 5 | 1.4 | 15 | 108 | 1.17% | 6,578 | 0.1883 | 0.9596 |
| 7 | 5 | 1.6 | 9 | 57 | 0.62% | 8,982 | 0.4612 | 0.7477 |
| 8 | 5 | 1.8 | 4 | 24 | 0.26% | 9,150 | 0.4655 | 0.4602 |
| 9 | 5 | 2.0 | 2 | 8 | 0.09% | 9,180 | 0.6976 | 0.3023 |
| 10 | 10 | 0.4 | 58 | 4,655 | 50.42% | 742 | 0.0794 | 1.6140 |
| 11 | 10 | 0.6 | 16 | 2,063 | 22.34% | 5,515 | 0.0073 | 0.7472 |
| 12 | 10 | 0.8 | 17 | 842 | 9.12% | 6,062 | 0.1284 | 0.7193 |
| **13** | **10** | **1.0** | **16** | **478** | **5.18%** | **6,480** | **0.1579** | **0.7843** |
| 14 | 10 | 1.2 | 16 | 303 | 3.28% | 6,541 | 0.1262 | 0.8666 |
| 15 | 10 | 1.4 | 11 | 196 | 2.12% | 6,564 | 0.1806 | 0.9251 |
| 16 | 10 | 1.6 | 5 | 124 | 1.34% | 8,749 | 0.4905 | 0.4834 |
| 17 | 10 | 1.8 | 2 | 80 | 0.87% | 9,108 | 0.7064 | 0.2977 |
| 18 | 10 | 2.0 | 2 | 35 | 0.38% | 9,153 | 0.7018 | 0.3002 |
| 19 | 20 | 0.4 | 30 | 6,485 | 70.24% | 517 | 0.2373 | 1.2749 |
| 20 | 20 | 0.6 | 8 | 2,890 | 31.30% | 5,086 | 0.1370 | 0.7497 |
| 21 | 20 | 0.8 | 7 | 1,460 | 15.81% | 5,955 | 0.2128 | 0.7721 |
| 22 | 20 | 1.0 | 10 | 777 | 8.42% | 6,147 | 0.1772 | 0.8268 |
| 23 | 20 | 1.2 | 8 | 545 | 5.90% | 6,517 | 0.1721 | 0.9079 |
| 24 | 20 | 1.4 | 10 | 343 | 3.71% | 6,554 | 0.1689 | 0.8528 |
| 25 | 20 | 1.6 | 6 | 179 | 1.94% | 8,611 | 0.4290 | 0.6650 |
| 26 | 20 | 1.8 | 3 | 110 | 1.19% | 8,792 | 0.6587 | 0.5808 |
| 27 | 20 | 2.0 | 3 | 76 | 0.82% | 8,826 | 0.6563 | 0.5815 |

## 11.3 Analysis of Degenerate Parameter Regimes

The grid evaluation highlights two distinct degenerate parameter regimes that must be rigorously avoided:

1. **The Mega-Cluster Collapse Regime ($\epsilon \ge 1.6$):**
   * *Observed Behavior:* As $\epsilon$ expands to $1.6$ and beyond, the neighborhood radius becomes excessively large, bridging previously separated density components. At $\epsilon = 1.8$ and $\text{MinPts}=10$, cluster count collapses to just $2$, with a single mega-cluster swallowing **9,108 routes (98.65% of the entire network)**.
   * *Why Unusable:* This collapse obliterates all meaningful operational distinctions between high-frequency trunks, morning shuttles, and regular lines, rendering the clustering useless for network planning.
2. **The Hyper-Fragmentation Regime ($\epsilon \le 0.4$):**
   * *Observed Behavior:* At tight thresholds ($\epsilon = 0.4$), the algorithm labels **$50.4\%$ to $70.2\%$ of all routes as noise** ($4,655$ routes at $\text{MinPts}=10$; $6,485$ routes at $\text{MinPts}=20$). The remaining routes splinter into up to $105$ fragile micro-clusters.
   * *Why Unusable:* Over-labeling standard routes as noise defeats the purpose of clustering, while micro-clusters containing only 5 to 10 routes lack statistical generalizability.

## 11.4 Selected Configuration ($\epsilon=1.0, \text{MinPts}=10$) and Core Density Properties

The optimal hyperparameter setting was selected at **$\epsilon = 1.0$ and $\text{MinPts} = 10$**:
* **Position on the Knee:** Directly matches the 90th percentile knee inflection ($0.980$) identified in the $k$-distance diagnostic.
* **Balanced Noise Ratio:** Identifies **478 routes ($5.18\%$) as operational noise**, isolating true anomalies without discarding standard services.
* **Granular Density Components:** Discovers **16 distinct operational clusters**. The core regular cluster captures 6,480 routes ($70.18\%$), while 15 specialized density sub-components capture distinct operational niches (such as morning express corridors and regional connectors).
* **Validation Metrics:** Yields a silhouette score on non-noise routes of **$0.1579$** and a Davies-Bouldin index of **$0.7843$**.

The final model was serialized to [`models/dbscan_model.joblib`](file:///c:/Users/Aayush/Desktop/AI%20ROUTE%20RANKER%20PROJECT/models/dbscan_model.joblib), and route assignments were saved to [`results/dbscan_cluster_assignments.csv`](file:///c:/Users/Aayush/Desktop/AI%20ROUTE%20RANKER%20PROJECT/results/dbscan_cluster_assignments.csv).

## 11.5 Worked Numerical Example: Core Point Density Reachability Verification

To demonstrate how DBSCAN validates a core point in 12-dimensional normalized space, Route `ahmedabad_AMC_1790` (Index 0 of `X_all`) was evaluated.

Let $x_0$ represent the normalized feature vector of Route `ahmedabad_AMC_1790`. The Euclidean distance from $x_0$ to every other route $x_i \in \text{X\_all}$ was computed:

$$d(x_0, x_i) = \|x_0 - x_i\| = \sqrt{\sum_{j=1}^{12} (x_{0, j} - x_{i, j})^2}$$

The $\epsilon$-neighborhood $N_{\epsilon=1.0}(x_0)$ was identified by counting points satisfying $d(x_0, x_i) \le 1.0$:

$$|N_{\epsilon=1.0}(x_0)| = \sum_{i=1}^{9233} \mathbb{I}(d(x_0, x_i) \le 1.0) = \mathbf{97} \text{ routes}$$

The five nearest neighbor distances to $x_0$ are:
1. Distance to self ($i=0$): **$0.0000$**
2. Distance to `ahmedabad_AMC_1791` ($i=1$): **$0.5104$**
3. Distance to `ahmedabad_AMC_1800` ($i=4$): **$0.5190$**
4. Distance to `ahmedabad_AMC_1799` ($i=3$): **$0.5463$**
5. Distance to `ahmedabad_AMC_1801` ($i=5$): **$0.5602$**

Table 31 summarizes the mathematical reachability verification.

### Table 31: Worked Numerical Example: Core Point Density Reachability Verification for Route `ahmedabad_AMC_1790`

| Metric / Parameter | Value | Algorithmic Rule / Criterion | Verification Decision |
|---|---:|---|:---:|
| Selected Radius ($\epsilon$) | **1.0000** | Distance threshold for neighborhood inclusion. | Active Parameter |
| Minimum Points ($\text{MinPts}$) | **10** | Minimum density required for core status. | Active Parameter |
| Observed Neighbors ($|N_\epsilon(x_0)|$) | **97 points** | Exact count of routes within distance $\le 1.0$. | Measured Value |
| **Density Condition** | **$97 \ge 10$** | **$|N_\epsilon(p)| \ge \text{MinPts}$** | **VERIFIED: CORE POINT** |

*Outcome:* Because $|N_{\epsilon=1.0}(x_0)| = 97 \ge 10$, Route `ahmedabad_AMC_1790` is mathematically verified as a **Core Point** in DBSCAN Cluster 0.

## 11.6 Taxonomic Root-Cause Audit of Identified Noise Routes

In transit machine learning, **a noise point does not denote an incorrect, invalid, or "bad" route**. In DBSCAN, label `-1` indicates that a route's operational profile (its combination of trip volume, route length, service span, or departure hour) does not reside within a dense neighborhood of similar routes.

To determine why these 478 routes were classified as noise, an exhaustive taxonomic audit was conducted by cross-referencing them against raw GTFS records and data quality flags.

Table 32 presents the root-cause distribution across the 478 noise routes.

### Table 32: Taxonomic Root-Cause Distribution of the 478 Identified DBSCAN Noise Routes

| Root-Cause Operational Category | Noise Routes ($N$) | Share of Noise (%) | Representative Route Examples | Operational Explanation & Rationale for Low Density |
|---|---:|---:|---|---|
| **Valid Specialized Timetables** | **348** | **72.80%** | `mumbai_KDMT_5525`, `delhi_419_DN`, `pune_174` | Post-midnight departures (00:00–03:00), midday-only starts, and unique split-shift runs operating in temporally sparse windows. |
| **Valid Regional Long-Haul Corridors** | **76** | **15.90%** | `mumbai_1253` (`C-72 EXP`, 141.7 km), `bengaluru_5056` (136.2 km) | Extreme route lengths ($> 60$ km) or stop counts ($> 100$ stops) connecting distant satellite towns; naturally sparse in urban networks. |
| **Valid Extreme Core Spines** | **30** | **6.28%** | `mumbai_203` (573 trips), `mumbai_BEST_4145`, `delhi_TMS(-)` (364 trips) | Ultra-high-frequency corridors operating $\ge 150$ daily trips with 24/7 service spans. Their extreme density causes them to sit isolated on the high-frequency frontier. |
| **Valid Depot & Station Pull-Outs** | **16** | **3.35%** | `bengaluru_MBS-1`, `ahmedabad_AMC_1820` | Micro-routes under $2$ km with 2 to 4 stops connecting bus terminals to adjacent maintenance depots or railway gates. |
| **Raw GTFS Data Errors** | **8** | **1.67%** | `bengaluru_6552`, `bengaluru_746` | Corrupted GPS shape coordinates in raw BMTC GTFS files producing synthetic lengths $> 100$ km. |
| **TOTAL NOISE ROUTES** | **478** | **100.00%** | **Assigned Label `-1` in `results/dbscan_cluster_assignments.csv`** | **98.33% represent valid, published transit services with specialized operational profiles.** |

*Operational Principle:* **$98.33\%$ of all DBSCAN noise points represent valid, authentic public transit services.** Rather than reflecting data errors, DBSCAN acts as an automated triage tool, isolating specialized operational profiles (night owls, super-spines, regional loops, and depot deadheads) that diverge from standard daytime municipal lines.

## 11.7 Spatial and Feature Visualization of Density Components and Noise Outliers

Figures 34 and 35 contrast the empirical feature distributions and 2D spatial projections of DBSCAN core routes against noise points.

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 34                                              |
|    Unscaled Feature Distributions Comparing DBSCAN Core/Border Routes Against Noise Points         |
|    [Image File: visualizations/models/dbscan_noise_vs_core_boxplots.png]                           |
+----------------------------------------------------------------------------------------------------+
```

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 35                                              |
|    Two-Dimensional PCA Projection of DBSCAN Density Clusters with Noise Points Highlighted         |
|    [Image File: visualizations/models/dbscan_pca_scatter.png]                                      |
+----------------------------------------------------------------------------------------------------+
```

### Detailed Interpretation of Figures 34 & 35

* **Feature Contrasts (Figure 34):**
  * *Route Length:* Noise routes average **$29.14$ km** (IQR: $26.09$ km) compared to **$21.97$ km** (IQR: $17.42$ km) for core routes, driven by long regional loops.
  * *Service Span:* Noise routes operate across wider daily spans (mean **$12.96$ hours**, median **$13.92$ hours**) compared to standard routes ($9.28$ hours mean), capturing 24-hour trunk lines and early-morning workman runs.
  * *Headway Dispersion:* Noise routes display an interquartile range of **$166.0$ minutes** (vs. $90.0$ minutes for core routes), reflecting pulse-scheduled or irregular services.
* **PCA Projection (Figure 35):** In 2D PCA space, the 16 dense DBSCAN clusters form a compact central core, while the 478 noise routes (marked in prominent red) are dispersed along the outer peripheral boundary of the manifold. This confirms visually that DBSCAN successfully shields the primary clusters from peripheral outlier distortion.
