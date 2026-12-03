# Chapter 7: Data Preprocessing

## 7.1 Schema Harmonization and Isolation of Unserved Catalog Routes

The transition from exploratory feature engineering to machine learning requires constructing an orthogonal, normalized, and leak-free numerical feature matrix. The initial route table (`processed/route_features.csv`) encompasses 9,915 cataloged routes. However, as established in the data quality audit, **682 of these routes (6.88%)** represent inactive catalog entries published by transit authorities without active scheduled trips in `trips.txt`.

Retaining these 682 inactive routes in distance-based clustering algorithms would induce severe distortions. Because their operational features (`trip_count`, `stop_count`, `route_length_km`, and headway) are missing, imputing them with zero would falsely classify them as operational bus services operating with zero length and zero stops. Conversely, dropping them indiscriminately would compromise audit traceability.

*Methodological Solution:* The 682 inactive routes were programmatically separated from the active network and archived in `processed/unserved_routes_catalog.csv`. This isolated cohort leaves **9,233 active scheduled routes** possessing 100% complete timetable records. Across these 9,233 active routes, missing values in core operational features are exactly zero.

Furthermore, line identifiers for Delhi routes—which were missing in `route_short_name`—were standardized by extracting the public line designations from `route_long_name` within the metadata lookup table (`processed/route_lookup_all.csv`), ensuring full cross-city queryability without altering model inputs.

## 7.2 Investigation and Treatment of Missing Data (Indicator Flags vs. Imputation)

Following the isolation of inactive catalog routes, missing data was audited across all candidate modeling features:

1. **Continuous Core Features (`trip_count`, `stop_count`, `route_length_km`, `service_span_hours`, `first_departure_hour`, and diurnal trip shares):** Zero missing values exist across all 9,233 active routes.
2. **`median_headway_min` (Headway Missingness):** Median headway is missing on **2,333 active routes** (25.27% of active routes). These represent routes that operate only one scheduled trip per day, or only one trip per direction, where consecutive departures do not exist.
   * *Treatment Rationale (Option A):* Rather than applying artificial zero-imputation (which would falsely suggest infinite frequency) or mean imputation (which would distort distance calculations), `median_headway_min` was **excluded from the distance-based clustering matrix**. It was preserved in the metadata lookup table as an auxiliary evaluative metric.

## 7.3 Outlier Mitigation: Capping Trajectory Length Spikes

As identified in the exploratory data quality audit, 27 routes in Bengaluru possessed computed route lengths exceeding $200$ km (up to $10,466.58$ km) due to coordinate oscillation in raw agency shape sequences. Because distance-based clustering algorithms (such as K-Means) compute Euclidean distances that square feature values, an extreme value of $10,466$ km would dominate the entire clustering space, forcing all other 9,206 routes into compressed, indistinguishable partitions.

*Methodological Treatment:* In strict adherence to transit data governance, these routes were **not deleted**, as they carry valid daily passenger services. Instead, spatial trajectory length was **capped at the training partition 99th percentile ($82.60\text{ km}$)**:

$$\text{route\_length\_capped} = \min(\text{route\_length\_km}, 82.60)$$

This operation preserves the operational scale of these services while bounding their geometric leverage in feature space.

## 7.4 Distributional Normalization via Logarithmic Transformation ($\ln(1+x)$)

Both `trip_count` and `route_length_km` exhibit extreme positive right-skewness ($\gamma_1 = +3.71$ and $\gamma_1 = +88.83$, respectively). In distance-based machine learning, heavy right-skewness causes extreme high-frequency corridors (e.g. Mumbai station feeders with 500+ trips) to exert disproportionate leverage over cluster centroid updates.

To contract long upper tails while preserving monotonicity and non-negativity, a natural logarithmic transformation ($\ln(1+x)$) was applied:

$$z = \ln(1 + x)$$

*Impact on Distributional Skewness:*
* **`trip_count`:** Skewness was reduced from **$+3.71$ to $+0.54$**, transforming a heavily skewed volume into an approximately normal distribution.
* **`route_length_km`:** Following 99th percentile capping and $\ln(1+x)$ transformation, skewness was reduced from **$+88.83$ to $-0.35$**, eliminating artificial outlier distortion.

## 7.5 Categorical Encoding: Nominal Diurnal Period Indicators

The operational orientation of each route is classified by its dominant departure window (`period_morning`, `period_afternoon`, `period_evening`, `period_night`). Because diurnal operational periods are nominal categories without an inherent linear magnitude, applying Label Encoding (e.g., assigning integers 0, 1, 2, 3) would impose an artificial metric structure (e.g., implying that night is three times greater than morning, or that afternoon is closer to morning than to night).

*Methodological Treatment:* Nominal time periods were encoded using `OneHotEncoder(drop=None, sparse_output=False)` from scikit-learn, generating four orthogonal binary indicator columns taking values in $\{0, 1\}$:
* `period_afternoon`: Active if afternoon is the dominant period.
* `period_evening`: Active if evening peak is the dominant period.
* `period_morning`: Active if morning peak is the dominant period.
* `period_night`: Active if nocturnal hours represent the dominant period.

