# Chapter 5: Feature Engineering

## 5.1 Operational Rationale for Multi-Dimensional Route Profiling

Raw GTFS feeds describe public transit at the level of disaggregated transactions: individual vehicle journeys, localized stop arrival times, and discrete geographic coordinates. While essential for passenger journey planners and customer trip tracking, disaggregated tables cannot directly characterize the structural behavior of transit lines. To evaluate network topology, discover operational archetypes, and screen for corridor inefficiencies, the raw timetable records must be synthesized into an authoritative, route-level analytical dataset.

In public transit operations, a route cannot be characterized by a single metric (such as trip frequency) alone. A route operating 50 scheduled trips per day might represent a compact 2 km high-frequency station feeder with 3-minute headways, or a 45 km inter-suburban trunk line operating with 20-minute headways over an 18-hour service span. Therefore, multi-dimensional feature engineering is required to capture five orthogonal operational dimensions:

1. **Operational Service Scale (Intensity):** Total volume of scheduled vehicle resources committed to the corridor per day (`trip_count`).
2. **Passenger Accessibility (Network Coverage):** Physical boarding opportunities provided along the alignment (`stop_count`).
3. **Spatial Trajectory Extent (Geometry):** Physical distance traversed by transit vehicles between terminals (`route_length_km`).
4. **Temporal Availability (Operating Longevity):** Duration of daily operations and service inception timing (`service_span_hours`, `first_departure_hour`).
5. **Diurnal Peaking Distribution (Temporal Alignment):** Proportion of daily vehicle capacity concentrated during morning, afternoon, evening, and nocturnal operational windows (`morning_trip_share`, `evening_trip_share`, `night_trip_share`, and dominant period indicators).

## 5.2 Temporal Parsing and Cumulative Second Representations

Transit timetables encode arrival and departure events as string timestamps formatted as `HH:MM:SS`. To perform rigorous mathematical operations—such as calculating route operating spans and departure intervals—string timestamps were converted into cumulative elapsed seconds from the start of the operational service day:

$$t_{\text{sec}} = h \times 3600 + m \times 60 + s$$

Where:
* $h \in \mathbb{Z}_{\ge 0}$ is the scheduled hour component (which may range from $0$ to $27$ for post-midnight operations).
* $m \in \{0, 1, \dots, 59\}$ is the scheduled minute component.
* $s \in \{0, 1, \dots, 59\}$ is the scheduled second component.

For each trip $k \in \mathcal{T}_r$ belonging to route $r$, the initial terminal departure time $t_{\text{start}}(k)$ is extracted by identifying the minimum departure time across its stop sequence:

$$t_{\text{start}}(k) = \min_{j \in \mathcal{S}_k} \{ t_{\text{sec}}(k, j) \}$$

Where $\mathcal{S}_k$ represents the ordered set of stopping events for trip $k$. The route's daily operating span is then computed as the difference between its latest and earliest terminal departures:

$$\text{service\_span\_hours}(r) = \frac{\max_{k \in \mathcal{T}_r} \{ t_{\text{start}}(k) \} - \min_{k \in \mathcal{T}_r} \{ t_{\text{start}}(k) \}}{3600.0}$$

## 5.3 Operational Time Periods and Diurnal Allocation Rules

In transportation engineering, travel demand fluctuates systematically across the day, driven by work shifts, school schedules, and social activities. To evaluate how transit agencies allocate vehicle supply relative to commuter demand, the 24-hour day was partitioned into four standardized operational periods:

* **Morning Peak Window (06:00 to 11:59):** Captures the primary morning work and educational commuting rush.
* **Midday / Afternoon Window (12:00 to 15:59):** Captures inter-peak shopping, business circulations, and midday school returns.
* **Evening Peak Window (16:00 to 20:59):** Captures the secondary evening commuter return peak.
* **Night / Early Morning Window (21:00 to 05:59):** Captures nocturnal connectivity, late-shift industrial transfers, and early-morning depot departures.

Table 8 outlines the boundary rules and mathematical definitions for each operational period.

### Table 8: Operational Time Period Boundaries and Diurnal Categorization Rules

