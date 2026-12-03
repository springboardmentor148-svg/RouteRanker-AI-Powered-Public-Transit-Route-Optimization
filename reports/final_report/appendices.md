# Appendices

## Appendix A: Complete Master Feature Dictionary

The master feature table (`processed/route_features.csv`) defines the operational profile of each transit line across the eight municipal networks:

| Attribute Name | Variable Definition | Data Source | Derivation Logic | Output Data Type | Status in Machine Learning |
|---|---|---|---|:---:|:---:|
| `city` | Operating municipal transit network | Folder Map | Extracted from parent directory path | String | Metadata Reference |
| `route_id` | Globally unique route identifier | `routes.txt / .csv` | Prefixed string `"{city}_{raw_route_id}"` | String | Primary Key (Lookup) |
| `original_route_id` | Native route identifier assigned by agency | `routes.txt / .csv` | Stripped `route_id` from raw feed | String | Metadata Reference |
| `route_short_name` | Public-facing route line code or number | `routes.txt / .csv` | Extracted from feed (Delhi mapped from long name) | String | Metadata Reference |
| `route_long_name` | Descriptive terminal or corridor description | `routes.txt / .csv` | Extracted directly from feed | String | Metadata Reference |
| `trip_count` | Total daily distinct scheduled trips | `trips.txt / .csv` | `.groupby('route_id')['trip_id'].nunique()` | Float64 | Preprocessed (`log1p_scaled`) |
| `stop_count` | Distinct physical stops served along route | `trips`, `stop_times` | Join on `trip_id`, unique count of `stop_id` | Float64 | Preprocessed (`scaled`) |
| `route_length_km` | Spatial trajectory distance in kilometers | `shapes` or `stops` | Sum of Haversine distances along polyline/stops | Float64 | Preprocessed (`capped_log1p_scaled`) |
| `length_method` | Estimation methodology flag | File Audit | `'shape'` (Bengaluru, Pune) vs. `'stop_straight_line_estimate'` | String | Metadata Reference |
| `median_headway_min` | Median interval between consecutive trips | `stop_times`, `trips` | Difference in departure seconds divided by 60 | Float64 | Excluded (Option A Singularity) |
| `trips_morning` | Scheduled departures in morning peak | `stop_times`, `trips` | Terminal departure hour $\in [6, 11]$ | Float64 | Transformed to Proportion |
| `trips_afternoon` | Scheduled departures in afternoon | `stop_times`, `trips` | Terminal departure hour $\in [12, 15]$ | Float64 | Transformed to Proportion |
| `trips_evening` | Scheduled departures in evening peak | `stop_times`, `trips` | Terminal departure hour $\in [16, 20]$ | Float64 | Transformed to Proportion |
| `trips_night` | Scheduled departures at night | `stop_times`, `trips` | Terminal departure hour $\in [21, 23] \cup [0, 5]$ | Float64 | Transformed to Proportion |
| `trips_weekday` | Scheduled trips active Monday–Friday | `trips`, `calendar` | Active weekday calendar service | Float64 | Excluded (Duplicate of trips) |
| `trips_weekend` | Scheduled trips active Saturday–Sunday | `trips`, `calendar` | Active weekend calendar service | Float64 | Excluded (Duplicate of trips) |
| `first_departure_hour`| Earliest scheduled departure hour | `stop_times`, `trips` | Minimum departure seconds // 3600 | Float64 | Preprocessed (`scaled`) |
| `last_departure_hour` | Latest scheduled departure hour | `stop_times`, `trips` | Maximum departure seconds // 3600 | Float64 | Excluded (Collinear with span) |
| `service_span_hours` | Operating duration between first/last trip | `stop_times`, `trips` | (Max departure - Min departure) / 3600 | Float64 | Preprocessed (`scaled`) |
| `operating_days` | Union of active service days | `trips`, `calendar` | Ordered string of active days (e.g. Mon–Sun) | String | Metadata Reference |

---

## Appendix B: City-Wise Dataset Inventory and File Specification Table

Detailed record volume inventory across all files and cities:

| Transit System / City | Core Files Present | Total Files in Archive | routes.txt Rows | trips.txt Rows | stop_times.txt Rows | stops.txt Rows | calendar.txt Rows | Total Row Volume | Total Uncompressed On-Disk Size |
|---|:---:|:---:|---:|---:|---:|---:|---:|---:|---:|
| **Ahmedabad** | All 5 Core | 12 Files | 978 | 14,323 | 646,854 | 3,235 | 1 | 665,391 | ~29.2 MB |
| **Bengaluru** | All 5 Core | 12 Files | 4,434 | 57,836 | 1,540,686 | 9,960 | 1 | 1,612,917 | ~85.3 MB |
| **Davangere** | All 5 Core | 7 Files | 93 | 586 | 17,783 | 146 | 1 | 18,609 | ~597 KB |
| **Delhi** | All 5 Core (.csv) | 5 Files | 1,270 | 50,355 | 2,250,290 | 4,192 | 1 | 2,306,108 | ~80.8 MB |
| **Hubballi-Dharwad** | All 5 Core | 7 Files | 632 | 8,669 | 194,059 | 2,332 | 2 | 205,694 | ~10.7 MB |
| **Mumbai** | All 5 Core | 7 Files | 1,609 | 99,080 | 2,655,026 | 10,279 | 1 | 2,765,995 | ~148.4 MB |
| **Pune** | All 5 Core | 8 Files | 628 | 10,128 | 429,302 | 6,745 | 1 | 446,804 | ~17.6 MB |
| **Rajkot** | All 5 Core | 7 Files | 271 | 3,192 | 94,809 | 760 | 1 | 99,033 | ~3.7 MB |
| **TOTAL** | **All 5 Core** | **65 Files** | **9,915** | **244,169** | **7,828,809** | **37,649** | **9** | **8,120,551** | **~376.2 MB** |

---

## Appendix C: Key Python Code Listings from Executed Notebooks

The following code listings provide verified implementations of key analytical procedures extracted directly from the research notebooks:

### C.1 Haversine Great-Circle Distance Implementation
```python
def haversine_vectorized(lat1, lon1, lat2, lon2):
    """
    Computes great-circle distance (km) between pairs of geographic coordinates.
    """
    R = 6371.0088  # Mean volumetric radius of the Earth in km
    phi1, phi2 = np.radians(lat1), np.radians(lat2)
    delta_phi = np.radians(lat2 - lat1)
    delta_lambda = np.radians(lon2 - lon1)
    
    a = np.sin(delta_phi / 2.0)**2 + np.cos(phi1) * np.cos(phi2) * np.sin(delta_lambda / 2.0)**2
    c = 2.0 * np.arcsin(np.sqrt(a))
    return R * c
```

### C.2 Overnight Cumulative Time Parsing Engine
```python
def parse_gtfs_time_to_seconds(time_str):
    """
    Converts GTFS HH:MM:SS timestamps (supporting hours >= 24) to cumulative seconds.
    """
    parts = time_str.split(':')
    hours = int(parts[0])
    minutes = int(parts[1])
    seconds = int(parts[2])
    return hours * 3600 + minutes * 60 + seconds
```

### C.3 Vectorized Median Headway Calculation
```python
def compute_route_headways(df_trips, df_stop_times):
    """
    Computes median departure headways per route controlling for direction and service.
    """
    # Isolate origin departures
    first_stops = df_stop_times.sort_values('stop_sequence').groupby('trip_id').first().reset_index()
    merged = df_trips.merge(first_stops, on='trip_id')
    
    # Sort chronologically by departure seconds
    merged = merged.sort_values(['route_id', 'direction_id', 'service_id', 'departure_seconds'])
    
    # Calculate intervals in minutes
    merged['headway_min'] = merged.groupby(['route_id', 'direction_id', 'service_id'])['departure_seconds'].diff() / 60.0
    
    # Filter positive intervals and compute median per route
    valid_headways = merged[merged['headway_min'] > 0]
    return valid_headways.groupby('route_id')['headway_min'].median().reset_index()
```

