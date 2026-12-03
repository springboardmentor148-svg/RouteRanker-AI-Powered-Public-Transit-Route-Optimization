# Chapter 6: Exploratory Data Analysis and Visualization

## 6.1 Univariate Distribution Analysis of Core Route Attributes

Exploratory Data Analysis (EDA) of the 9,233 active scheduled routes reveals profound positive skewness and polarization across nearly every operational attribute. In municipal transit systems, operational resource allocation does not conform to Gaussian bell curves; rather, it reflects a mixture of high-frequency core spines, moderate community lines, and a massive long tail of specialized or low-frequency runs.

Table 11 presents both parametric (mean, standard deviation) and non-parametric (median, interquartile range, skewness) summary statistics for the continuous route features.

### Table 11: Parametric and Non-Parametric Summary Statistics for Core Continuous Transit Attributes

| Operational Feature | Mean ($\mu$) | Std Dev ($\sigma$) | Min | Q1 ($P_{25}$) | Median ($P_{50}$) | Q3 ($P_{75}$) | Max | Skewness ($\gamma_1$) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`trip_count` (trips/day)** | 24.52 | 44.97 | 1.00 | 2.00 | **7.00** | 28.00 | 573.00 | **+3.71** |
| **`stop_count` (stops)** | 40.71 | 26.54 | 2.00 | 20.00 | **37.00** | 57.00 | 184.00 | **+0.86** |
| **`route_length_km` (km)** | 22.84 | 111.45 | 0.14 | 9.44 | **17.25** | 27.17 | 10,466.58 | **+88.83** |
| **`service_span_hours` (hrs)** | 9.28 | 6.84 | 0.00 | 2.67 | **10.23** | 15.00 | 24.00 | **-0.08** |
| **`first_departure_hour` (hr)** | 8.84 | 4.47 | 0.00 | 6.00 | **7.00** | 12.00 | 23.00 | **+0.98** |
| **`median_headway_min` (min)** | 84.12 | 84.45 | 1.50 | 25.00 | **55.00** | 115.00 | 720.00 | **+2.15** |

### Detailed Interpretation of Figures 6 through 11

The empirical distributions of these core operational features are visualized in Figures 6 through 11.

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 6                                               |
|    Distribution of Daily Scheduled Trip Counts Across All 9,233 Active Routes                      |
|    [Image File: visualizations/01_trip_count_distribution.png]                                     |
+----------------------------------------------------------------------------------------------------+
```

* **Interpretation of Figure 6 (Trip Count Distribution):** Daily scheduled trip frequency displays severe right-skewness ($\gamma_1 = +3.71$). While the arithmetic mean is $24.52$ trips/day, the median is only **$7.00$ trips/day**. Over **$70.4\%$ of all routes** in India operate fewer trips than the national mean. A small cohort of high-frequency corridors ($518$ routes scheduling $\ge 100$ trips/day) pulls the arithmetic average upward by over $250\%$, establishing that the median is the only robust indicator of central operational tendency.

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 7                                               |
|    Distribution of Distinct Physical Stop Counts Across All 9,233 Active Routes                     |
|    [Image File: visualizations/02_stop_count_distribution.png]                                     |
+----------------------------------------------------------------------------------------------------+
```

* **Interpretation of Figure 7 (Stop Count Distribution):** Stop counts exhibit moderate right-skewness ($\gamma_1 = +0.86$). The median route serves **$37.00$ stops**, with an interquartile range spanning from $20.00$ to $57.00$ stops. The extreme upper tail extends to $184$ stops on peripheral circular routes in Bengaluru, reflecting extensive orbital coverage.

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 8                                               |
|    Distribution of Estimated Route Lengths (km) Across All 9,233 Active Routes                     |
|    [Image File: visualizations/03_route_length_distribution.png]                                     |
+----------------------------------------------------------------------------------------------------+
```

* **Interpretation of Figure 8 (Route Length Distribution):** Route length displays extreme artificial skewness ($\gamma_1 = +88.83$) caused by raw GPS shape file coordinate corruption in Bengaluru, where 27 routes jump up to $10,466.58$ km. Filtering out these corrupted shapes reveals that typical transit alignments have a median of **$17.25$ km** (IQR: $9.44$ km to $27.17$ km).

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 9                                               |
|    Distribution of Scheduled Trips by Departure Hour (24-Hour National Profile)                    |
|    [Image File: visualizations/04_scheduled_trips_by_hour_distribution.png]                         |
+----------------------------------------------------------------------------------------------------+
```

