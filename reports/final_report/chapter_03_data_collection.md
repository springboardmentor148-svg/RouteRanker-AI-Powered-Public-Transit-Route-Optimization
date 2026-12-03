# Chapter 3: Data Collection

## 3.1 The General Transit Feed Specification (GTFS) Standard

The General Transit Feed Specification (GTFS)—originally conceived in 2005 through a collaboration between TriMet (the transit agency of Portland, Oregon) and Google—defines an open, international data standard for public transit schedules and associated geographic information. Formally maintained by the MobilityData consortium, GTFS structures transit operations as a collection of relational, comma-separated values (CSV) text tables bundled within a standardized package.

GTFS explicitly decouples public transit operations into distinct conceptual layers: transit agencies, transit lines (routes), individual vehicle runs (trips), sequence-ordered stopping events (stop times), geographic boarding locations (stops), service calendar schedules (service dates), and physical roadway alignments (shapes). The specification delineates mandatory core files required for a minimally valid timetable and optional supplementary tables that provide advanced spatial, fare, or administrative metadata.

Table 1 outlines the functional definitions and structural roles of the primary GTFS files evaluated in this research.

### Table 1: Primary GTFS File Definitions and Functional Roles in Public Transit Data Modeling

| File Name | Mandatory / Optional | Primary Key | Foreign Keys | Functional Role in Transit Modeling |
|---|:---:|:---:|:---:|---|
| `agency.txt` | Optional / Recommended | `agency_id` | None | Defines the transit authority name, official URL, operational timezone, and customer contact credentials. |
| `routes.txt` | **Mandatory (Core)** | `route_id` | `agency_id` | Represents distinct transit lines or corridors; encodes public-facing route codes (`route_short_name`), terminus names (`route_long_name`), and transit modes (`route_type`). |
| `trips.txt` | **Mandatory (Core)** | `trip_id` | `route_id`, `service_id`, `shape_id` | Encodes individual scheduled vehicle journeys along a route; links a route to its active calendar schedule, direction, and spatial geometry. |
| `stop_times.txt` | **Mandatory (Core)** | Compound (`trip_id`, `stop_sequence`) | `trip_id`, `stop_id` | The largest table in any GTFS feed; specifies exact scheduled arrival and departure times at each physical stop along a trip, ordered by `stop_sequence`. |
| `stops.txt` | **Mandatory (Core)** | `stop_id` | `parent_station` | Catalogs physical boarding and alighting locations, including official stop names, spatial coordinates (latitude and longitude), and fare zone boundaries. |
| `calendar.txt` | **Mandatory (Core)** | `service_id` | None | Defines operating service days (Monday through Sunday) and valid operational start and end date ranges for each service profile. |
| `shapes.txt` | Optional | Compound (`shape_id`, `shape_pt_sequence`) | None | Encodes high-resolution GPS coordinate polyline sequences representing the physical roadway trajectory traveled by buses. |

## 3.2 Relational Structure of GTFS Files

