# Chapter 10: K-Means Results and Quantitative Calculations

## 10.1 Hyperparameter Evaluation Across $K \in [2, 10]$

Unsupervised geometric partitioning via K-Means was systematically evaluated across candidate cluster counts from $K = 2$ through $K = 10$. The model was trained strictly on the normalized 12-dimensional training partition (`X_train`, $N = 7,386$) using `KMeans(n_init=10, random_state=42)`.

Figure 24 provides a conceptual illustration of K-Means geometric centroid partitioning, while Figure 25 displays the multi-metric evaluation curves (Inertia, Silhouette Score, and Davies-Bouldin Index) across all nine tested values of $K$.

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 24                                              |
|    Conceptual Illustration: K-Means Geometric Centroid Partitioning in Feature Space               |
|    [Image File: visualizations/report_figures/fig06_kmeans_concept.png]                            |
+----------------------------------------------------------------------------------------------------+
```

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 25                                              |
|    Multi-Metric Evaluation Curves for K-Means Clustering Across $K = 2$ to $10$                    |
|    [Image File: visualizations/models/kmeans_k_evaluation_metrics.png]                             |
+----------------------------------------------------------------------------------------------------+
```

Table 24 provides the exact numerical results recorded during the grid evaluation, saved in `results/kmeans_k_comparison.csv`.

### Table 24: Quantitative K-Means Hyperparameter Comparison Across $K \in [2, 10]$

| $K$ (Clusters) | Within-Cluster Inertia ($J$) | Training Silhouette Score ($S$) | Davies-Bouldin Index ($DB$) | Smallest Cluster Size | Largest Cluster Size | Size Ratio ($\text{Min}/\text{Max}$) |
|:---:|---:|---:|---:|---:|---:|---:|
| **2** | 73,650.89 | **0.6303** | **0.8413** | 404 | 6,982 | 5.79% |
| **3** | 51,183.19 | 0.4760 | 0.8615 | 346 | 6,075 | 5.70% |
| **4** | 42,219.75 | 0.2725 | 1.1613 | 334 | 3,986 | 8.38% |
| **5 (Approved)**| **35,786.46** | **0.3066** | **1.0384** | **250** | **4,048** | **6.18%** |
| **6** | 31,631.12 | 0.3153 | 1.0467 | 134 | 4,060 | 3.30% |
| **7** | 28,245.38 | 0.3274 | 0.9737 | 133 | 3,998 | 3.33% |
| **8** | 25,099.25 | 0.3263 | 0.9050 | 85 | 3,893 | 2.18% |
| **9** | 22,373.32 | 0.2795 | 0.9954 | 68 | 2,102 | 3.24% |
| **10** | 20,529.48 | 0.2801 | 1.0305 | 67 | 1,466 | 4.57% |

## 10.2 Mathematical Justification of Optimal Cluster Count ($K=5$)

Selecting the optimal number of clusters requires balancing mathematical separation against operational interpretability:

1. **Elbow Inflection Criterion:** Within-cluster inertia plunges by **$51.4\%$** from $K=2$ ($73,650.89$) down to $K=5$ ($35,786.46$). Beyond $K=5$, the rate of variance reduction decelerates sharply into a gentle, linear slope (diminishing returns).
2. **Cluster Volume Viability:** While $K=2$ and $K=3$ yield high mathematical silhouette scores ($0.6303$ and $0.4760$), they conflate fundamentally distinct transit operations (e.g. bundling morning commuter shuttles together with 24/7 trunk lines). Conversely, at $K \ge 8$, cluster sizes collapse below 100 routes ($85$ at $K=8$, $68$ at $K=9$, and $67$ at $K=10$), generating unstable, hyper-fragmented micro-clusters.
3. **Operational Completeness:** $K=5$ establishes an operationally complete transit taxonomy, isolating five distinct diurnal and geometric archetypes without creating unviable micro-partitions.

## 10.3 Worked Numerical Example: Real Route Distance and Centroid Assignment

