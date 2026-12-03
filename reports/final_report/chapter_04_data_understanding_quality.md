# Chapter 4: Data Understanding and Quality Inspection

## 4.1 Deep Schema Inspection of Core GTFS Files

Before undertaking feature engineering or modeling, an exhaustive structural inspection of the raw data was conducted across all eight municipal transit feeds. The schema inspection analyzed column names, inferred data types, value ranges, and semantic roles across the five mandatory tables:

1. **`routes.txt / .csv`:** Contains line-level identifiers. The primary key is `route_id` (string). Core descriptor fields include `route_short_name` (public line number, such as `"500-D"` or `"101sh"`) and `route_long_name` (origin-to-destination corridor description). The transit mode attribute `route_type` uniformly encodes `3` (representing bus transit) across all city feeds.
2. **`trips.txt / .csv`:** Catalogs distinct vehicle journeys along routes. The primary key is `trip_id` (string), which links to `route_id` as a foreign key. The service schedule is assigned via `service_id`. Where available, spatial trajectories are referenced via `shape_id`, and directional runs are delineated via `direction_id` (`0` for outbound, `1` for inbound).
3. **`stop_times.txt / .csv`:** Represents individual vehicle stopping events, forming the largest volume in each feed. Records are uniquely identified by the composite key (`trip_id`, `stop_sequence`). Scheduled timings are encoded as text timestamps (`HH:MM:SS`) in `arrival_time` and `departure_time`. The physical stop location is referenced via foreign key `stop_id`.
4. **`stops.txt / .csv`:** Encodes physical passenger boarding points. The primary key is `stop_id`. Mandatory spatial attributes include `stop_lat` (latitude in decimal degrees) and `stop_lon` (longitude in decimal degrees). Descriptive attributes include `stop_name` and optional station hierarchy tags (`parent_station`, `platform_code`).
5. **`calendar.txt / .csv`:** Governs weekly service availability. The primary key is `service_id`. Seven binary integer flags (`monday` through `sunday`, taking values `0` or `1`) indicate the days on which a trip operates. Operational validity dates are bounded by `start_date` and `end_date` encoded as integers (`YYYYMMDD`).

## 4.2 Audit of Data Types, Null Values, and Duplicate Records

A systematic, automated data quality audit was executed across all tables in every municipal network. The audit evaluated eight distinct failure modes: missing values, complete row duplicates, primary key collisions, orphan foreign keys, malformed timestamp strings, overnight scheduled departure times ($\ge 24:00:00$), geographic coordinate anomalies, and calendar date inversions (`end_date < start_date`).

Table 5 provides the consolidated quantitative results of this audit across all eight transit networks.

### Table 5: Automated Data Quality Audit Findings Across All Eight Transit Networks

| Transit Network / City | Total Missing Cells | Duplicate Rows | Duplicate Primary Keys | Orphan Foreign Keys | Malformed Timestamps | Overnight Times ($\ge 24\text{h}$) | Out-of-Bounds Coordinates | Calendar Date Inversions |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Ahmedabad** | 14,323 | 0 | 0 | 0 | 0 | 3,988 | 0 | 0 |
| **Bengaluru** | 30,368 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **Davangere** | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **Delhi** | 51,626 | 0 | 0 | 0 | 0 | 6,148 | 0 | 0 |
| **Hubballi-Dharwad (HDBRT)** | 0 | 0 | 0 | 0 | 0 | 17 | 0 | 0 |
| **Mumbai** | 0 | 0 | 0 | 0 | 0 | 28,548 | 0 | 0 |
| **Pune** | 0 | 0 | 0 | 0 | 0 | 358 | 0 | 0 |
| **Rajkot** | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **TOTAL** | **96,317** | **0** | **0** | **0** | **0** | **39,059** | **0** | **0** |

### Root-Cause Analysis of Missing Data

The audit revealed that missing values are confined to specific optional fields in three transit networks, rather than representing pervasive data decay:

* **Delhi (`51,626` missing cells):** Exactly 50,355 missing cells occur in `trips.csv` under the `shape_id` attribute (100% of trips), because the Delhi transit authority does not publish `shapes.csv`. Additionally, 1,270 missing cells occur in `routes.csv` under `route_short_name` (100% of routes), because DTC records transit line numbers exclusively within `route_long_name`. Exactly 1 missing value occurs in `stops.csv` for `stop_code` on a single peripheral stop.
* **Bengaluru (`30,368` missing cells):** Missing data is concentrated entirely within optional stop hierarchy attributes in `stops.txt`: 9,883 stops omit `parent_station` (99.2%) and `platform_code` (99.2%) because roadside bus stops in India do not feature partitioned station platforms. A further 9,948 records omit `location_type` (which defaults implicitly to standard stop `0`), 455 records lack textual landmark descriptions (`stop_desc`), and 199 peripheral stops lack `zone_id`.
* **Ahmedabad (`14,323` missing cells):** All 14,323 missing cells occur in `trips.txt` under `shape_id` (100% of trips) because spatial roadway shapes are not published in the AMTS/BRTS feed.