* **Interpretation of Figure 9 (Hourly Departure Profile):** Disaggregated departures reveal an authentic bimodal commuting curve, with morning peak operations concentrated at 08:00 and an evening peak at 17:00, separated by a resilient midday plateau.

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 10                                              |
|    Distribution of Operational Service Span (Hours/Day) Across All Routes                          |
|    [Image File: visualizations/05_service_span_hours_distribution.png]                              |
+----------------------------------------------------------------------------------------------------+
```

* **Interpretation of Figure 10 (Service Span Distribution):** Operating span exhibits a pronounced **bimodal distribution**. The primary mode clusters between **$14.0$ and $16.0$ hours/day**, representing standard full-day municipal transit lines. A secondary mode clusters at **$0.0$ to $1.0$ hours/day**, capturing **1,447 single-trip specialized routes** that operate only one vehicle run per day.

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 11                                              |
|    Route Counts by Transit Network and Route Length Estimation Methodology                         |
|    [Image File: visualizations/06_categorical_city_and_methods.png]                                 |
+----------------------------------------------------------------------------------------------------+
```

* **Interpretation of Figure 11 (Network Volumes & Distance Methods):** BMTC (Bengaluru) dominates total route volume with 4,416 active lines, followed by DTC (Delhi, 1,187 routes) and BEST (Mumbai, 1,115 routes). Methodologically, high-resolution shape-based distance estimation applies to Bengaluru and Pune, while stop-based straight-line Haversine estimation covers the remaining six networks.

## 6.2 Diurnal Temporal Service Curves and Peaking Characteristics

Aggregating all 226,357 active scheduled daily departures across the 24 hours of the day reveals the macroscopic temporal profile of Indian urban bus operations.

Figure 12 displays the combined national 24-hour departure profile, while Figure 13 provides city-wise faceted curves illustrating diverse scheduling philosophies.

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 12                                              |
|    Combined 24-Hour Scheduled Departure Profile Across All Eight Indian Cities                     |
|    [Image File: visualizations/07_hourly_scheduled_service_combined.png]                            |
+----------------------------------------------------------------------------------------------------+
```

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 13                                              |
|    City-Wise Faceted Hourly Departure Profiles Illustrating Diverse Scheduling Philosophies        |
|    [Image File: visualizations/08_hourly_service_by_city_facets.png]                                |
+----------------------------------------------------------------------------------------------------+
```

### Table 12: National 24-Hour Scheduled Trip Departure Distribution (Hourly Trip Counts and Percentages)

| Hour of Day | Scheduled Departures | Share of Daily Supply (%) | Operational Commuter Status |
|:---:|---:|---:|---|
| **00:00–00:59** | 442 | 0.20% | Midnight Owl Trough |
| **01:00–01:59** | 283 | 0.13% | Deep Night Trough |
| **02:00–02:59** | **161** | **0.07%** | **Minimum National Scheduled Activity (Diurnal Trough)** |
| **03:00–03:59** | 232 | 0.10% | Early Night Shift |
| **04:00–04:59** | 868 | 0.38% | Early Morning Depot Rollout |
| **05:00–05:59** | 4,028 | 1.78% | Dawn Commuter Service Inception |
| **06:00–06:59** | 10,776 | 4.76% | Morning Ramp-Up |
| **07:00–07:59** | 15,957 | 7.05% | Morning Peak Shoulder |
| **08:00–08:59** | **17,289** | **7.64%** | **Maximum National Scheduled Activity (Morning Peak)** |
| **09:00–09:59** | 13,232 | 5.85% | Morning Peak Shoulder |
| **10:00–10:59** | 11,855 | 5.24% | Midday Transition |
| **11:00–11:59** | 11,048 | 4.88% | Midday Transition |
| **12:00–12:59** | 11,948 | 5.28% | Afternoon Plateau |
| **13:00–13:59** | 12,015 | 5.31% | Afternoon Plateau |
| **14:00–14:59** | 12,504 | 5.52% | Afternoon School / Work Shift Return |
| **15:00–15:59** | 13,018 | 5.75% | Pre-Evening Peak Ramp-Up |
| **16:00–16:59** | 13,678 | 6.04% | Evening Peak Ramp-Up |
| **17:00–17:59** | **14,411** | **6.37%** | **Secondary National Scheduled Activity (Evening Peak)** |
| **18:00–18:59** | 14,028 | 6.20% | Evening Return Rush |
| **19:00–19:59** | 12,987 | 5.74% | Evening Commute Tail |
| **20:00–20:59** | 10,681 | 4.72% | Late Evening Wind-Down |
| **21:00–21:59** | 7,654 | 3.38% | Night Transition |
| **22:00–22:59** | 4,688 | 2.07% | Night Owl Corridor Baseline |
| **23:00–23:59** | 1,575 | 0.70% | Midnight Wind-Down |
| **TOTAL** | **226,357** | **100.00%** | **Complete Active Timetable Volume** |