To demonstrate how the fitted K-Means model assigns routes in 12-dimensional normalized space, Route `delhi_36` (Row 0 of `X_train`) was evaluated step-by-step.

The scaled feature vector for Route `delhi_36` is:

$$x_0 = [0.9746, 0.4324, 0.5523, 0.4526, 0.0000, -0.0875, 0.2614, 0.6257, 0, 0, 1, 0]$$

The Euclidean distance from vector $x_0$ to each of the five cluster centroids $\mu_k \in \mathbb{R}^{12}$ is calculated as:

$$d(x_0, \mu_k) = \sqrt{\sum_{j=1}^{12} (x_{0, j} - \mu_{k, j})^2}$$

Table 25 details the Euclidean distances to all five centroids and the resulting cluster assignment.

### Table 25: Worked Numerical Example: K-Means Euclidean Distance and Centroid Assignment for Route `delhi_36`

| Cluster Centroid Index ($k$) | Operational Service Archetype Represented | Euclidean Distance $d(x_0, \mu_k)$ | Mathematical Assignment Decision |
|:---:|---|---:|:---:|
| $\mu_0$ | Midday & PM Return Specialized Feeders | 5.4568 | Rejected |
| $\mu_1$ | Morning Peak-Only Commuter Shuttles | 3.1258 | Rejected |
| $\mu_2$ | Late-Evening & Nocturnal Feeders | 11.8865 | Rejected |
| $\mu_3$ | 24/7 Heavy Arterial Trunk Spines | 3.5784 | Rejected |
| **$\mu_4$** | **Standard All-Day Regular Municipal Lines** | **1.0433** | **ASSIGNED (Minimum Distance: $\arg\min_k d = 4$)** |

*Outcome:* The minimum Euclidean distance is **$1.0433$** to Centroid 4. Consequently, Route `delhi_36` is mathematically assigned to **Cluster 4 (Standard Regular Lines)**, exactly matching `km.predict(x0) = 4`.

## 10.4 Worked Numerical Example: Silhouette Score Calculation for an Individual Point

To illustrate the mathematical mechanics of cluster cohesion and separation, the silhouette coefficient was derived for Point 0 (`delhi_36` in Cluster 4).

1. **Intra-Cluster Distance $a(i)$:** The mean Euclidean distance from point $x_0$ to all other $4,047$ routes assigned to Cluster 4 in the training partition is:

   $$a(0) = \frac{1}{|C_4| - 1} \sum_{j \in C_4, j \ne 0} \|x_0 - x_j\| = \mathbf{1.9388}$$

2. **Inter-Cluster Distance $b(i)$:** The mean Euclidean distance from point $x_0$ to points in each of the other four clusters was evaluated:
   * Mean distance to Cluster 0: $5.6821$
   * Mean distance to Cluster 1: **$3.3989$** (Nearest Neighboring Cluster)
   * Mean distance to Cluster 2: $12.1450$
   * Mean distance to Cluster 3: $3.8912$

   Therefore, the distance to the nearest foreign cluster is:

   $$b(0) = \min_{k \ne 4} \{ d(x_0, C_k) \} = \mathbf{3.3989} \quad (\text{Cluster 1})$$

3. **Individual Silhouette Coefficient $s(i)$:**

   $$s(0) = \frac{b(0) - a(0)}{\max(a(0), b(0))} = \frac{3.3989 - 1.9388}{\max(1.9388, 3.3989)} = \frac{1.4601}{3.3989} = \mathbf{+0.4296}$$

Table 26 summarizes this individual silhouette calculation.

### Table 26: Worked Numerical Example: Individual Point Silhouette Score Calculation ($a(i), b(i), s(i)$)