*Treatment Decision:* No arbitrary zero-imputation or row deletion was performed. Delhi route codes were resolved by referencing `route_long_name`. Missing spatial geometries were accommodated by implementing straight-line stop-to-stop Haversine calculations.

## 4.3 Verification of Relational Foreign Key Integrity

To confirm that the relational tables join seamlessly without generating detached or dangling records, four comprehensive relational cross-checks were executed programmatically:

$$\text{Check 1: } \forall t \in \text{trips}, \quad t.\text{route\_id} \in \text{routes}.\text{route\_id}$$
$$\text{Check 2: } \forall st \in \text{stop\_times}, \quad st.\text{trip\_id} \in \text{trips}.\text{trip\_id}$$
$$\text{Check 3: } \forall st \in \text{stop\_times}, \quad st.\text{stop\_id} \in \text{stops}.\text{stop\_id}$$
$$\text{Check 4: } \forall t \in \text{trips}, \quad t.\text{service\_id} \in \text{calendar}.\text{service\_id}$$

*Verification Outcome:* **Zero orphan foreign keys** were detected across all 8.12 million records. Every scheduled trip maps to a valid route; every stop time references an existing trip and physical stop; and every trip links to an active calendar record. This confirms 100% referential integrity across all eight networks.

## 4.4 Temporal Integrity and Treatment of Overnight Timetables ($\ge 24:00:00$)

A prominent operational feature of transit scheduling is the occurrence of scheduled arrival and departure timestamps with hour components extending to or beyond 24:00:00 (e.g., `24:15:00`, `25:30:00`, `26:45:00`). Across the dataset, **39,059 stop_times records** exhibit hours $\ge 24$.

Table 7 details the distribution of overnight timestamps across the eight transit networks.

### Table 7: Distribution of Scheduled Departures at or Beyond 24:00:00 (Overnight Services)

| Transit System / City | Records with Departure Hours $\ge 24:00:00$ | Maximum Scheduled Hour Component | Operational Context in Agency Timetables |
|---|---:|:---:|---|
| **Mumbai (BEST)** | **28,548** | `26:55:00` (02:55 AM) | Extensive overnight feeder services operating from central railway terminals. |
| **Delhi (DTC)** | **6,148** | `25:40:00` (01:40 AM) | Late-night interstate bus terminal shuttles and depot returns. |
| **Ahmedabad (AMTS)** | **3,988** | `24:45:00` (00:45 AM) | Post-midnight industrial shifts and railway station connectors. |
| **Pune (PMPML)** | **358** | `24:35:00` (00:35 AM) | "Ratrani" specialized night owl services. |
| **Hubballi-Dharwad (HDBRT)** | **17** | `24:10:00` (00:10 AM) | Midnight BRT trunk corridor runs. |
| **Bengaluru (BMTC)** | 0 | `23:55:00` | Timetables wrap departures at 23:59:59; owl services coded under next day. |
| **Davangere** | 0 | `21:30:00` | Small-tier municipal service halts before 22:00. |
| **Rajkot (RMTS)** | 0 | `23:15:00` | Service terminates by 23:30. |
| **TOTAL** | **39,059** | **`26:55:00`** | **Universal transit practice to preserve service day continuity.** |

### Methodological Handling of Overnight Timestamps

In standard transit scheduling, timestamps $\ge 24:00:00$ represent trips that depart after midnight but belong operationally to the preceding service day's roster. Attempting to parse these strings using standard datetime libraries (such as `pd.to_datetime()`) triggers fatal parsing errors, as standard clocks wrap at 23:59:59.

To accommodate overnight timestamps while preserving mathematical continuity, a two-tier arithmetic parsing strategy was engineered:

1. **Cumulative Seconds Formulation:** The time string is split into integer components:

   $$t_{\text{sec}} = h \times 3600 + m \times 60 + s$$

   For example, `25:30:00` yields $25 \times 3600 + 30 \times 60 = 91,800$ seconds from the start of the operational service day. This preserves continuous trip durations and positive headway intervals without date wraparound discontinuities.
2. **Normalized Diurnal Binning:** For allocating departures into 24-hour diurnal bins (0 to 23), the departure hour is converted via modulo arithmetic:

   $$h_{\text{norm}} = h \pmod{24}$$

   Thus, `25:30:00` is mapped correctly to 01:00 for time-of-day supply profiling.

## 4.5 Spatial Coordinate Audit and Geographic Boundary Validation

Spatial coordinates in `stops.txt` were audited to ensure they represent valid, terrestrial bus stops within the Republic of India. Coordinates were checked against India's national geographic bounding box:

$$\text{Latitude Boundary: } 6.0^\circ\text{N} \le \text{stop\_lat} \le 37.5^\circ\text{N}$$
$$\text{Longitude Boundary: } 68.0^\circ\text{E} \le \text{stop\_lon} \le 97.5^\circ\text{E}$$

*Audit Outcome:* **100% of all 37,649 physical stops** possess complete, non-null coordinates falling strictly within the national bounding box. Zero inverted coordinates (latitude/longitude swapped), zero zero-coordinate nulls (`0.0, 0.0`), and zero extreme spatial outliers were detected.

## 4.6 Identification of Unscheduled Catalog Routes

A critical discovery of the relational audit was the presence of cataloged routes in `routes.txt` that possess zero scheduled trips in `trips.txt`. Across the eight transit systems, **682 routes out of 9,915 cataloged lines (6.88%)** lack scheduled vehicle journeys.

Table 6 details the distribution of these unscheduled routes across transit agencies.

### Table 6: Inactive Catalog Routes Identified per Municipal Transit Agency

| Transit System / City | Total Cataloged Routes | Active Scheduled Routes | Unscheduled Catalog Routes | Unscheduled Share (%) | Operational Significance |
|---|---:|---:|---:|---:|---|
| **Mumbai (BEST)** | 1,609 | 1,115 | **494** | 30.70% | Retired feeder routes or seasonal summer/monsoon timetables retained in master catalog. |
| **Delhi (DTC)** | 1,270 | 1,187 | **83** | 6.54% | Truncated charter lines or seasonal school special routes. |
| **Davangere** | 93 | 14 | **79** | 84.95% | Feed publishes master municipal licensing catalog; only 14 routes actively scheduled. |
| **Bengaluru (BMTC)** | 4,434 | 4,416 | **18** | 0.41% | Minimal catalog latency; highly synchronized operational feed. |
| **Ahmedabad (AMTS)** | 978 | 972 | **6** | 0.61% | Minor administrative route variants without active trips. |
| **HDBRT** | 632 | 630 | **2** | 0.32% | Negligible catalog discrepancy. |
| **Pune (PMPML)** | 628 | 628 | **0** | 0.00% | 100% operational synchronization. |
| **Rajkot (RMTS)** | 271 | 271 | **0** | 0.00% | 100% operational synchronization. |
| **TOTAL** | **9,915** | **9,233** | **682** | **6.88%** | **Subtracted to isolate active modeling cohort ($N=9,233$).** |

*Methodological Treatment:* These 682 routes represent inactive catalog entries. In accordance with strict transit data governance, their operational attributes (`trip_count`, `stop_count`, `route_length_km`, and headway) were preserved as `NaN` and never artificially imputed with zero. In the preprocessing phase, they were isolated into `processed/unserved_routes_catalog.csv`, leaving **9,233 fully scheduled active routes** for feature engineering and machine learning.

## 4.7 Consolidated Quality Audit Findings and Mitigation Strategies

The findings of the data quality audit demonstrate that the open GTFS feeds of Indian cities possess high internal consistency. Table 8 summarizes the primary data characteristics identified and the corresponding mitigation strategies implemented across the analytical pipeline.

### Table 8: Consolidated Quality Audit Findings and Implemented Mitigation Strategies

| Data Issue / Feature Pattern | Observed Scope | Affected Cities | Implemented Mitigation Strategy |
|---|---|---|---|
| **Missing Trajectory Shapes** | `shape_id` absent on 100% of trips | Ahmedabad, Delhi, Davangere, HDBRT, Mumbai, Rajkot | Implemented stop-to-stop Haversine straight-line distance summation as a consistent, rank-preserving spatial proxy. |
| **Missing Delhi Route Code** | `route_short_name` is `NaN` on 100% of routes | Delhi (1,270 routes) | Populated route codes directly from `route_long_name` in the metadata lookup table. |
| **Overnight Departure Timestamps** | 39,059 stop times with hour $\ge 24$ | Mumbai, Delhi, Ahmedabad, Pune, HDBRT | Converted timestamps to cumulative seconds ($h \times 3600 + m \times 60 + s$) for durations, and modulo 24 ($h \pmod{24}$) for diurnal bins. |
| **Unscheduled Catalog Routes** | 682 routes with zero scheduled trips | Mumbai (494), Delhi (83), Davangere (79), etc. | Preserved as `NaN` in baseline profiling; isolated into `unserved_routes_catalog.csv` during preprocessing. |
| **Bengaluru GPS Shape Spikes** | 27 routes with lengths $> 200$ km (up to 10,466 km) | Bengaluru (BMTC) | Capped at the training 99th percentile ($82.60$ km) in preprocessing, preserving valid passenger services. |
| **Relational Integrity** | 100% referential integrity (0 orphans) | All 8 transit networks | Verified all foreign key joins; zero records dropped or artificially interpolated. |