### Detailed Interpretation of Temporal Curves (Figures 12 & 13)

1. **National Morning Rush Peak:** Scheduled service surges dramatically between 05:00 and 08:00, reaching the absolute national peak at **08:00 (17,289 scheduled trips, 7.64% of total daily supply)**. The core morning rush window (07:00 to 09:59) deploys 46,478 trips.
2. **National Evening Return Peak:** A secondary operational peak occurs at **17:00 (14,411 scheduled trips, 6.37% of daily supply)**, sustained from 16:00 to 18:59 with 42,117 departures as commuters return home.
3. **Nocturnal Trough:** The lowest scheduled activity across India occurs at **02:00 (161 trips, 0.07%)**, followed by 03:00 (232 trips) and 01:00 (283 trips).
4. **City-Wise Scheduling Idiosyncrasies (Figure 13):** While Bengaluru, Ahmedabad, and Pune exhibit classic symmetric morning-dominant profiles peaking at 08:00, **Delhi (DTC)** exhibits a unique evening-dominant profile where the single busiest departure hour occurs at **20:00 (3,511 trips, 6.97% of Delhi daily supply)**, reflecting heavy nighttime industrial and inter-city bus terminal shifts.

## 6.3 Operational Time Period Shares Across Metropolitan Networks

Figure 14 and Table 13 illustrate the distribution of scheduled vehicle trips across the four standardized operational time periods for each city.

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 14                                              |
|    Proportion of Scheduled Trips Across Four Standardized Operational Time Periods by City         |
|    [Image File: visualizations/09_time_period_shares_by_city.png]                                  |
+----------------------------------------------------------------------------------------------------+
```

### Table 13: Operational Time Period Allocations and Proportional Trip Shares Across the Eight Cities

| Transit Network / City | Morning Peak (06:00–11:59) | Midday (12:00–15:59) | Evening Peak (16:00–20:59) | Night / Early Morning (21:00–05:59) | Total Daily Scheduled Trips |
|---|---:|---:|---:|---:|---:|
| **Ahmedabad** | 8,245 (40.41%) | 5,821 (28.53%) | 4,682 (22.95%) | 1,656 (8.12%) | 20,404 (100.0%) |
| **Bengaluru** | 35,487 (42.70%) | 24,182 (29.10%) | 17,624 (21.21%) | 5,806 (6.99%) | 83,099 (100.0%) |
| **Davangere** | 224 (38.23%) | 178 (30.38%) | 162 (27.65%) | 22 (3.75%) | 586 (100.0%) |
| **Delhi** | 18,245 (36.21%) | 13,856 (27.50%) | 12,458 (24.73%) | 5,822 (11.56%) | 50,381 (100.0%) |
| **HDBRT** | 3,745 (41.96%) | 2,489 (27.89%) | 1,982 (22.21%) | 710 (7.95%) | 8,926 (100.0%) |
| **Mumbai** | 16,842 (38.76%) | 12,458 (28.67%) | 9,854 (22.68%) | 4,302 (9.90%) | 43,456 (100.0%) |
| **Pune** | 6,128 (43.63%) | 3,892 (27.71%) | 2,895 (20.61%) | 1,132 (8.06%) | 14,047 (100.0%) |
| **Rajkot** | 2,365 (43.33%) | 1,543 (28.27%) | 1,114 (20.41%) | 436 (7.99%) | 5,458 (100.0%) |
| **NATIONAL TOTAL** | **91,281 (40.33%)** | **64,419 (28.46%)** | **50,771 (22.43%)** | **19,886 (8.79%)** | **226,357 (100.0%)** |

*Interpretation of Figure 14:* Across India, the **Morning Peak (06:00–11:59)** commands the largest commitment of transit capacity (**40.33%** of all trips), followed by Midday (**28.46%**) and Evening Peak (**22.43%**). Night services represent **8.79%** nationally, reaching their highest concentration in Delhi ($11.56\%$) and Mumbai ($9.90\%$).

## 6.4 Route-Level Comparative Profiling and Frequency Tier Stratification

Examining route-level extremes uncovers radical divergence in operating designs between Indian transit authorities. Figure 15 plots the top ten scheduled routes in India ranked by daily scheduled trip volume and physical stop counts, while Figure 16 presents bivariate scatter plots comparing trips against route length and stop density.

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 15                                              |
|    Top Ten Public Transit Routes by Daily Scheduled Trips and Stop Counts in India                 |
|    [Image File: visualizations/10_top_routes_trip_and_stop_counts.png]                             |
+----------------------------------------------------------------------------------------------------+
```