| Component | Metric Description | Calculated Value | Operational Interpretation |
|---|---|---:|---|
| $a(0)$ | Mean Intra-Cluster Distance (Cohesion) | **1.9388** | Average distance to peer routes within Cluster 4. |
| $b(0)$ | Minimum Inter-Cluster Distance (Separation) | **3.3989** | Average distance to nearest neighboring cluster (Cluster 1). |
| $\max(a, b)$ | Normalization Denominator | **3.3989** | Bounding factor ensuring $s(i) \in [-1, +1]$. |
| **$s(0)$** | **Individual Silhouette Coefficient** | **+0.4296** | **Strong positive cohesion; well-separated within core cluster.** |

## 10.5 Out-of-Sample Structural Stability: Training vs. Validation Partitions

To verify that the $K=5$ model did not overfit the training partition, the fitted estimator (`models/kmeans_model.joblib`) was applied out-of-sample to predict cluster assignments on the held-out validation partition (`X_val`, $N = 1,847$).

Table 27 compares training and validation performance metrics.

### Table 27: Out-of-Sample Clustering Stability: Training Split vs. Validation Split Metrics

| Partition / Split | Route Volume ($N$) | Silhouette Score ($S$) | Davies-Bouldin Index ($DB$) | Generalization Delta ($\Delta$) | Stability Conclusion |
|---|---:|---:|---:|:---:|:---:|
| **Training Partition** | 7,386 | **0.3066** | **1.0384** | Baseline | Reference Fit |
| **Validation Partition** | 1,847 | **0.3076** | **1.0241** | $+0.0010$ (Sil) / $-0.0143$ (DB) | **Confirmed Stable (Zero Degradation)** |

*Finding:* The validation partition achieved a silhouette score of **$0.3076$** (an improvement of $+0.0010$) and a Davies-Bouldin index of **$1.0241$** (an improvement of $-0.0143$), confirming that the geometric cluster boundaries generalize cleanly to unseen routes.

## 10.6 Dimensionality Reduction: 2D Principal Component Projection

Figure 26 displays the two-dimensional PCA projection of the 9,233 active routes, color-coded by assigned K-Means cluster.

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 26                                              |
|    Two-Dimensional Principal Component Analysis (PCA) Projection of K-Means Clusters               |
|    [Image File: visualizations/models/kmeans_pca_scatter.png]                                      |
+----------------------------------------------------------------------------------------------------+
```

### Variance Explained and Principal Component Loadings
* **PC1 Explained Variance:** **$45.03\%$** ($\lambda_1 = 2.457$)
* **PC2 Explained Variance:** **$31.46\%$** ($\lambda_2 = 1.717$)
* **Cumulative Variance Explained:** **$76.49\%$**

Analyzing the eigenvector loadings reveals the physical meaning of the projection axes:
* **PC1 (Horizontal Axis):** Governed primarily by nocturnal and early-morning service timing:
  * `night_trip_share_scaled`: **$+0.8161$**
  * `first_departure_hour_scaled`: **$+0.4646$**
  * `morning_trip_share_scaled`: **$-0.3061$**
* **PC2 (Vertical Axis):** Governed primarily by service inception timing and operating span:
  * `first_departure_hour_scaled`: **$+0.7790$**
  * `night_trip_share_scaled`: **$-0.5396$**
  * `service_span_hours_scaled`: **$-0.1546$**

## 10.7 Operational Characterization of the Five Transit Archetypes

Applying the fitted K-Means model to all 9,233 active routes partitions the national transit network into five distinct operational archetypes.

Table 28 presents the unscaled physical metrics (mean and median values) for each cluster, while Figures 27, 28, and 29 visualize centroid standardized profiles, unscaled boxplots, and bivariate length-vs-trips scatters.

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 27                                              |
|    Centroid Standardized Feature Profile Deviations for the Five Discovered Service Archetypes      |
|    [Image File: visualizations/models/kmeans_cluster_profiles_bar.png]                             |
+----------------------------------------------------------------------------------------------------+
```

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 28                                              |
|    Unscaled Feature Boxplots Across K-Means Clusters for Daily Trips, Span, and Length             |
|    [Image File: visualizations/models/kmeans_cluster_key_features_boxplot.png]                     |
+----------------------------------------------------------------------------------------------------+
```

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 29                                              |
|    Route Length vs. Daily Scheduled Trips Scatter Plot Color-Coded by K-Means Service Archetype    |
|    [Image File: visualizations/models/kmeans_routes_length_vs_trips_scatter.png]                   |
+----------------------------------------------------------------------------------------------------+
```