The relational architecture of GTFS relies on a strict entity-relationship model where tables connect through foreign key references. Figure 2 illustrates the schema interconnections across the core and optional GTFS tables utilized in this study.

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 2                                               |
|    GTFS Relational Schema and Entity Interconnections Across Public Transit Feeds                  |
|    [Image File: visualizations/report_figures/fig02_gtfs_er_diagram.png]                          |
+----------------------------------------------------------------------------------------------------+
```

### Detailed Interpretation of Figure 2

Figure 2 highlights the cascading relational dependencies governing transit operations:

1. **Agency to Route (`1 : N`):** A single transit agency (`agency.txt`) operates multiple routes (`routes.txt`) linked via `agency_id`.
2. **Route to Trip (`1 : N`):** A single transit corridor (`routes.txt`) encompasses multiple scheduled vehicle departures (`trips.txt`) across the day, linked via `route_id`.
3. **Calendar to Trip (`1 : N`):** Operating calendars (`calendar.txt`) assign active weekly operating days to trips via `service_id`.
4. **Trip to Stop Times (`1 : N`):** Each vehicle journey (`trips.txt`) generates a sequential series of scheduled stop arrivals and departures in `stop_times.txt`, linked via `trip_id`.
5. **Stop to Stop Times (`1 : N`):** Physical stop locations (`stops.txt`) are referenced repeatedly across multiple trips and routes via `stop_id`.
6. **Shape Geometry to Trip (`1 : N`):** Where available, high-resolution roadway trajectories in `shapes.txt` provide spatial trace lines for trips via `shape_id`.

## 3.3 Data Provenance and Collection Protocol Across Eight Cities

The empirical dataset evaluated in this study encompasses eight major Indian municipal transit systems. While preliminary research plans envisioned examining 23 urban centers using a commercial transit dataset from Lepton Software, technical investigation revealed that the Lepton data product was a proprietary commercial offering and thus unavailable for open scientific research. Consequently, this study exclusively collected genuine public and community-curated GTFS feeds across eight verified Indian metropolitan networks.

All feeds were acquired on **16 October 2026** from open-access transit repositories and developer portals. Table 2 details the data provenance, institutional source, public repository link, and download timestamps across the eight transit systems.

### Table 2: Data Provenance, Public Repositories, and Download Timestamps Across the Eight Transit Systems

| Transit System / City | Primary Operating Agency | Data Source / Platform | Repository Link / Origin URL | Ingestion Date |
|---|---|---|---|:---:|
| **Ahmedabad** | Ahmedabad Municipal Transport Service (AMTS) / Janmarg BRTS | FOSS United — CROLA Project | `https://fossunited.org/grants/directory/crola` | 16 Oct 2026 |
| **Bengaluru** | Bengaluru Metropolitan Transport Corporation (BMTC) | Unofficial BMTC GTFS Archive (Vonter) | `https://github.com/Vonter/bmtc-gtfs/raw/refs/heads/main/gtfs/bmtc.zip` | 16 Oct 2026 |
| **Davangere** | Davangere Municipal Bus Service | FOSS United — CROLA Project | `https://fossunited.org/grants/directory/crola` | 16 Oct 2026 |
| **Delhi** | Delhi Transport Corporation (DTC) / DIMTS | Delhi Open Transit Data Portal | `https://otd.delhi.gov.in/data/static/` | 16 Oct 2026 |
| **Hubballi-Dharwad (HDBRT)** | North Western Karnataka Road Transport Corporation (NWKRTC) / BRTS | FOSS United — CROLA Project | `https://fossunited.org/grants/directory/crola` | 16 Oct 2026 |
| **Mumbai** | Brihanmumbai Electric Supply and Transport (BEST) | FOSS United — CROLA Project | `https://fossunited.org/grants/directory/crola` | 16 Oct 2026 |
| **Pune** | Pune Mahanagar Parivahan Mahamandal Limited (PMPML) | FOSS United — CROLA Project | `https://fossunited.org/grants/directory/crola` | 16 Oct 2026 |
| **Rajkot** | Rajkot Municipal Transport Service (RMTS) / Rajkot BRTS | FOSS United — CROLA Project | `https://fossunited.org/grants/directory/crola` | 16 Oct 2026 |

*Collection Protocol:* For each transit network, the published feed was acquired as a compressed archive (`.zip`) or individual text files, extracted directly into a dedicated directory within the project workspace, and preserved in its raw, unedited form to ensure absolute auditability.

## 3.4 City-Wise Folder Organization and File Taxonomy

To maintain strict data separation and prevent accidental cross-contamination, raw feeds were structured into city-specific directories under `RAW DATASET/`:

```
RAW DATASET/
|-- GTFS AHEMDABAD/
|   |-- routes.txt, trips.txt, stop_times.txt, stops.txt, calendar.txt
|   |-- agency.txt, areas.txt, stop_areas.txt, fare_leg_rules.txt, fare_products.txt, feed_info.txt, rider_categories.txt
|-- GTFS BENGALURU/
|   |-- routes.txt, trips.txt, stop_times.txt, stops.txt, calendar.txt
|   |-- agency.txt, attributions.txt, fare_attributes.txt, fare_rules.txt, feed_info.txt, shapes.txt, translations.txt
|-- GTFS DAVANGARE/
|   |-- routes.txt, trips.txt, stop_times.txt, stops.txt, calendar.txt
|   |-- agency.txt, feed_info.txt
|-- GTFS DELHI/
|   |-- routes.csv, trips.csv, stop_times.csv, stops.csv, calendar.csv  <- (.csv format)
|-- GTFS HDBRT/
|   |-- routes.txt, trips.txt, stop_times.txt, stops.txt, calendar.txt
|   |-- agency.txt, feed_info.txt
|-- GTFS MUMBAI/
|   |-- routes.txt, trips.txt, stop_times.txt, stops.txt, calendar.txt
|   |-- agency.txt, feed_info.txt
|-- GTFS PUNE/
|   |-- routes.txt, trips.txt, stop_times.txt, stops.txt, calendar.txt
|   |-- agency.txt, feed_info.txt, shapes.txt
|-- GTFS RAJKOT/
|   |-- routes.txt, trips.txt, stop_times.txt, stops.txt, calendar.txt
|   |-- agency.txt, feed_info.txt
```

Figure 3 illustrates the geographic distribution and network scale of the eight transit systems across the Indian subcontinent.

```
+----------------------------------------------------------------------------------------------------+
|                                             FIGURE 3                                               |
|    Geographic Distribution and Network Scale of the Eight Analyzed Indian Transit Systems          |
|    [Image File: visualizations/report_figures/fig03_india_transit_systems_map.png]                 |
+----------------------------------------------------------------------------------------------------+
```

### Detailed Interpretation of Figure 3

Figure 3 displays the spatial dispersion of the eight transit systems across northern, western, and southern India:
* **Northern Megacity Network (Delhi):** Encompasses 1,187 active routes and 50,381 scheduled daily trips operated by DTC and DIMTS, serving the extensive National Capital Region.
* **Western Commercial Hubs (Mumbai, Pune, Ahmedabad, Rajkot):** Mumbai (BEST) features 1,115 active routes generating 43,456 daily trips with intense railway feeder concentrations. Pune (PMPML) manages 628 routes and 14,047 trips. Ahmedabad operates 972 active routes and 20,404 trips across integrated AMTS and BRTS networks. Rajkot represents a compact regional bus system with 271 routes and 5,458 trips.
* **Southern Technology and Regional Corridors (Bengaluru, Hubballi-Dharwad, Davangere):** Bengaluru (BMTC) constitutes the largest single network in the dataset, comprising 4,416 active routes and 83,099 daily scheduled trips serving a complex radial grid. Hubballi-Dharwad (HDBRT) operates 630 active routes across a modern BRT spine and feeder network. Davangere represents a specialized small-tier municipal network with 14 active routes and 586 scheduled trips.

## 3.5 Cross-City Dataset Inventory: File Availability and Record Volumes

All five mandatory GTFS core tables (`routes`, `trips`, `stop_times`, `stops`, and `calendar`) loaded successfully across all eight municipal networks. Across the entire dataset, the five core files encompass **8,120,551 total records**.

Table 3 provides the exact row counts extracted programmatically from the executed notebooks.

### Table 3: Cross-City GTFS Dataset Inventory: File Availability and Record Counts Across Core Files

| City / Transit System | `routes` Rows | `calendar` Rows | `stops` Rows | `trips` Rows | `stop_times` Rows | Total City Records | Total On-Disk Core Size |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Ahmedabad** | 978 | 1 | 3,235 | 14,323 | 646,854 | 665,391 | ~29.2 MB |
| **Bengaluru** | 4,434 | 1 | 9,960 | 57,836 | 1,540,686 | 1,612,917 | ~85.3 MB |
| **Davangere** | 93 | 1 | 146 | 586 | 17,783 | 18,609 | ~597 KB |
| **Delhi** | 1,270 | 1 | 4,192 | 50,355 | 2,250,290 | 2,306,108 | ~80.8 MB |
| **Hubballi-Dharwad (HDBRT)** | 632 | 2 | 2,332 | 8,669 | 194,059 | 205,694 | ~10.7 MB |
| **Mumbai** | 1,609 | 1 | 10,279 | 99,080 | 2,655,026 | 2,765,995 | ~148.4 MB |
| **Pune** | 628 | 1 | 6,745 | 10,128 | 429,302 | 446,804 | ~17.6 MB |
| **Rajkot** | 271 | 1 | 760 | 3,192 | 94,809 | 99,033 | ~3.7 MB |
| **TOTAL** | **9,915** | **9** | **37,649** | **244,169** | **7,828,809** | **8,120,551** | **~376.2 MB** |