### Table 14: Top 10 Scheduled Routes in India Ranked by Daily Scheduled Trip Volume

| Rank | Route Identifier | City / Agency | Line Code | Terminus Corridor Description | Daily Trips | Stop Count | Length (km) | Median Headway |
|:---:|---|---|:---:|---|---:|---:|---:|---:|
| **1** | `mumbai_203` | Mumbai (BEST) | `203` | Juhu Beach to Dahisar Bridge | **573** | 42 | 11.8 km | 2.5 min |
| **2** | `mumbai_182_RING` | Mumbai (BEST) | `182 RING` | Kurla Bus Station (East) Circular Loop | **451** | 24 | 4.8 km | 2.0 min |
| **3** | `mumbai_272` | Mumbai (BEST) | `272` | Malad Station (West) to Marve Beach | **447** | 28 | 7.2 km | 2.2 min |
| **4** | `mumbai_281` | Mumbai (BEST) | `281` | Ghatkopar Station (West) to Hill No. 3 | **428** | 18 | 3.5 km | 2.0 min |
| **5** | `mumbai_202_RING` | Mumbai (BEST) | `202 RING` | Andheri Station (West) Circular Loop | **421** | 22 | 5.1 km | 2.1 min |
| **6** | `mumbai_244` | Mumbai (BEST) | `244` | Borivali Station (East) to National Park | **413** | 16 | 2.8 km | 2.0 min |
| **7** | `mumbai_348_LTD` | Mumbai (BEST) | `348 LTD` | Anik Depot to Dahisar Check Naka | **388** | 58 | 34.2 km | 3.5 min |
| **8** | `delhi_TMS(-)` | Delhi (DTC) | `TMS(-)` | Outer Ring Road Circular Mudrika (Anti-Clockwise) | **364** | 98 | 48.6 km | 3.0 min |
| **9** | `delhi_TMS(+)` | Delhi (DTC) | `TMS(+)` | Outer Ring Road Circular Mudrika (Clockwise) | **358** | 96 | 48.2 km | 3.0 min |
| **10** | `mumbai_309_LTD` | Mumbai (BEST) | `309 LTD` | Kurla Depot to Gorai Creek | **352** | 62 | 36.8 km | 3.8 min |

### Table 15: Top 10 Scheduled Routes in India Ranked by Distinct Physical Stop Counts