### C.4 Inverted Stop Index for Jaccard Overlap Screening
```python
from collections import defaultdict

def screen_route_stop_overlap(df_route_stops, threshold=0.70):
    """
    Screens intra-city route pairs for physical stop overlap using an inverted index.
    """
    stop_to_routes = defaultdict(set)
    route_to_stops = {}
    
    for _, row in df_route_stops.iterrows():
        r_id = row['route_id']
        s_id = row['stop_id']
        stop_to_routes[s_id].add(r_id)
        if r_id not in route_to_stops:
            route_to_stops[r_id] = set()
        route_to_stops[r_id].add(s_id)
        
    candidates = []
    checked_pairs = set()
    
    for s_id, r_set in stop_to_routes.items():
        r_list = list(r_set)
        for i in range(len(r_list)):
            for j in range(i + 1, len(r_list)):
                r1, r2 = sorted([r_list[i], r_list[j]])
                if (r1, r2) in checked_pairs:
                    continue
                checked_pairs.add((r1, r2))
                
                s1 = route_to_stops[r1]
                s2 = route_to_stops[r2]
                intersection = len(s1 & s2)
                union = len(s1 | s2)
                jaccard = intersection / union if union > 0 else 0.0
                
                if jaccard >= threshold:
                    candidates.append({
                        'route_id_1': r1,
                        'route_id_2': r2,
                        'shared_stops': intersection,
                        'jaccard_similarity': jaccard
                    })
    return pd.DataFrame(candidates)
```

---

## Appendix D: Full Hyperparameter Search Tables (K-Means and DBSCAN)

### D.1 Comprehensive K-Means Metric Evaluation
Detailed metrics across $K = 2$ through $10$:

| $K$ | Inertia (WCSS) | Silhouette Score | Davies-Bouldin | Min Cluster Size | Max Cluster Size | Size Ratio (%) |
|:---:|---:|---:|---:|---:|---:|---:|
| 2 | 73,650.89 | 0.6303 | 0.8413 | 404 | 6,982 | 5.79% |
| 3 | 51,183.19 | 0.4760 | 0.8615 | 346 | 6,075 | 5.70% |
| 4 | 42,219.75 | 0.2725 | 1.1613 | 334 | 3,986 | 8.38% |
| **5** | **35,786.46** | **0.3066** | **1.0384** | **250** | **4,048** | **6.18%** |
| 6 | 31,631.12 | 0.3153 | 1.0467 | 134 | 4,060 | 3.30% |
| 7 | 28,245.38 | 0.3274 | 0.9737 | 133 | 3,998 | 3.33% |
| 8 | 25,099.25 | 0.3263 | 0.9050 | 85 | 3,893 | 2.18% |
| 9 | 22,373.32 | 0.2795 | 0.9954 | 68 | 2,102 | 3.24% |
| 10 | 20,529.48 | 0.2801 | 1.0305 | 67 | 1,466 | 4.57% |

### D.2 Full 27-Run DBSCAN Evaluation Table
Complete sensitivity metrics across $\text{MinPts} \in \{5, 10, 20\}$ and $\epsilon \in [0.4, 2.0]$:

| MinPts | $\epsilon$ | Clusters | Noise Count | Noise % | Largest Cluster | Non-Noise Silhouette | Non-Noise DB |
|:---:|:---:|---:|---:|---:|---:|---:|---:|
| 5 | 0.4 | 105 | 3,379 | 36.60% | 1,020 | -0.0358 | 1.3373 |
| 5 | 0.6 | 41 | 1,344 | 14.56% | 5,756 | -0.1205 | 0.7512 |
| 5 | 0.8 | 27 | 584 | 6.33% | 6,411 | 0.0451 | 0.7638 |
| 5 | 1.0 | 23 | 337 | 3.65% | 6,496 | 0.1211 | 0.8095 |
| 5 | 1.2 | 19 | 191 | 2.07% | 6,548 | 0.1567 | 0.8829 |
| 5 | 1.4 | 15 | 108 | 1.17% | 6,578 | 0.1883 | 0.9596 |
| 5 | 1.6 | 9 | 57 | 0.62% | 8,982 | 0.4612 | 0.7477 |
| 5 | 1.8 | 4 | 24 | 0.26% | 9,150 | 0.4655 | 0.4602 |
| 5 | 2.0 | 2 | 8 | 0.09% | 9,180 | 0.6976 | 0.3023 |
| 10 | 0.4 | 58 | 4,655 | 50.42% | 742 | 0.0794 | 1.6140 |
| 10 | 0.6 | 16 | 2,063 | 22.34% | 5,515 | 0.0073 | 0.7472 |
| 10 | 0.8 | 17 | 842 | 9.12% | 6,062 | 0.1284 | 0.7193 |
| **10** | **1.0** | **16** | **478** | **5.18%** | **6,480** | **0.1579** | **0.7843** |
| 10 | 1.2 | 16 | 303 | 3.28% | 6,541 | 0.1262 | 0.8666 |
| 10 | 1.4 | 11 | 196 | 2.12% | 6,564 | 0.1806 | 0.9251 |
| 10 | 1.6 | 5 | 124 | 1.34% | 8,749 | 0.4905 | 0.4834 |
| 10 | 1.8 | 2 | 80 | 0.87% | 9,108 | 0.7064 | 0.2977 |
| 10 | 2.0 | 2 | 35 | 0.38% | 9,153 | 0.7018 | 0.3002 |
| 20 | 0.4 | 30 | 6,485 | 70.24% | 517 | 0.2373 | 1.2749 |
| 20 | 0.6 | 8 | 2,890 | 31.30% | 5,086 | 0.1370 | 0.7497 |
| 20 | 0.8 | 7 | 1,460 | 15.81% | 5,955 | 0.2128 | 0.7721 |
| 20 | 1.0 | 10 | 777 | 8.42% | 6,147 | 0.1772 | 0.8268 |
| 20 | 1.2 | 8 | 545 | 5.90% | 6,517 | 0.1721 | 0.9079 |
| 20 | 1.4 | 10 | 343 | 3.71% | 6,554 | 0.1689 | 0.8528 |
| 20 | 1.6 | 6 | 179 | 1.94% | 8,611 | 0.4290 | 0.6650 |
| 20 | 1.8 | 3 | 110 | 1.19% | 8,792 | 0.6587 | 0.5808 |
| 20 | 2.0 | 3 | 76 | 0.82% | 8,826 | 0.6563 | 0.5815 |

---

## Appendix E: Additional Per-City Distribution Summaries and Profiles

Summary of core route metrics segmented by municipal transit agency:

| Municipal Network / City | Active Routes | Scheduled Trips (Mean / Median) | Physical Stops (Mean / Median) | Route Length km (Mean / Median) | Service Span hrs (Mean / Median) | Headway min (Mean / Median) |
|---|---:|:---:|:---:|:---:|:---:|:---:|
| **Ahmedabad** | 972 | 21.0 / 12.0 | 38.6 / 38.0 | 21.4 / 18.2 | 11.2 / 12.5 | 68.4 / 45.0 |
| **Bengaluru** | 4,416 | 18.8 / 4.0 | 44.8 / 41.0 | 25.6 / 19.8 | 7.8 / 8.0 | 92.5 / 60.0 |
| **Davangere** | 14 | 41.9 / 38.5 | 28.4 / 27.0 | 11.8 / 10.5 | 12.8 / 13.0 | 32.1 / 25.0 |
| **Delhi** | 1,187 | 42.4 / 28.0 | 42.1 / 40.0 | 24.2 / 21.5 | 13.4 / 14.2 | 45.2 / 30.0 |
| **Hubballi-Dharwad** | 630 | 14.2 / 6.0 | 26.5 / 24.0 | 16.8 / 14.2 | 8.4 / 8.5 | 88.6 / 55.0 |
| **Mumbai** | 1,115 | 39.0 / 18.0 | 34.2 / 31.0 | 16.4 / 14.8 | 12.8 / 14.0 | 54.2 / 32.0 |
| **Pune** | 628 | 22.4 / 12.0 | 36.8 / 34.0 | 18.6 / 16.2 | 9.8 / 10.5 | 74.8 / 50.0 |
| **Rajkot** | 271 | 20.1 / 14.0 | 24.8 / 22.0 | 12.5 / 11.2 | 10.5 / 11.0 | 62.4 / 40.0 |