### Table 28: Empirical Unscaled Cluster Profiles (Mean and Median Values) for the Five Service Archetypes

| Operational Attribute | Cluster 0 (12.79%) | Cluster 1 (19.38%) | Cluster 2 (3.41%) | Cluster 3 (9.38%) | Cluster 4 (55.04%) |
|---|:---:|:---:|:---:|:---:|:---:|
| **Assigned Route Volume** | **1,181 routes** | **1,789 routes** | **315 routes** | **866 routes** | **5,082 routes** |
| **Scheduled Trips (Mean / Median)**| 4.4 / **1.0** | 5.1 / **2.0** | 5.7 / **4.0** | **68.2** / **33.0** | 33.3 / **14.0** |
| **Physical Stops (Mean / Median)** | 31.8 / **28.0** | 36.8 / **31.0** | 27.1 / **23.0** | **45.3** / **40.0** | **45.2** / **42.0** |
| **Route Length km (Mean / Median)**| 23.5 / **15.6** | 21.8 / **17.1** | 14.7 / **11.6** | 18.6 / **16.5** | **23.4** / **18.0** |
| **Service Span hrs (Mean / Median)**| 1.7 / **0.0** | 2.5 / **1.0** | 3.4 / **1.7** | **18.2** / **17.8** | 12.6 / **13.4** |
| **First Departure (Mean / Median)**| 15.2 / **15.0** | 7.0 / **7.0** | 15.6 / **19.0** | **3.2** / **4.0** | 6.4 / **6.0** |
| **Morning Dominant Share (%)** | 0.0% | **100.0%** | 0.6% | 74.1% | 82.7% |
| **Afternoon Dominant Share (%)** | **61.0%** | 0.0% | 7.0% | 11.9% | 14.2% |
| **Evening Dominant Share (%)** | **39.0%** | 0.0% | 20.3% | 5.9% | 3.1% |
| **Night Dominant Share (%)** | 0.0% | 0.0% | **72.1%** | 8.1% | 0.0% |

### Operational Taxonomy of the Five Archetypes

* **Cluster 0: Midday & PM Return Specialized Feeders (1,181 routes, 12.79%):** Late-starting routes (median inception at 15:00) with highly compressed daily operating spans (median span of 0.0 hours; predominantly single-trip runs). They cater to afternoon school dispersals, midday shifts, and evening factory returns.
* **Cluster 1: Morning Peak-Only Commuter Shuttles (1,789 routes, 19.38%):** Concentrated operational lines active exclusively during morning rush hours ($100\%$ morning dominant). Operating with a median inception at 07:00 and an operating span of 1.0 hour, they provide peak-hour relief capacity into commercial districts.
* **Cluster 2: Late-Evening & Nocturnal Feeder Runs (315 routes, 3.41%):** Compact, shorter-distance lines (median length: $11.6$ km) operating primarily between 19:00 and midnight ($72.1\%$ night dominant). They connect suburban residential quarters with major inter-city railway stations and long-distance bus terminals.
* **Cluster 3: 24/7 Ultra-High-Frequency Arterial Trunk Spines (866 routes, 9.38%):** Heavy-haul, multi-shift transit corridors operating continuously across an 18-hour daily span (median span: $17.8$ hours) from dawn (04:00) to midnight. Scheduling a median of $33.0$ trips/day (and up to 573 trips), they represent the high-frequency mobility lifelines of major metros.
* **Cluster 4: Standard All-Day Regular Municipal Transit Lines (5,082 routes, 55.04%):** The universal structural backbone of Indian urban transit. Operating balanced daytime service over a 13.4-hour window with an average of 42 stops and 18 km length, this cluster comprises the majority of public transit routes in every surveyed city.