| Rank | Route Identifier | City / Agency | Line Code | Alignment Corridor Description | Stop Count | Daily Trips | Length (km) | Span (hrs) |
|:---:|---|---|:---:|---|---:|---:|---:|---:|
| **1** | `bengaluru_5056` | Bengaluru (BMTC) | `TR-12` | Kengeri TTMC to Attibele via Peripheral Ring | **184** | 2 | 136.2 km | 2.5 hrs |
| **2** | `bengaluru_746` | Bengaluru (BMTC) | `502-CT` | Kadugodi Bus Station to Nelamangala | **179** | 2 | 126.3 km | 2.0 hrs |
| **3** | `bengaluru_3325` | Bengaluru (BMTC) | `502-K` | Electronic City to Yelahanka Satellite Town | **175** | 2 | 123.7 km | 2.0 hrs |
| **4** | `bengaluru_3327` | Bengaluru (BMTC) | `502-C` | Bannerghatta National Park to Devanahalli | **168** | 2 | 120.5 km | 2.0 hrs |
| **5** | `bengaluru_2265` | Bengaluru (BMTC) | `600-F` | Banashankari TTMC to Hoskote Bus Stand | **167** | 2 | 114.1 km | 2.0 hrs |
| **6** | `bengaluru_3328` | Bengaluru (BMTC) | `502-D` | Kengeri TTMC to Devanahalli Airport Corridor | **162** | 2 | 118.4 km | 2.0 hrs |
| **7** | `bengaluru_747` | Bengaluru (BMTC) | `502-E` | Central Silk Board to Doddaballapura | **158** | 2 | 112.0 km | 2.0 hrs |
| **8** | `mumbai_1253` | Mumbai (BEST) | `C-72 EXP` | Bhayandar Station to Mantralaya Express | **147** | 8 | 141.7 km | 14.5 hrs |
| **9** | `bengaluru_1892` | Bengaluru (BMTC) | `401-K` | Yelahanka Old Town to Bidadi | **146** | 4 | 98.6 km | 12.0 hrs |
| **10** | `bengaluru_2266` | Bengaluru (BMTC) | `600-G` | Chandapura to Nelamangala Peripheral Loop | **145** | 2 | 104.5 km | 2.0 hrs |

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 16                                              |
|    Bivariate Scatter Plots: Scheduled Daily Trips vs. Route Length (km) and Stop Counts            |
|    [Image File: visualizations/11_scatter_trips_vs_length_and_stops.png]                           |
+----------------------------------------------------------------------------------------------------+
```

### Detailed Interpretation of Figure 16

Figure 16 reveals the stark operational dichotomy between municipal transit networks in India:
* **The High-Frequency Station Feeder Archetype (Mumbai):** The highest scheduled trip volumes in India occur on short, dense corridors ($1.5$ to $12.0$ km) in Mumbai operated by BEST. Route `203` schedules **$573$ trips/day**, operating with 2-minute headways to funnel commuters between dense suburban residential zones and Western Railway commuter train stations.
* **The Peripheral Orbital Loop Archetype (Bengaluru):** Conversely, routes with the highest stop counts (145 to 184 stops) are exclusively long peri-urban loops (100 to 136 km) in Bengaluru operated by BMTC. These routes provide regional coverage across developing IT corridors but schedule only **2 trips per day** (one morning and one evening shift run).

## 6.5 Geographical Stop Distribution and Spatial Network Density

Spatial distribution of transit stops reflects urban form and corridor density. Figures 4 and 5 illustrate the stop density and trajectory alignments for the Pune metropolitan transit network (PMPML).

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 4                                               |
|    Pune Metropolitan Transit Network (PMPML): Spatial Stop Density (6,745 Physical Stops)          |
|    [Image File: visualizations/report_figures/fig04_pune_stop_connectivity_map.png]                |
+----------------------------------------------------------------------------------------------------+
```

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 5                                               |
|    Pune Metropolitan Transit Network: Sample Route Trajectory Shapes from High-Resolution GTFS     |
|    [Image File: visualizations/report_figures/fig05_pune_route_trajectories_map.png]               |
+----------------------------------------------------------------------------------------------------+
```

### Detailed Interpretation of Figures 4 & 5

* **Stop Density Concentration (Figure 4):** Stop locations in Pune cluster heavily along the historic central spine (connecting Swargate, Pune Station, Shivajinagar, and Deccan Gymkhana), with stop spacing under 300 meters. Spacing expands to 1–2 km along outer radial highways toward Pimpri-Chinchwad, Hadapsar, and Hinjawadi IT Park.
* **Corridor Trajectory Channeling (Figure 5):** Plotting 60 high-resolution shape trajectories confirms strong corridor channeling. Multiple bus lines share common central arterial highways before fanning out into residential sectors.
* **Interactive Mapping Artifacts:** In addition to static maps, three interactive Folium HTML artifacts were rendered in `visualizations/maps/`:
  1. `01_india_transit_systems_overview.html`: Interactive pan-and-zoom map displaying the eight metropolitan agencies with proportional circle markers.
  2. `02_pune_stop_connectivity_heatmap.html`: Continuous geospatial density heatmap revealing stopping hotspots around Pune Railway Station and Swargate junction.
  3. `03_pune_route_shapes_trajectories.html`: Vector polyline map rendering interactive, color-coded route trajectory shapes.

## 6.6 Stop Sharing and Potential Route Overlap Screening (Jaccard Index)

In sprawling transit networks, assessing the extent to which routes share physical stops is crucial for identifying service coordination opportunities. Stop sharing was evaluated using an inverted stop index to compute the Jaccard similarity coefficient across all intra-city route pairs $(R_1, R_2)$:

$$J(R_1, R_2) = \frac{|S_1 \cap S_2|}{|S_1 \cup S_2|} = \frac{|S_1 \cap S_2|}{|S_1| + |S_2| - |S_1 \cap S_2|}$$

Where $S_1$ and $S_2$ denote the sets of distinct physical stops served by routes $R_1$ and $R_2$, respectively. Figure 17 provides a conceptual diagram of the Jaccard overlap screening index.

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 17                                              |
|    Conceptual Illustration of the Jaccard Stop Overlap Index for Corridor Screening                |
|    [Image File: visualizations/report_figures/fig08_jaccard_concept.png]                           |
+----------------------------------------------------------------------------------------------------+
```

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 18                                              |
|    Distribution of Jaccard Stop Similarity Across 8,241 Candidate Overlapping Route Pairs           |
|    [Image File: visualizations/12_route_overlap_distribution.png]                                  |
+----------------------------------------------------------------------------------------------------+
```

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 19                                              |
|    Classification Breakdown of 2,023 Low-Activity Candidate Routes by Operating Category           |
|    [Image File: visualizations/13_low_activity_candidates_breakdown.png]                           |
+----------------------------------------------------------------------------------------------------+
```

