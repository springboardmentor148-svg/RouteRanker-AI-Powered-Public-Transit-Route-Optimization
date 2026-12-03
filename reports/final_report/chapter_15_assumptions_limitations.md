# Chapter 15: Assumptions and Limitations

## 15.1 Scheduled Timetable Constraints: Absence of Passenger Demand Data

The foremost methodological boundary of this research is its exclusive reliance on scheduled supply-side General Transit Feed Specification (GTFS) data. GTFS feeds encode the planned service intent of public transit authorities—specifying intended vehicle departure times, physical stop locations, and published route alignments.

Crucially, **the dataset contains zero passenger counts, electronic fare transactions, ticket sales, vehicle load factors, or boarding/alighting numbers**. Consequently:
* **No Inferences on Passenger Crowding:** A transit route operating with 400 scheduled departures per day cannot be presumed to be profitable, crowded, or meeting passenger demand; it merely reflects a high commitment of vehicle supply.
* **No Inferences on Route Inefficiency:** A route operating only two scheduled trips per day cannot be characterized as "underutilised" or "wasteful"; it may represent a critically packed school shuttle, a vital rural healthcare lifeline, or an industrial shift connection carrying maximum passenger loads during its isolated departures.
* **Prohibition of Performance Labels:** In strict adherence to scientific rigor, this study avoids designating any route as *"overcrowded"*, *"underutilised"*, or *"inefficient"*. All classifications represent objective operational patterns, and all candidate findings are presented strictly as hypotheses for further field investigation.

## 15.2 Geographic and Institutional Sample Limitations (Eight Cities)

While the research encompasses eight diverse metropolitan transit systems representing 9,233 active routes and over 8.12 million timetable records, the sample possesses inherent geographic boundaries:
1. **Sample Size vs. National Scale:** India contains over 100 municipal bus transit undertakings. The eight networks examined (Ahmedabad, Bengaluru, Davangere, Delhi, Hubballi-Dharwad, Mumbai, Pune, and Rajkot) reflect cities where high-quality open GTFS feeds were publicly accessible. Prominent major transit systems—such as Chennai (MTC), Kolkata (CSTC/WBTC), Hyderabad (TSRTC), and Jaipur (JCTSL)—were not included due to the absence of public, verified GTFS feeds during the data acquisition window.
2. **Institutional Governance Variations:** The agencies analyzed operate under diverse organizational frameworks: State Transport Undertakings (e.g., BMTC, NWKRTC), municipal undertakings (e.g., BEST, AMTS), and Special Purpose Vehicles (e.g., HDBRT). Operational differences in catalog maintenance (such as BEST retaining 494 inactive routes vs. PMPML maintaining zero inactive routes) reflect local administrative conventions rather than physical differences in bus operations.
3. **Absence of the Proprietary Lepton Dataset:** The original preliminary concept plan contemplated analyzing 23 Indian cities using a commercial dataset from Lepton Software. However, technical evaluation confirmed that the Lepton dataset is a proprietary commercial product requiring licensing fees; consequently, this study was executed strictly on genuine open-access feeds across eight verified municipal systems.

## 15.3 Feed Heterogeneity, Shape Data Omissions, and Geometric Approximations

Technical discrepancies in feed formatting and optional table availability introduce geometric approximations:
1. **Geometric Trajectory Fallbacks:** High-resolution GPS roadway shapes (`shapes.txt`) were published in only two of the eight cities: Bengaluru (7,355 shapes) and Pune (628 shapes). In the remaining six cities, spatial route lengths were estimated using straight-line Haversine calculations between consecutive ordered stops. While stop-to-stop Haversine distance provides a consistent, rank-preserving proxy for transit alignment extent, it underestimates true roadway distances along curvy, circuitous urban streets by an estimated 10% to 20% compared to true wheel-distance odometry.
2. **Raw Feed Shape Coordinate Corruption:** As documented in the exploratory quality audit, 27 routes in the raw Bengaluru (BMTC) feed contained oscillating coordinate sequences that produced synthetic lengths exceeding hundreds of kilometers (up to $10,466$ km). While capping these lengths at the training 99th percentile ($82.60$ km) successfully mitigated feature distortion during machine learning, the true physical lengths of these 27 lines remain approximated.
3. **Calendar Availability Uniformity:** In seven of the eight transit networks, `calendar.txt` encoded active service uniformly across all seven days of the week, preventing empirical modeling of weekday commuter rushes versus weekend shopping dispersals.

## 15.4 Mathematical Sensitivity of Distance Metrics and Scaling Regimes

Unsupervised clustering algorithms (both K-Means and DBSCAN) are fundamentally sensitive to feature engineering decisions, feature scaling parameters, and distance metric choices:
1. **Euclidean Metric Assumptions:** K-Means minimizes squared Euclidean distance, implicitly assuming that cluster components are convex and isotropic (spherical). While logarithmic transformation ($\ln(1+x)$) and `RobustScaler` successfully normalized feature distributions, feature dimensions that exhibit multi-modal or non-linear manifolds may be partitioned sub-optimally.
2. **DBSCAN Parameter Fragility:** DBSCAN behavior is highly sensitive to the interaction between $\epsilon$ and $\text{MinPts}$. As demonstrated in the 27-run parameter sweep, an $\epsilon$ shift of just $+0.4$ (from $1.2$ to $1.6$) triggers a catastrophic mega-cluster collapse swallowing over 94% of the entire network, while an $\epsilon$ shift of $-0.4$ (to $0.6$) fragments the network into over 2,000 noise points. The chosen setting ($\epsilon=1.0, \text{MinPts}=10$) represents an optimal empirical operating point, but alternative density thresholds would yield slightly shifted noise cohorts.
3. **Missing Headway Treatment (Option A):** Because 2,333 active routes operate only one scheduled trip per day (or one trip per direction), consecutive departure intervals do not exist. While excluding `median_headway_min` from the distance matrix prevented mathematical singularity, it means that cluster assignments do not directly reflect departure frequency intervals, relying instead on total trip volume and operating span as proxies.

## 15.5 Policy Perspective: Archetypes as Descriptive Baselines, Not Mandates

A critical institutional limitation concerns how the findings of this report must be interpreted by policymakers, transit managers, and academic researchers:
* **Descriptive Not Prescriptive:** The five K-Means clusters and sixteen DBSCAN components represent **descriptive mathematical groupings** of current timetable supply. They reflect what transit authorities currently schedule; they do **not** dictate what authorities *should* schedule.
* **Clusters Are Not Recommendations:** Assigning a route to Cluster 1 (Morning Peak Shuttle) is an empirical characterization of its timetable, not an operational mandate that the route must remain a morning-only service.
* **Noise Is Not Error:** Routes flagged as noise by DBSCAN (such as midnight airport connectors, long-haul orbital express lines, and terminal pull-outs) represent valid, essential transit services operating in sparse regions of the feature space. Transit planners must never interpret noise classification as a justification for route termination.