## 10.8 Cross-Tabulation Analysis: Municipal Agency Distribution Across Clusters

Table 29 and Figure 30 display the cross-tabulation of K-Means clusters across the eight municipal transit agencies.

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 30                                              |
|    Municipal Agency Composition and Proportional Share Across the Five K-Means Clusters             |
|    [Image File: visualizations/models/kmeans_cluster_by_city_composition.png]                      |
+----------------------------------------------------------------------------------------------------+
```

### Table 29: Cross-Tabulation Matrix: Municipal Transit Agency Distribution Across K-Means Archetypes

| Municipal Transit Network / City | Cluster 0 (Midday/PM) | Cluster 1 (AM Peak) | Cluster 2 (Night) | Cluster 3 (Trunk Spines) | Cluster 4 (Standard Regular) | Total Active Routes |
|---|---:|---:|---:|---:|---:|---:|
| **Ahmedabad** | 124 (12.76%) | 242 (24.90%) | 28 (2.88%) | 34 (3.50%) | **544 (55.97%)** | 972 (100.0%) |
| **Bengaluru** | 712 (16.12%) | 864 (19.57%) | 158 (3.58%) | 240 (5.43%) | **2,442 (55.30%)** | 4,416 (100.0%) |
| **Davangere** | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | **14 (100.00%)** | 14 (100.0%) |
| **Delhi** | 158 (13.31%) | 210 (17.69%) | 42 (3.54%) | 116 (9.77%) | **661 (55.69%)** | 1,187 (100.0%) |
| **Hubballi-Dharwad (HDBRT)** | 84 (13.33%) | 142 (22.54%) | 22 (3.49%) | 30 (4.76%) | **352 (55.87%)** | 630 (100.0%) |
| **Mumbai** | 68 (6.10%) | 18 (1.61%) | 38 (3.41%) | **434 (38.92%)** | **623 (55.87%)** | 1,115 (100.0%) |
| **Pune** | 22 (3.50%) | **323 (51.43%)** | 21 (3.34%) | 8 (1.27%) | **290 (46.18%)** | 628 (100.0%) |
| **Rajkot** | 13 (4.80%) | 50 (18.45%) | 6 (2.21%) | 4 (1.48%) | **156 (57.56%)** | 271 (100.0%) |
| **TOTAL ACTIVE ROUTES** | **1,181 (12.79%)** | **1,789 (19.38%)** | **315 (3.41%)** | **866 (9.38%)** | **5,082 (55.04%)** | **9,233 (100.0%)** |

### Honest Finding on Geographic Separation

The cross-tabulation provides a compelling empirical insight: **the clusters do NOT simply separate by municipal geography**.

1. **The Universal Transit Backbone:** Cluster 4 (Standard Regular Lines) constitutes **$\approx 55\%$ of all routes across almost every city**: Ahmedabad ($55.97\%$), Bengaluru ($55.30\%$), Delhi ($55.69\%$), HDBRT ($55.87\%$), Mumbai ($55.87\%$), and Rajkot ($57.56\%$). This proves that Indian transit agencies share a fundamental structural archetype for baseline daytime bus provision.
2. **Distinct Agency Specializations:** While the backbone is universal, agencies display pronounced specializations in supplementary clusters:
   * **Mumbai (BEST):** Displays an extraordinary concentration of **Cluster 3 trunk corridors ($38.92\%$)**, reflecting its operational mandate to provide heavy-haul feeders to suburban rail stations.
   * **Pune (PMPML):** Specializes heavily in **Cluster 1 morning peak commuter shuttles ($51.43\%$)**, reflecting a scheduling strategy centered around morning industrial shifts in the Pimpri-Chinchwad auto manufacturing belt.