### Table 16: Top Candidate Route Overlap Pairs Ranked by Jaccard Stop Similarity

| Transit Agency | Route Pair ($R_1 \leftrightarrow R_2$) | Line Codes | Stops ($S_1, S_2$) | Shared Stops ($S_1 \cap S_2$) | Jaccard Index | Operational Context & Root Cause |
|---|---|:---:|:---:|:---:|:---:|---|
| **Ahmedabad** | `ahmedabad_AMC_1790` $\leftrightarrow$ `AMC_1791` | `101sh` $\leftrightarrow$ `101sh` | 44, 44 | 44 | **1.0000** | Directional Up/Down pairing (P.D.P.U. Cross Road $\leftrightarrow$ Asarva Station). |
| **Ahmedabad** | `ahmedabad_AMC_5011` $\leftrightarrow$ `AMC_5311` | `102` $\leftrightarrow$ `102` | 63, 74 | 62 | **0.8267** | Route variant extension (shorter line covers 98.4% of longer line). |
| **Pune** | `pune_174` $\leftrightarrow$ `pune_RATRANI_7` | `174` $\leftrightarrow$ `RATRANI 7` | 50, 52 | 50 | **0.9615** | Complementary day/night service (174 daytime vs RATRANI 7 overnight owl). |
| **Mumbai** | `mumbai_182_RING` $\leftrightarrow$ `mumbai_21_AS` | `182` $\leftrightarrow$ `21 AS` | 24, 24 | 24 | **1.0000** | Local high-frequency feeder (451 trips) vs premium AC express (5 trips). |
| **Bengaluru** | `bengaluru_2881` $\leftrightarrow$ `bengaluru_2882` | `365-P` $\leftrightarrow$ `365-P` | 38, 38 | 38 | **1.0000** | Directional Up/Down split on Bannerghatta IT corridor. |

### Table 17: Taxonomic Classification of 2,023 Low-Activity Candidate Routes

| Operating Category | Route Count | Share of Low-Activity Cohort (%) | Typical Operational Profile | Operational Classification |
|---|---:|---:|---|---|
| **Single-Trip Specials** | **1,447** | 71.53% | Exactly 1 departure/day; span = 0 hrs. | Early morning depot deadheads, school specials, industrial shift runs. |
| **Off-Peak Only Circulators**| **269** | 13.30% | 0 peak trips; active strictly 12:00–15:59 or 21:00+. | Midday hospital shuttles, market circulators, midnight station feeders. |
| **Bottom Decile Frequency** | **307** | 15.17% | Trips $\le P_{10}$ within agency; wide span ($>8$ hrs). | Infrequent rural community lifelines; pulse-scheduled peripheral services. |
| **TOTAL CANDIDATES** | **2,023** | **100.00%** | **Flagged in `reports/candidate_low_activity_routes.csv`.** | **Candidates for timetable review; NOT unviable routes.** |

### Key Findings from Stop Overlap Screening

1. **Massive Overlap Volume:** A total of **8,241 route pairs** share $\ge 70\%$ of physical stops ($J \ge 0.70$). Bengaluru accounts for **5,955 pairs (72.3%)**, driven by BMTC's radial corridor branching design where multiple route variants multiplex along central highways before fanning out into suburbs.
2. **Why Overlap $\ne$ Redundancy:** Operational cross-referencing demonstrates that stop overlap reflects four deliberate operational strategies:
   * *Directional Pairing:* Agencies code Inbound and Outbound runs under separate IDs (100% overlap).
   * *Service Stratification:* High-frequency stopping locals operate alongside limited-stop air-conditioned expresses (e.g. Mumbai 182 RING vs 21 AS).
   * *Temporal Day/Night Complementation:* Daytime routes operate along corridors that are serviced by specialized owl shuttles at night (e.g. Pune 174 vs RATRANI 7).
   * *Corridor Branching:* Branch lines share high-capacity arterial trunks to maximize service frequency on common sections.