In Euclidean distance space, two routes sharing the same dominant operational period incur zero distance penalty, whereas routes with differing dominant periods incur a symmetric, orthogonal distance penalty of $\sqrt{1^2 + 1^2} = \sqrt{2} \approx 1.414$.

## 7.6 Robust Feature Scaling via Median and Interquartile Range

In multi-dimensional clustering, features with broad numerical ranges (such as stop counts spanning 2 to 184) inherently overwhelm features with narrow ranges (such as diurnal trip shares spanning 0.0 to 1.0). Therefore, all continuous attributes must be placed on a standardized numerical scale.

Standard $z$-score standardization ($z = (x - \mu)/\sigma$) relies on the sample mean ($\mu$) and standard deviation ($\sigma$), both of which are severely distorted by transit outliers. To ensure robust normalization, feature scaling was executed using `RobustScaler` from scikit-learn, which centers data around the median and scales by the Interquartile Range (IQR):

$$z_j = \frac{x_j - \text{median}(x_j)}{\text{IQR}(x_j)} = \frac{x_j - Q_2(x_j)}{Q_3(x_j) - Q_1(x_j)}$$

Where $Q_1, Q_2, Q_3$ represent the 25th, 50th, and 75th percentiles of feature $j$, respectively.

Table 21 provides the exact center (median) and scale (IQR) parameters fitted strictly on the 80% training partition ($N=7,386$).

### Table 21: RobustScaler Parameters (Median Center and Interquartile Range Scale) Fitted on Training Split

| Feature Index | Feature Name | Center Metric ($\text{Median}$) | Scale Metric ($\text{IQR} = Q_3 - Q_1$) | Mathematical Formulation |
|:---:|---|---:|---:|---|
| **0** | `trip_count_log1p` | **2.0794** ($\approx 7.0$ trips) | **2.2687** | $z_0 = (x_0 - 2.0794) / 2.2687$ |
| **1** | `stop_count` | **37.0000** stops | **37.0000** stops | $z_1 = (x_1 - 37.0) / 37.0$ |
| **2** | `route_length_km_log1p` | **2.9068** ($\approx 17.3$ km) | **0.9994** | $z_2 = (x_2 - 2.9068) / 0.9994$ |
| **3** | `service_span_hours` | **10.2500** hours | **12.3300** hours | $z_3 = (x_3 - 10.25) / 12.33$ |
| **4** | `first_departure_hour` | **6.0000** (06:00) | **2.0000** hours | $z_4 = (x_4 - 6.0) / 2.0$ |
| **5** | `morning_trip_share` | **0.4375** (43.75%) | **0.2381** (23.81%) | $z_5 = (x_5 - 0.4375) / 0.2381$ |
| **6** | `evening_trip_share` | **0.1774** (17.74%) | **0.2777** (27.77%) | $z_6 = (x_6 - 0.1774) / 0.2777$ |
| **7** | `night_trip_share` | **0.0000** (0.00%) | **0.0666** (6.66%) | $z_7 = (x_7 - 0.0) / 0.0666$ |

## 7.7 Feature Selection: Multicollinearity Screening and Removal of Redundant Fields

Retaining collinear or mathematically redundant features in Euclidean distance algorithms produces artificial distortion by implicitly double- or triple-weighting specific dimensions.

Table 20 details the architectural feature selection matrix, documenting inclusions, exclusions, and operational rationales.

### Table 20: Preprocessing Feature Architecture: Inclusions, Exclusions, and Mathematical Rationale

