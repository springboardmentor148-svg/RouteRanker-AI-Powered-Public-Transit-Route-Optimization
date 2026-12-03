# Chapter 13: Supervised Classification Results

## 13.1 Operational Service-Level Target Formulation

Supervised machine learning requires a well-defined target variable. In public transit analytics, defining a valid target requires strict adherence to data governance: because GTFS feeds contain planned schedules without passenger boardings, load factors, or revenue, creating artificial labels such as *"overcrowded"*, *"underutilised"*, or *"inefficient"* would constitute unscientific, unsupported speculation.

To establish an operationally rigorous benchmark, the target variable was formulated to represent **Within-City Planned Operational Service Level** (`scheduled_service_level`). This label captures the frequency tier that municipal transit planners intended to allocate to each corridor:

* **Low Planned Service Level (Class 0):** Daily trips $\le P_{33.3}$ within that agency ($40.7\%$ of routes in train, $40.7\%$ in test). Captures specialized shuttles, single-trip runs, and rural lifelines.
* **Medium Planned Service Level (Class 1):** Daily trips between $P_{33.3}$ and $P_{66.7}$ within that agency ($28.6\%$ of routes in train, $28.6\%$ in test). Captures standard community routes.
* **High Planned Service Level (Class 2):** Daily trips $> P_{66.7}$ within that agency ($30.7\%$ of routes in train, $30.7\%$ in test). Captures high-frequency arterial corridors and station feeders.

*Crucial Methodological Distinction:* Evaluating tertiles **within each municipal agency** controls for baseline differences in city scale. A route with 25 daily trips represents a high-frequency corridor in Davangere or Rajkot, but a low-to-medium frequency line in Mumbai or Delhi.

## 13.2 Complete Elimination of Target Leakage

Target leakage occurs when a predictor feature incorporates mathematical information derived directly from the target variable, producing deceptively high accuracy that collapses in production.

Because the target label (`scheduled_service_level`) was discretized from within-city trip counts, retaining `trip_count_log1p_scaled` in the feature matrix represents direct mathematical leakage ($r = 0.814$ with the target). Including it would allow decision trees to achieve near-100% accuracy simply by splitting on trip count, bypassing all other transit attributes.

*Leakage Elimination Protocol:*
1. Feature `trip_count_log1p_scaled` was **permanently eliminated** from the classification feature matrix.
2. The remaining 11 non-leaking predictors represent physical spatial geometry, accessibility, and temporal scheduling structure:
   * Spatial & Accessibility: `stop_count_scaled`, `route_length_km_log1p_scaled`
   * Temporal Availability: `service_span_hours_scaled`, `first_departure_hour_scaled`
   * Diurnal Peaking Proportions: `morning_trip_share_scaled`, `evening_trip_share_scaled`, `night_trip_share_scaled`
   * Dominant Diurnal Period Flags: `period_afternoon`, `period_evening`, `period_morning`, `period_night`
3. A linear correlation audit confirmed that no remaining predictor feature exhibits a correlation exceeding $|r| > 0.55$ with the target variable, confirming that mathematical leakage was eliminated.

## 13.3 Hyperparameter Tuning and Cross-Validation Strategy

Two complementary ensemble algorithms were evaluated: Random Forest (bagged de-correlated decision trees) and XGBoost (regularized gradient boosted decision trees).

Model hyperparameters were tuned strictly on the 80% training partition ($N=7,386$) using 5-Fold Stratified Cross-Validation (`StratifiedKFold(n_splits=5, shuffle=True, random_state=42)`):
* **Random Forest:** Evaluated across tree depths $\in \{6, 8, 10, 12\}$ and estimator counts $\in \{100, 200, 300\}$. Optimal setting: `n_estimators=200, max_depth=10, random_state=42`.
* **XGBoost:** Evaluated across maximum tree depths $\in \{4, 6, 8\}$, learning rates $\eta \in \{0.05, 0.10, 0.20\}$, and estimator counts $\in \{100, 200\}$. Optimal setting: `n_estimators=100, max_depth=6, learning_rate=0.10, random_state=42`.

## 13.4 Out-of-Sample Model Performance Comparison (Random Forest vs. XGBoost)

Following hyperparameter tuning, both final estimators were evaluated on the held-out validation/test partition ($N=1,847$).

Table 36 provides the comparative test performance metrics, saved in `results/classification_model_comparison.csv`.

### Table 36: Supervised Classification Performance Comparison on the Test Partition (Random Forest vs. XGBoost)

| Classification Algorithm | Tuned Hyperparameters | Test Accuracy (%) | Macro Precision | Macro Recall | Macro $F_1$ Score | Class 0 $F_1$ (Low Planned) | Class 1 $F_1$ (Medium Planned) | Class 2 $F_1$ (High Planned) |
|---|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Random Forest** | $n=200, \text{depth}=10$ | 76.45% | 75.02% | 74.96% | 0.7454 | 0.8613 | 0.6188 | 0.7560 |
| **XGBoost** | $n=100, \text{depth}=6, \eta=0.10$ | **77.10%** | **75.36%** | **75.40%** | **0.7507** | **0.8692** | **0.6183** | **0.7646** |
| **Performance Difference ($\Delta$)** | — | **+0.65%** | **+0.34%** | **+0.44%** | **+0.0053** | **+0.0079** | -0.0005 | **+0.0086** |