| Operational Period Name | Normalized Hour Range ($h_{\text{norm}} = h \pmod{24}$) | Clock Interval | Operational Functional Role |
|---|:---:|:---:|---|
| **Morning Peak** (`trips_morning`) | $h_{\text{norm}} \in [6, 11]$ | 06:00:00 – 11:59:59 | Inbound commuter rush to employment cores and educational hubs. |
| **Midday / Afternoon** (`trips_afternoon`) | $h_{\text{norm}} \in [12, 15]$ | 12:00:00 – 15:59:59 | Secondary daytime base service; non-work trips and school shifts. |
| **Evening Peak** (`trips_evening`) | $h_{\text{norm}} \in [16, 20]$ | 16:00:00 – 20:59:59 | Outbound commuter return rush from commercial centers to suburbs. |
| **Night / Early Morning** (`trips_night`) | $h_{\text{norm}} \in [21, 23] \cup [0, 5]$ | 21:00:00 – 05:59:59 | Specialized shift workers, interstate station transfers, and early depot pull-outs. |

The dominant operational period for route $r$ is designated by identifying the period containing the plurality of its scheduled departures:

$$\text{dominant\_period}(r) = \arg\max_{p \in \{\text{morning}, \text{afternoon}, \text{evening}, \text{night}\}} \{ \text{trips}_p(r) \}$$

## 5.4 Calendar Analysis: Scheduled Weekday vs. Weekend Service

Service availability across days of the week is governed by `calendar.txt`. For each trip, active operating days were determined by evaluating binary day flags. For each route, trip counts were aggregated across Monday through Friday (`trips_weekday`) and Saturday through Sunday (`trips_weekend`):

$$\text{trips\_weekday}(r) = \sum_{k \in \mathcal{T}_r} \mathbb{I}\left( \sum_{d \in \{\text{mon},\dots,\text{fri}\}} \text{calendar}(k, d) > 0 \right)$$
$$\text{trips\_weekend}(r) = \sum_{k \in \mathcal{T}_r} \mathbb{I}\left( \text{calendar}(k, \text{sat}) + \text{calendar}(k, \text{sun}) > 0 \right)$$

*Methodological Discovery:* In six of the eight transit networks (Ahmedabad, Bengaluru, Davangere, Delhi, Mumbai, Pune, and Rajkot), the published GTFS calendar files set all seven day flags to `1` across every service ID. Consequently, `trips_weekday` and `trips_weekend` proved to be **100% identical** to `trip_count` across all 9,233 active routes ($r = 1.000$, $\max |\text{diff}| = 0.0$). Recognizing this feed limitation, both attributes were explicitly excluded from machine learning to prevent redundant weighting of trip volumes.

## 5.5 Service Intensity: Distinct Scheduled Trip Counts vs. Row Counts

A pervasive source of error in transit data science is confusing table row counts with distinct operational entities. In GTFS, `trips.txt` contains one row per vehicle journey, whereas `stop_times.txt` contains multiple rows per journey (one row per stop event). Calculating trip counts by counting rows in a joined table artificially multiplies trip numbers by the number of stops along the route.

To guarantee mathematical accuracy, route service intensity was calculated using distinct entity grouping:

$$\text{trip\_count}(r) = \left| \{ t.\text{trip\_id} \mid t \in \text{trips}, \, t.\text{route\_id} = r \} \right|$$

In Pandas, this was programmatically enforced as:
```python
trip_counts = df_trips.groupby("route_id")["trip_id"].nunique()
```

## 5.6 Accessibility: Distinct Physical Stop Counts

The accessibility footprint of a route reflects the number of distinct physical stops it services along its alignment. A transit line may execute multiple round trips across the day, stopping at the same physical bus shelters repeatedly. Simple row counts in `stop_times.txt` reflect total vehicle stopping events rather than infrastructure coverage.

Physical stop accessibility was derived by joining `trips` to `stop_times` on `trip_id` and extracting the unique count of physical `stop_id` values:

$$\text{stop\_count}(r) = \left| \bigcup_{k \in \mathcal{T}_r} \{ st.\text{stop\_id} \mid st \in \text{stop\_times}, \, st.\text{trip\_id} = k \} \right|$$