| Category | Candidate Feature | Treatment | Mathematical / Operational Rationale |
|---|---|:---:|---|
| **Modeling Feature Matrix** | `trip_count_log1p_scaled` | **Included** | Captures overall daily service scale; log-normalized to reduce skewness. |
| | `stop_count_scaled` | **Included** | Captures physical boarding accessibility and corridor stopping density. |
| | `route_length_km_log1p_scaled` | **Included** | Captures spatial alignment distance; capped at 99th percentile ($82.60$ km). |
| | `service_span_hours_scaled` | **Included** | Measures daily operating longevity from first to last departure. |
| | `first_departure_hour_scaled` | **Included** | Captures service inception timing; separates early-morning workman runs. |
| | `morning_trip_share_scaled` | **Included** | Scale-free diurnal proportion measuring morning commuter rush intensity. |
| | `evening_trip_share_scaled` | **Included** | Scale-free diurnal proportion measuring evening commuter return intensity. |
| | `night_trip_share_scaled` | **Included** | Scale-free diurnal proportion measuring nocturnal service intensity. |
| | `period_afternoon` | **Included** | One-hot binary indicator for afternoon operational dominance. |
| | `period_evening` | **Included** | One-hot binary indicator for evening peak operational dominance. |
| | `period_morning` | **Included** | One-hot binary indicator for morning peak operational dominance. |
| | `period_night` | **Included** | One-hot binary indicator for nocturnal operational dominance. |
| **Excluded Redundancies** | `trips_weekday`, `trips_weekend` | **Excluded** | **100% duplicate** of `trip_count` ($r = 1.000$, $\max |\text{diff}| = 0.0$); would triple-weight volume. |
| | `last_departure_hour` | **Excluded** | Collinear with $\text{first\_departure\_hour} + \text{service\_span\_hours}$ ($r = 0.962$). |
| | Raw period counts (`trips_morning`, etc.) | **Excluded** | Collinear by construction ($\sum \text{period\_trips} = \text{trip\_count}$, $r = 0.78$ to $0.97$). |
| | `median_headway_min` | **Excluded** | Missing on 2,333 single-trip routes; excluded per Option A to prevent singularity. |
| | `city` | **Excluded** | Excluded from distance matrix to prevent artificial geographic segregation by fixed penalty $\sqrt{2}$. |
| **Metadata Reference** | `route_id`, `original_route_id` | **Metadata** | Primary reference keys; preserved in lookup tables, strictly excluded from matrix. |
| | `route_short_name`, `route_long_name` | **Metadata** | Textual line descriptors; preserved in lookup tables for interpretation. |
| | Quality audit flags | **Metadata** | Data quality indicators; preserved in `processed/route_features_flagged.csv`. |

## 7.8 Stratified Train-Validation Splitting and Data Leakage Prevention

To evaluate model generalizability and prevent data leakage, the 9,233 active routes were partitioned into an 80% training set ($N=7,386$) and a 20% validation set ($N=1,847$).

Because transit network structures vary across agencies (e.g., BMTC emphasizes radial branching while BEST emphasizes high-frequency station feeders), splitting the data purely at random would risk unequal agency representation across partitions. Therefore, stratified sampling was enforced across municipal transit agencies using `train_test_split(..., stratify=df['city'], random_state=42)`.

Table 22 provides the exact route distribution across the training and validation partitions.

### Table 22: Stratified 80:20 Train-Validation Split Distribution Preserving Municipal Network Proportions

| Municipal Transit Network / City | Total Active Routes | Training Partition (80.0%) | Validation Partition (20.0%) | Exact Split Ratio (%) |
|---|---:|---:|---:|:---:|
| **Ahmedabad** | 972 | 778 | 194 | 80.04% / 19.96% |
| **Bengaluru** | 4,416 | 3,533 | 883 | 80.00% / 20.00% |
| **Davangere** | 14 | 11 | 3 | 78.57% / 21.43% |
| **Delhi** | 1,187 | 950 | 237 | 80.03% / 19.97% |
| **Hubballi-Dharwad (HDBRT)** | 630 | 504 | 126 | 80.00% / 20.00% |
| **Mumbai** | 1,115 | 892 | 223 | 80.00% / 20.00% |
| **Pune** | 628 | 502 | 126 | 79.94% / 20.06% |
| **Rajkot** | 271 | 216 | 55 | 79.70% / 20.30% |
| **TOTAL ACTIVE ROUTES** | **9,233** | **7,386** | **1,847** | **80.00% / 20.00%** |

### Rigorous Leakage Prevention Protocol

Data leakage occurs when information from the validation or testing partition contaminates the training process. In this pipeline, zero data leakage was guaranteed through three structural controls:

1. **Train-Only Parameter Fitting:** The 99th percentile capping threshold ($82.60$ km), the `RobustScaler` medians and IQRs, and the `OneHotEncoder` category bins were fitted **strictly on `X_train`**.
2. **Out-of-Sample Transformation:** The validation partition (`X_val`) was transformed using the pre-fitted training objects, with zero re-estimation of medians, quartiles, or categories.
3. **Hyperparameter Isolation:** Model selection (determining optimal $K$ in K-Means and evaluating DBSCAN parameter grids) was executed strictly on the training partition. The validation partition was reserved exclusively for out-of-sample stability verification.

## 7.9 Serialization of Preprocessing Transformers and Pipeline Objects

To guarantee end-to-end reproducibility and facilitate downstream deployment, all preprocessed datasets, lookup tables, and fitted transformation objects were serialized to disk:

* `processed/X_train.csv` ($7,386 \times 12$ normalized numerical matrix).
* `processed/X_val.csv` ($1,847 \times 12$ normalized numerical matrix).
* `processed/X_all.csv` ($9,233 \times 12$ complete network matrix).
* `processed/route_lookup_train.csv`, `route_lookup_val.csv`, `route_lookup_all.csv` (metadata tables preserving agency codes, route identifiers, and line names).
* `processed/feature_scaler.joblib` (fitted `RobustScaler` object).
* `processed/one_hot_encoder_period.joblib` (fitted `OneHotEncoder` object).
* `processed/feature_list.json` (ordered array of the 12 model feature column names).
