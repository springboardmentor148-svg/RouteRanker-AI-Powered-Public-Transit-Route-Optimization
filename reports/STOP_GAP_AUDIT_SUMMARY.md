# Stop-Gap Data Quality Audit



## Objective



Identify GTFS trips containing unusually large straight-line distances between consecutive stops. The audit is intended to identify records requiring investigation, not automatically declare trips invalid.



## Scope



- Cities audited: Bangalore, Mumbai, Telangana

- Trips audited: 152,641

- Trips flagged for review: 64

- Consecutive-stop segments exceeding the screening threshold: 195

- Routes requiring review: 12



## Method



Stop coordinates were used to calculate the Haversine distance between consecutive stops in each trip's ordered stop sequence. Segments exceeding the 50 km screening threshold were flagged.



The threshold is a screening rule, not a universal definition of invalid GTFS data.



These distances represent straight-line geographic separation, not actual road distance, driving distance, or scheduled travel distance.



## Main findings



All 64 flagged trips belong to Telangana. The 195 flagged segments occur across those 64 trips.



Routes with flagged trips:



| Route ID | Flagged trips | Largest flagged gap (km) |

|---|---:|---:|

| 540 | 2 | 215.03 |

| 546 | 2 | 198.97 |

| 113M/217 | 30 | 181.90 |

| 524 | 11 | 162.76 |

| 300 | 1 | 154.95 |

| 219 | 6 | 152.53 |

| 218D | 2 | 147.35 |

| 72H | 3 | 147.35 |

| 250C/219 | 2 | 131.40 |

| 415 | 1 | 115.69 |

| 530 | 1 | 75.62 |

| 216M/P | 3 | 51.47 |



## Outputs



- `stop_gap_trip_audit.csv`: trip-level distance and largest-gap results.

- `stop_gap_segment_audit.csv`: individual consecutive-stop segments requiring review.

- `stop_gap_exceptions.csv`: trip-level exceptions for investigation.

- `estimated_stop_distances.csv`: original straight-line route-distance estimates.

- `estimated_stop_distances_review.csv`: route estimates enriched with review flags.

- `validate_distance_review.py`: automated consistency checks.



## Validation



The validation script passed 19 checks, including row counts, unique route keys, preservation of original distance values, review-label consistency, and explicit identification of straight-line estimates.



## Limitations and next actions



A large geographic gap does not by itself prove that a trip or stop record is invalid. Potential causes include incorrect coordinates, stop assignment problems, unusual route geometry, or source-data issues.



Investigate flagged records against authoritative GTFS source data and geographic references before changing or excluding any records. No source GTFS records were automatically corrected or deleted by this audit.