In Pandas:
```python
stop_counts = df_trips.merge(df_stop_times, on="trip_id").groupby("route_id")["stop_id"].nunique()
```

## 5.7 Service Frequency and Headway Calculation Mechanics

Headway represents the elapsed time interval between consecutive vehicle departures along a transit corridor. Headways dictate passenger waiting times and define corridor service frequency.

Calculating meaningful headways requires controlling for service direction and calendar schedule. Calculating headways across opposing directions simultaneously produces invalid near-zero intervals when two buses pass each other traveling in opposite directions. Furthermore, for single-trip routes, headway is mathematically undefined.

Headway derivation was implemented through a five-step vector procedure:
1. Join `trips` with `stop_times` and filter for origin terminal departures (`stop_sequence == min(stop_sequence)`).
2. Group departures by `route_id`, `direction_id` (inbound vs. outbound), and `service_id`.
3. Sort departures chronologically by `departure_seconds`.
4. Compute the first-order difference between consecutive departures in minutes:

   $$\Delta t_i = \frac{t_{\text{sec}}(i) - t_{\text{sec}}(i-1)}{60.0}$$

5. For each route, compute the median across all valid departure intervals:

   $$\text{median\_headway\_min}(r) = \text{median}\left( \{ \Delta t_i \mid \Delta t_i > 0 \} \right)$$

For routes with only one scheduled trip per day, or one trip per direction ($N=2,333$ routes), $\Delta t$ does not exist. Their headway was set to `NaN` and preserved without artificial zero-imputation.

## 5.8 Spatial Trajectory Estimation: Shape Geometry vs. Stop Haversine

Accurately measuring the physical distance of transit routes is essential for evaluating vehicle travel times, fuel expenditure, and corridor extent. Two distinct geometric methods were implemented based on data availability across cities:

### Method A: High-Resolution Shape Geometry (Bengaluru and Pune)
Where `shapes.txt` is published, route trajectories are encoded as high-density GPS polylines. For each route, the dominant shape ID (the shape associated with the plurality of trips) was extracted. The cumulative polyline length was calculated by summing great-circle distances between consecutive polyline points $(p_{j-1}, p_j)$ ordered by `shape_pt_sequence`:

$$\text{route\_length\_km}(r) = \sum_{j=2}^{M} d_{\text{Haversine}}(p_{j-1}, p_j)$$

### Method B: Stop-to-Stop Haversine Straight-Line Summation (Fallback for Six Cities)
In the remaining six transit networks (Ahmedabad, Davangere, Delhi, Hubballi-Dharwad, Mumbai, and Rajkot), `shapes.txt` is absent from the feeds. For these cities, route distance was estimated by extracting the trip possessing the maximum stop sequence, sorting stops by `stop_sequence`, and computing the cumulative Haversine distance between consecutive physical stops $(s_{j-1}, s_j)$:

$$\text{route\_length\_km}(r) = \sum_{j=2}^{N} d_{\text{Haversine}}(s_{j-1}, s_j)$$

### The Haversine Great-Circle Formulation
Great-circle distance between two geographic coordinates $(\phi_1, \lambda_1)$ and $(\phi_2, \lambda_2)$ in radians was calculated via the Haversine equation:

$$d_{\text{Haversine}} = 2 R \arcsin \left( \sqrt{\sin^2\left(\frac{\Delta \phi}{2}\right) + \cos(\phi_1)\cos(\phi_2)\sin^2\left(\frac{\Delta \lambda}{2}\right)} \right)$$

Where:
* $R = 6371.0088\text{ km}$ (the mean volumetric radius of the Earth).
* $\Delta \phi = \phi_2 - \phi_1$ (difference in latitude in radians).
* $\Delta \lambda = \lambda_2 - \lambda_1$ (difference in longitude in radians).

## 5.9 Derivation of Diurnal Proportions and Operating Longevity

To evaluate the operational orientation of a route independent of its absolute vehicle volume, diurnal trip counts were converted into scale-free proportional shares:

$$\text{morning\_trip\_share}(r) = \frac{\text{trips\_morning}(r)}{\text{trip\_count}(r)}$$
$$\text{evening\_trip\_share}(r) = \frac{\text{trips\_evening}(r)}{\text{trip\_count}(r)}$$
$$\text{night\_trip\_share}(r) = \frac{\text{trips\_night}(r)}{\text{trip\_count}(r)}$$

These ratios range continuously from $0.0$ to $1.0$, capturing commuter peaking intensity while remaining orthogonal to total route volume ($r \approx -0.10$ to $0.07$ with `trip_count`).

Operating longevity was characterized through two temporal attributes:
* `first_departure_hour`: The scheduled hour of the earliest departure ($0.0$ to $23.0$), identifying early-morning workman runs.
* `service_span_hours`: The total duration between the first and last departures, separating all-day corridors from short peak-only shuttles.

## 5.10 Worked Numerical Example: Feature Derivation for Route `ahmedabad_AMC_1790`

To illustrate the exact mathematical derivation of all engineered attributes from raw GTFS records, Route `ahmedabad_AMC_1790` (Route Code `"101sh"`, connecting P.D.P.U. Cross Road to Asarva Railway Station) was audited through the pipeline.

Table 9 provides the complete step-by-step numerical feature profile for this route.

### Table 9: Worked Numerical Example: Feature Engineering Profile for Route `ahmedabad_AMC_1790`

| Metric / Attribute | Derived Value | Mathematical Calculation and Raw GTFS Source |
|---|:---:|---|
| **`city`** | `ahmedabad` | Extracted from parent feed folder name (`GTFS AHEMDABAD`). |
| **`route_id`** | `ahmedabad_AMC_1790` | Globally unique primary key: prefixed agency code `"{city}_{raw_route_id}"`. |
| **`original_route_id`** | `AMC_1790` | Native identifier extracted directly from `routes.txt`. |
| **`route_short_name`** | `101sh` | Public line display number extracted directly from `routes.txt`. |
| **`route_long_name`** | `P.D.P.U. Cross Road to Asarva Railway Station (DOWN)` | Origin-to-destination corridor description from `routes.txt`. |
| **`trip_count`** | **`5.0` trips** | Distinct `trip_id` count in `trips.txt` (`5` unique scheduled departures). |
| **`stop_count`** | **`44.0` stops** | Distinct `stop_id` count across all stopping events for this route in `stop_times.txt`. |
| **`route_length_km`** | **`44.53` km** | Cumulative Haversine distance along ordered stops: $\sum_{j=2}^{44} d_{\text{Haversine}}(s_{j-1}, s_j) = 44.5286$ km. |
| **`length_method`** | `stop_straight_line_estimate` | Methodology flag: fallback Haversine distance (`shapes.txt` unavailable in Ahmedabad). |
| **`median_headway_min`** | **`162.5` min** | Departures: 07:00, 09:40, 12:20, 15:00, 18:40. Intervals: 160 min, 160 min, 160 min, 220 min. Median = 162.5 min. |
| **`trips_morning`** | **`2.0` trips** | Distinct departures with terminal hour $\in [6, 11]$: `07:00` and `09:40` ($40.0\%$). |
| **`trips_afternoon`** | **`2.0` trips** | Distinct departures with terminal hour $\in [12, 15]$: `12:20` and `15:00` ($40.0\%$). |
| **`trips_evening`** | **`1.0` trips** | Distinct departures with terminal hour $\in [16, 20]$: `18:40` ($20.0\%$). |
| **`trips_night`** | **`0.0` trips** | Distinct departures with terminal hour $\in [21, 23] \cup [0, 5]$ ($0.0\%$). |
| **`trips_weekday`** | **`5.0` trips** | Departures active on Monday–Friday schedules in `calendar.txt` ($100.0\%$). |
| **`trips_weekend`** | **`5.0` trips** | Departures active on Saturday–Sunday schedules in `calendar.txt` ($100.0\%$). |
| **`first_departure_hour`** | **`7.0` (07:00)** | Earliest scheduled departure from origin terminal: $25,200 \text{ sec} // 3600 = 7.0$. |
| **`last_departure_hour`** | **`18.0` (18:40)** | Latest scheduled departure from origin terminal: $67,200 \text{ sec} // 3600 = 18.0$. |
| **`service_span_hours`** | **`11.67` hrs** | $(67,200 \text{ sec} - 25,200 \text{ sec}) / 3600.0 = 42,000 / 3600 = 11.6667$ hours. |
| **`operating_days`** | `mon,tue,wed,thu,fri,sat,sun` | Ordered union of active calendar days across all route trips. |