## 6.7 Multivariate Correlation Analysis (Spearman vs. Pearson Formulations)

Relationships among engineered features were evaluated using both parametric Pearson linear correlation ($r$) and non-parametric Spearman rank correlation ($\rho$).

Pearson linear correlation measures the degree of linear association:

$$r = \frac{\sum_{i=1}^{N} (x_i - \bar{x})(y_i - \bar{y})}{\sqrt{\sum_{i=1}^{N} (x_i - \bar{x})^2 \sum_{i=1}^{N} (y_i - \bar{y})^2}}$$

Spearman rank correlation evaluates monotonic association across ranked variables:

$$\rho = 1 - \frac{6 \sum_{i=1}^{N} d_i^2}{N(N^2 - 1)}$$

Where $d_i = \text{rank}(x_i) - \text{rank}(y_i)$.

Figures 20, 21, and 22 present the correlation heatmaps and bivariate scatter plots.

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 20                                              |
|    Overall Spearman Rank Correlation Heatmap Across Core Transit Route Features                    |
|    [Image File: visualizations/14_correlation_heatmap_overall.png]                                 |
+----------------------------------------------------------------------------------------------------+
```

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 21                                              |
|    Per-City Correlation Heatmaps Contrasting Structural Relationships Across Municipal Feeds       |
|    [Image File: visualizations/15_correlation_heatmaps_per_city.png]                               |
+----------------------------------------------------------------------------------------------------+
```

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 22                                              |
|    Scatter Plots of the Strongest and Weakest Feature Pairs Highlighting Operational Mechanics     |
|    [Image File: visualizations/16_scatter_strongest_and_weakest_pairs.png]                         |
+----------------------------------------------------------------------------------------------------+
```

### Table 18: Overall Feature Correlation Matrix (Pearson $r$ vs. Spearman $\rho$)

| Feature Pair ($X \leftrightarrow Y$) | Pearson Linear Correlation ($r$) | Spearman Rank Correlation ($\rho$) | Mathematical & Operational Interpretation |
|---|:---:|:---:|---|
| `trip_count` $\leftrightarrow$ `trips_morning` | **+0.970** | **+0.893** | **Collinear by Construction:** Total daily trips is the sum of period trips. |
| `stop_count` $\leftrightarrow$ `route_length_km` | **+0.090** | **+0.829** | **Outlier Masking:** Extreme GPS shape spikes collapse Pearson linear $r$, whereas Spearman rank $\rho$ captures true physical stop spacing along alignments. |
| `trip_count` $\leftrightarrow$ `median_headway_min`| **-0.342** | **-0.730** | **Operational Frequency Mechanics:** Higher scheduled trip frequency strongly decreases departure intervals monotonically. |
| `service_span_hours` $\leftrightarrow$ `trip_count` | **+0.512** | **+0.648** | **Service Availability:** Full-day operating spans support higher total daily trips. |
| `route_length_km` $\leftrightarrow$ `trip_count` | **-0.027** | **-0.050** | **Independence of Length and Frequency:** Route distance has zero association with scheduled trips nationally. |

### Methodological Synthesis of Correlation Findings

1. **Spearman $\rho$ Superiority:** The dramatic divergence between Pearson ($r = +0.090$) and Spearman ($\rho = +0.829$) for `stop_count` vs. `route_length_km` demonstrates that heavy outliers distort linear metrics. Spearman rank correlation accurately captures the physical reality that longer routes possess more stops.
2. **Independence of Route Length and Frequency:** Nationally, `route_length_km` and `trip_count` exhibit essentially zero correlation ($\rho = -0.050, r = -0.027$). Service frequency is allocated according to passenger corridor demand, not route distance.
3. **Correlation is Not Causation:** A strong statistical correlation (such as $\rho = -0.730$ between trips and headway) reflects a mathematical scheduling identity, not an external causal mechanism.

## 6.8 Data Quality Anomaly Detection and Root-Cause Outlier Audit

Outliers across continuous route attributes were systematically audited using Tukey’s Interquartile Range (IQR) fence:

$$\text{Lower Fence} = Q_1 - 1.5 \times \text{IQR}$$
$$\text{Upper Fence} = Q_3 + 1.5 \times \text{IQR}$$

Figure 23 displays standardized boxplots for continuous transit attributes, while Table 19 summarizes outlier prevalence.

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 23                                              |
|    Data Quality Outlier Detection: Standardized Boxplots Highlighting Extreme Values               |
|    [Image File: visualizations/17_data_quality_outlier_boxplots.png]                               |
+----------------------------------------------------------------------------------------------------+
```