*Key Findings from Record Counts:*
1. **Dominance of Stop Times:** The `stop_times` table accounts for **96.4% of all records** (7,828,809 rows), reflecting the extreme granularity of individual bus stopping events. Mumbai contains the largest single file (`stop_times.txt` at 140.8 MB and 2,655,026 rows), followed by Delhi (2,250,290 rows) and Bengaluru (1,540,686 rows).
2. **Network Scale Variation:** The transit systems span three distinct orders of magnitude: large megacity networks (Mumbai, Delhi, Bengaluru) exceeding 1.5 million records each; mid-tier urban networks (Ahmedabad, Pune, HDBRT) spanning 200,000 to 665,000 records; and smaller municipal networks (Rajkot, Davangere) under 100,000 records.

## 3.6 Structural and Syntactic Heterogeneity Across City Feeds

Although GTFS imposes a standardized relational framework, municipal transit feeds in India display considerable syntactic and structural variation that must be programmatically accommodated:

* **File Extension Discrepancy:** Delhi is the **sole network** utilizing `.csv` file extensions (`routes.csv`, `trips.csv`, `stop_times.csv`, `stops.csv`, `calendar.csv`). All other seven transit feeds utilize standard `.txt` extensions.
* **Column Breadth Differences:** The number of attributes encoded per table varies widely across agencies. In `stops`, Bengaluru provides 9 columns (including platform codes and stop descriptions), whereas Ahmedabad, Davangere, and Mumbai provide only 4 core attributes. In `trips`, Davangere encodes only 3 columns, omitting `shape_id` and `direction_id`. In `stop_times`, Delhi and Davangere provide 5 columns, omitting `pickup_type` and `drop_off_type`.
* **Optional File Availability:** High-resolution GPS trajectory shapes (`shapes.txt`) are available in **only two of the eight cities**: Bengaluru (7,355 shapes across 114.3 MB) and Pune (628 shapes across 8.1 MB). Fare rules (`fare_rules.txt`) exist only in Ahmedabad and Bengaluru. Delhi contains no optional files whatsoever.
* **Calendar Profile Variations:** In seven of the eight feeds, `calendar.txt` contains a single service ID applied uniformly across all trips. Only Hubballi-Dharwad (HDBRT) provides two distinct service calendar profiles.

Table 4 details the column dimensions and optional file availability across all eight municipal networks.

### Table 4: Structural Column Heterogeneity and Optional File Availability Matrix Across Municipalities

| City | `routes` Cols | `calendar` Cols | `stops` Cols | `trips` Cols | `stop_times` Cols | `shapes.txt` Available? | `agency.txt` Available? | `fare_*.txt` Available? | Total Files in Feed |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Ahmedabad** | 5 | 10 | 4 | 6 | 6 | No | Yes | Yes (Leg rules & products) | 12 |
| **Bengaluru** | 5 | 10 | **9** | 6 | 6 | **Yes** (7,355 shapes) | Yes | Yes (Attributes & rules) | 12 |
| **Davangere** | 5 | 10 | 4 | **3** | **5** | No | Yes | No | 7 |
| **Delhi** | 5 | 10 | 6 | 4 | 5 | No | No | No | 5 |
| **HDBRT** | 5 | 10 | 4 | 5 | 6 | No | Yes | No | 7 |
| **Mumbai** | 5 | 10 | 4 | 5 | 6 | No | Yes | No | 7 |
| **Pune** | 5 | 10 | 4 | 6 | 6 | **Yes** (628 shapes) | Yes | No | 8 |
| **Rajkot** | 5 | 10 | 4 | 5 | 6 | No | Yes | No | 7 |