## 5.11 Comprehensive Master Feature Dictionary

The complete schema of the engineered route dataset (`processed/route_features.csv`) is formally documented in Table 10.

### Table 10: Complete Master Route Feature Dictionary (Schema Definition and Engineering Methods)

| Feature Name | Meaning / Description | Source File(s) | Engineering / Calculation Method | Data Type | Original / Derived |
|---|---|---|---|:---:|:---:|
| `city` | Municipal transit authority / metropolitan region | Directory Name | Extracted from parent directory during ingest | `str` | Original |
| `route_id` | Globally unique route identifier across all cities | `routes.txt / .csv` | Formatted string: `"{city}_{raw_route_id}"` | `str` | Derived |
| `original_route_id` | Native route identifier assigned by transit agency | `routes.txt / .csv` | Direct extraction from raw `route_id` column | `str` | Original |
| `route_short_name` | Public-facing route number or line code | `routes.txt / .csv` | Direct extraction (Delhi populated from long name) | `str` | Original |
| `route_long_name` | Descriptive corridor name or terminus points | `routes.txt / .csv` | Direct extraction from raw feed | `str` | Original |
| `trip_count` | Total distinct scheduled trips per day | `trips.txt / .csv` | `.groupby('route_id')['trip_id'].nunique()` | `float64` | Derived |
| `stop_count` | Total distinct physical stops along alignment | `trips`, `stop_times` | Join on `trip_id`, then `.groupby()['stop_id'].nunique()` | `float64` | Derived |
| `route_length_km` | Physical trajectory distance in kilometers | `shapes` or `stops` | Sum of Haversine distances along shape or ordered stops | `float64` | Derived |
| `length_method` | Methodology used to calculate distance | Feed audit | `'shape'` (Bengaluru, Pune) or `'stop_straight_line_estimate'` | `str` | Derived |
| `median_headway_min` | Median interval between consecutive departures | `stop_times`, `trips` | `(start_seconds.diff() / 60.0).median()` by route & direction | `float64` | Derived |
| `trips_morning` | Scheduled departures in morning peak (06:00–11:59) | `stop_times`, `trips` | Count distinct trips departing with hour $\in [6, 11]$ | `float64` | Derived |
| `trips_afternoon` | Scheduled departures in afternoon (12:00–15:59) | `stop_times`, `trips` | Count distinct trips departing with hour $\in [12, 15]$ | `float64` | Derived |
| `trips_evening` | Scheduled departures in evening peak (16:00–20:59) | `stop_times`, `trips` | Count distinct trips departing with hour $\in [16, 20]$ | `float64` | Derived |
| `trips_night` | Scheduled departures at night (21:00–05:59) | `stop_times`, `trips` | Count distinct trips departing with hour $\in [21, 23] \cup [0, 5]$ | `float64` | Derived |
| `trips_weekday` | Scheduled trips active on Monday through Friday | `trips`, `calendar` | Distinct trips with $\ge 1$ weekday active in calendar | `float64` | Derived |
| `trips_weekend` | Scheduled trips active on Saturday or Sunday | `trips`, `calendar` | Distinct trips with Saturday or Sunday active in calendar | `float64` | Derived |
| `first_departure_hour`| Scheduled hour of earliest departure from terminal | `stop_times`, `trips` | `min(start_seconds) // 3600` for that route | `float64` | Derived |
| `last_departure_hour` | Scheduled hour of latest departure from terminal | `stop_times`, `trips` | `max(start_seconds) // 3600` for that route | `float64` | Derived |
| `service_span_hours` | Operational duration between first and last trip | `stop_times`, `trips` | `(max(start_seconds) - min(start_seconds)) / 3600.0` | `float64` | Derived |
| `operating_days` | Union of active weekly service days | `trips`, `calendar` | Concatenated unique day names across route trips | `str` | Derived |