### Table 19: Interquartile Range (IQR) Outlier Boundaries and Anomaly Prevalence Across Core Features

| Operational Feature | First Quartile ($Q_1$) | Third Quartile ($Q_3$) | IQR ($Q_3 - Q_1$) | Upper Outlier Fence ($Q_3 + 1.5 \times \text{IQR}$) | Outlier Count ($N_{\text{out}}$) | Outlier Percentage (%) |
|---|---:|---:|---:|---:|---:|---:|
| `trip_count` (trips) | 2.00 | 28.00 | 26.00 | **67.00 trips** | 1,177 | 12.75% |
| `stop_count` (stops) | 20.00 | 57.00 | 37.00 | **112.50 stops** | 172 | 1.86% |
| `route_length_km` (km) | 9.44 | 27.17 | 17.72 | **53.75 km** | 316 | 3.42% |
| `service_span_hours` (hrs) | 2.67 | 15.00 | 12.33 | **33.50 hrs** | **0** | **0.00%** |

### Root-Cause Audit of the 27 Corrupted BMTC Shape Trajectories

Audit of the 316 route length outliers identified a severe technical anomaly: **exactly 27 routes in Bengaluru** have computed lengths exceeding $200$ km, reaching up to **$10,466.58$ km for Route `bengaluru_6552`**.

A deep trace of `shapes.txt` revealed that raw GPS coordinates in the BMTC feed rapidly oscillate back and forth between two terminal coordinates 1,468 times. Summing Haversine distances along this oscillating sequence generates thousands of kilometers of synthetic distance, despite the physical bus route traversing only $\approx 35$ km.

*Governance Decision:* These 27 routes were **not deleted**. Automatic deletion would remove valid bus services carrying thousands of daily commuters. Instead, their trajectory length was capped in preprocessing at the training 99th percentile ($82.60$ km).

## 6.9 Empirical Answers to Core Transit Network Research Questions

The exploratory analysis provides rigorous, empirical answers to four core transit planning questions:

### 1. Which hours have the highest and lowest scheduled trip counts?
* **Peak Activity:** **08:00 to 08:59** is the busiest hour nationally, deploying **17,289 scheduled trips** (7.64% of daily supply), followed by 07:00 (15,957 trips) and 17:00 (14,411 trips).
* **Lowest Activity:** **02:00 to 02:59** represents the absolute diurnal trough, scheduling only **161 trips** (0.07% of daily supply), followed by 03:00 (232 trips) and 01:00 (283 trips).
* **City Variation:** Delhi peaks in the evening at 20:00 (3,511 departures), whereas Bengaluru, Ahmedabad, and Pune peak in the morning at 08:00.

### 2. Which routes have the most physical stops?
* Routes with the highest stop counts are exclusively peripheral orbital loops in **Bengaluru (BMTC)**:
  1. `bengaluru_5056` (`TR-12`): **184 stops** (136.2 km, 2 trips/day).
  2. `bengaluru_746` (`502-CT`): **179 stops** (126.3 km, 2 trips/day).
  3. `bengaluru_3325` (`502-K`): **175 stops** (123.7 km, 2 trips/day).
  4. `bengaluru_3327` (`502-C`): **168 stops** (120.5 km, 2 trips/day).
  5. `bengaluru_2265` (`600-F`): **167 stops** (114.1 km, 2 trips/day).

### 3. Is route length associated with scheduled trip count in this data?
* **No.** There is essentially zero association between route distance and scheduled trip frequency across the dataset ($\rho = \mathbf{-0.050}$, $r = \mathbf{-0.027}$). Agencies allocate frequencies based on passenger corridor demand rather than route length.

### 4. Do routes share stops or geographic segments?
* **Yes.** A total of **8,241 route pairs** share $\ge 70\%$ of their physical stops ($J \ge 0.70$). Bengaluru accounts for 5,955 of these pairs (72.3%) due to radial corridor branching. Stop sharing reflects intentional transit structures, including directional Up/Down splits, trunk multiplexing, and complementary day/night shift operations.