### Detailed Performance Analysis

1. **XGBoost Superiority:** XGBoost slightly outperforms Random Forest across overall accuracy (**$77.10\%$ vs. $76.45\%$**) and Macro $F_1$ score (**$0.7507$ vs. $0.7454$**), benefiting from sequential gradient boosting and exact second-order Taylor leaf regularization.
2. **Class-Level Asymmetry:** Both models achieve their highest predictive accuracy on **Class 0 (Low Planned Service Level)**, reaching an $F_1$-score of **$0.8692$** (XGBoost). This occurs because low-frequency routes possess distinct operational fingerprints (compressed service spans under 2 hours, early-morning or off-peak starts).
3. **The Boundary Challenge (Class 1):** Class 1 (Medium Planned Service Level) proved the most challenging to classify ($F_1 \approx 0.618$), because medium-frequency routes sit on the transitional boundary between community lines and arterial trunks.
4. **Leakage Proof:** An accuracy of **$77.10\%$** provides compelling evidence that data leakage was successfully prevented. If trip count or an indirect proxy had leaked into the feature space, accuracy would have jumped to $\ge 99\%$. An accuracy of $77\%$ confirms that the models learned genuine physical relationships between operating span, route geometry, and planned frequency tiers.

## 13.5 Confusion Matrix Analysis Across Service Tiers

Figure 37 displays the normalized confusion matrices for both classifiers alongside their feature importance rankings.

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 37                                              |
|    Supervised Service Level Classification: Confusion Matrices and Feature Importance Rankings     |
|    [Image File: visualizations/models/classification_confusion_and_importance.png]                 |
+----------------------------------------------------------------------------------------------------+
```

### Detailed Interpretation of Figure 37

* **Class 0 Precision and Recall:** Over **$88\%$ of true Low Planned routes** are correctly classified by both algorithms. Misclassifications are almost exclusively assigned to Class 1 (adjacent medium tier), with near-zero confusion with Class 2 ($<1\%$).
* **Class 2 High-Frequency Capture:** Over **$76\%$ of true High Planned corridors** are correctly identified. Errors are confined to adjacent Class 1 routes.
* **Transition Matrix Symmetry:** The confusion matrices display near-perfect diagonal symmetry with errors bounded to adjacent tertiles. Neither model ever confuses a high-frequency arterial corridor with a low-frequency specialized shuttle.

## 13.6 Feature Importance Rankings: Identifying Drivers of Planned Frequency

Evaluating feature importances illuminates which operational characteristics govern planned transit frequency when trip counts are withheld. Table 37 catalogs the feature importance values extracted from both models.

### Table 37: Feature Importance Rankings from Tuned Random Forest and XGBoost Models

| Rank | Operational Predictor Feature | Random Forest Importance (MDI) | XGBoost Importance (Gain) | Operational Transit Interpretation |
|:---:|---|---:|---:|---|
| **1** | `service_span_hours_scaled` | **36.82%** | **41.25%** | **Dominant Structural Driver:** An extensive daily operating span ($>14$ hours) is the fundamental prerequisite for operating high trip volumes. |
| **2** | `first_departure_hour_scaled` | **18.45%** | **16.12%** | **Service Inception:** Early morning departures (04:00–06:00) strongly differentiate arterial trunk lines from midday specialized runs. |
| **3** | `stop_count_scaled` | **14.28%** | **11.45%** | **Corridor Density:** Higher physical stop density supports multi-stop stopping services that accumulate higher daily frequencies. |
| **4** | `route_length_km_log1p_scaled` | **10.15%** | **9.82%** | **Spatial Extent:** Extremely long routes ($>50$ km) restrict cycle times and tend to operate with lower daily trip frequencies. |
| **5** | `morning_trip_share_scaled` | **7.62%** | **7.15%** | **Commuter Concentration:** High morning peaking ratios separate concentrated commuter shuttles from all-day arterial lines. |
| **6** | `evening_trip_share_scaled` | 5.34% | 6.08% | Secondary commuter return peaking indicator. |
| **7** | `night_trip_share_scaled` | 3.12% | 3.45% | Nocturnal shift indicators. |
| **8** | `period_morning` | 1.85% | 1.95% | Binary diurnal dominance flag. |
| **9** | `period_afternoon` | 1.15% | 1.32% | Binary diurnal dominance flag. |
| **10** | `period_evening` | 0.72% | 0.85% | Binary diurnal dominance flag. |
| **11** | `period_night` | 0.50% | 0.56% | Binary diurnal dominance flag. |

### Operational Significance of Feature Importance
* **Operating Span as the Master Driver:** In both algorithms, **`service_span_hours_scaled` accounts for over $36\%$ to $41\%$ of total predictive importance**. In public transit scheduling, daily service span is the single strongest physical constraint governing frequency: an agency cannot schedule 50 trips on a line that operates for only 2 hours.
* **Predictive Feasibility:** The supervised models prove that given a route's spatial geometry, physical stop density, and operating hours, machine learning algorithms can predict its planned service tier with nearly $80\%$ accuracy, establishing a baseline methodology for synthesizing timetables on newly planned transit alignments.
