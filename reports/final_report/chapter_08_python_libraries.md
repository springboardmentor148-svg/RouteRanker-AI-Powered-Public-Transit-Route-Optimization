# Chapter 8: Python Libraries and Their Practical Use Cases

## 8.1 Role of Open-Source Python in Transit Data Science

The analytical pipeline developed in this study relies entirely on the open-source Python scientific computing ecosystem. Public transit schedule analytics requires handling millions of relational database rows, executing high-dimensional vector linear algebra, computing great-circle geographic distances, and training non-linear machine learning estimators. Python provides a cohesive, unified environment where data wrangling, geospatial processing, statistical modeling, and publication-grade visualization integrate seamlessly without requiring disparate proprietary software platforms.

## 8.2 Core Data Wrangling and Mathematics: Pandas and NumPy

### Pandas (`pandas >= 2.2.0`)
Pandas serves as the primary data manipulation engine across all stages of the research. In transit data science, Pandas structures raw GTFS text files into tabular `DataFrame` structures, executes complex multi-table relational joins, performs split-apply-combine aggregations across route sequences, and handles temporal time series structures.
* **Key Classes & Functions Utilized:** `pd.read_csv()`, `DataFrame.merge()`, `DataFrame.groupby()`, `Series.nunique()`, `Series.diff()`, `pd.cut()`, `pd.qcut()`, `pd.crosstab()`, `DataFrame.corr()`.

### NumPy (`numpy >= 2.0.0`)
NumPy powers underlying vector mathematics and high-performance array calculations. In this research, NumPy computes element-wise trigonometric transformations for the Haversine great-circle formula, executes natural logarithmic contractions ($\ln(1+x)$), evaluates Euclidean norm distances in multi-dimensional space, and conducts percentile boundary calculations.
* **Key Functions Utilized:** `np.log1p()`, `np.linalg.norm()`, `np.arcsin()`, `np.sin()`, `np.cos()`, `np.sqrt()`, `np.radians()`, `np.percentile()`, `np.sort()`, `np.where()`.

## 8.3 Machine Learning and Transformation: Scikit-Learn

Scikit-learn (`scikit-learn >= 1.5.0`) provides the machine learning algorithms, preprocessing transformers, model selection utilities, and evaluation metrics used throughout the research:

1. **Preprocessing & Feature Engineering:**
   * `sklearn.preprocessing.RobustScaler`: Centers continuous attributes around the sample median and scales by the Interquartile Range (IQR), neutralizing transit outlier distortion.
   * `sklearn.preprocessing.OneHotEncoder`: Encodes nominal diurnal period categories into orthogonal binary dummy variables.
2. **Model Selection & Validation:**
   * `sklearn.model_selection.train_test_split`: Partitions the active network into an 80% training set and a 20% validation set with stratification across municipal transit agencies (`stratify=df['city']`).
   * `sklearn.model_selection.StratifiedKFold`: Implements 5-fold stratified cross-validation for hyperparameter tuning in supervised classification.
3. **Unsupervised Clustering & Geometry:**
   * `sklearn.cluster.KMeans`: Partitions feature space into $K$ spherical clusters using Lloyd’s algorithm with `k-means++` initialization and multi-start seeding (`n_init=10`).
   * `sklearn.cluster.DBSCAN`: Discovers density-connected clusters of arbitrary geometry and isolates non-conformist outlier routes as noise points (`-1`).
   * `sklearn.neighbors.NearestNeighbors`: Computes sorted Euclidean distances to the $k$-th nearest neighbor ($k \in \{5, 10, 20\}$) for detecting the diagnostic knee inflection in DBSCAN parameter tuning.
4. **Dimensionality Reduction:**
   * `sklearn.decomposition.PCA`: Reduces the 12-dimensional scaled feature space to two orthogonal principal components for macroscopic 2D cluster visualization.
5. **Supervised Classification Ensembles:**
   * `sklearn.ensemble.RandomForestClassifier`: Fits an ensemble of 200 de-correlated decision trees with bootstrap aggregation to predict planned operational service level tiers.
6. **Quantitative Evaluation Metrics:**
   * `silhouette_score`, `davies_bouldin_score`, `adjusted_rand_score`, `adjusted_mutual_info_score`, `accuracy_score`, `precision_score`, `recall_score`, `f1_score`, `confusion_matrix`.

## 8.4 High-Performance Gradient Tree Boosting: XGBoost

XGBoost (`xgboost >= 3.4.0`) implements regularized, gradient-boosted decision trees designed for computational speed and predictive accuracy. In this research, `XGBClassifier` was tuned and evaluated as a benchmark against Random Forest for supervised service-level tier classification. XGBoost sequentially fits decision trees to minimize a multi-class cross-entropy loss function while applying $L_1$ and $L_2$ leaf-weight regularization penalties to prevent overfitting.

## 8.5 Spatial Geometry and Geospatial Mapping: Folium and GeoPandas

* **Folium (`folium >= 0.17.0`):** Leverages the Leaflet.js library to render dynamic, interactive geospatial maps directly within Jupyter notebooks and standalone HTML exports. Folium powers the India-wide transit agency overview map and stop density heatmaps via `folium.plugins.HeatMap`.
* **Pathlib (`pathlib.Path`):** Part of the Python standard library; provides an object-oriented, cross-platform interface for navigating directory paths, managing raw files, and constructing file URI links across Windows, Linux, and macOS environments.

## 8.6 Publication Visualization: Matplotlib and Seaborn

* **Matplotlib (`matplotlib >= 3.9.0`):** The foundational 2D graphics engine. Matplotlib was configured with custom publication typography, custom color palettes, and high resolution (300 DPI) to render faceted subplots, bivariate scatters, and multi-metric elbow curves.
* **Seaborn (`seaborn >= 0.13.0`):** Provides high-level statistical visualization interfaces, rendering correlation heatmaps with annotated coefficients, empirical boxplots showing IQR distributions, and categorical bar charts.

## 8.7 Model Persistence and Pipeline Serialization: Joblib

Joblib (`joblib >= 1.4.0`) provides optimized serialization and deserialization for scientific Python objects containing large NumPy arrays. In this research, Joblib persists fitted `RobustScaler` transformers, `OneHotEncoder` objects, K-Means estimators, DBSCAN models, and trained Random Forest/XGBoost classifiers, guaranteeing exact numerical reproducibility across restarts and independent script execution.

## 8.8 Comprehensive Library Reference Table with Verified Code Listings

Table 23 catalogs every library utilized across the project notebooks, documenting specific classes, pipeline applications, and verified code snippets extracted directly from the executed notebooks.

### Table 23: Comprehensive Open-Source Python Libraries, Core Classes, and Pipeline Applications

| Library | Version | Core Classes / Functions Utilized | Pipeline Application Stage | Verified Notebook Code Snippet |
|---|---|---|---|---|
| **`pandas`** | 2.2.3 | `read_csv`, `merge`, `groupby`, `nunique`, `diff`, `crosstab` | Data collection, relational audits, feature engineering, and profiling. | ```python\ntrip_counts = df_trips.groupby('route_id')['trip_id'].nunique()\n``` |
| **`numpy`** | 2.2.3 | `log1p`, `linalg.norm`, `percentile`, `sort`, `where`, `sin`, `cos` | Haversine distance, log transformations, Euclidean distance, and IQR fences. | ```python\nX_train['trip_count_log1p'] = np.log1p(X_train['trip_count'])\n``` |
| **`scikit-learn`** | 1.6.1 | `RobustScaler` | Robust continuous feature normalization using training medians and IQRs. | ```python\nscaler = RobustScaler()\nX_train_scaled = scaler.fit_transform(X_train_num)\n``` |
| | | `OneHotEncoder` | Orthogonal binary encoding for nominal diurnal operational periods. | ```python\nohe = OneHotEncoder(sparse_output=False)\nX_period = ohe.fit_transform(df[['dominant_period']])\n``` |
| | | `train_test_split` | Stratified 80:20 train-validation partitioning preserving city balance. | ```python\ntrain_df, val_df = train_test_split(df, test_size=0.2, stratify=df['city'], random_state=42)\n``` |
| | | `KMeans` | Unsupervised geometric partitioning across $K \in [2, 10]$ on training matrix. | ```python\nkm = KMeans(n_clusters=5, n_init=10, random_state=42)\nkm.fit(X_train)\n``` |
| | | `DBSCAN` | Density-based clustering and specialized noise route identification. | ```python\ndb = DBSCAN(eps=1.0, min_samples=10)\nlabels = db.fit_predict(X_all)\n``` |
| | | `NearestNeighbors` | $k$-NN distance computation for identifying knee inflection in DBSCAN. | ```python\nknn = NearestNeighbors(n_neighbors=10)\ndists, _ = knn.fit(X_all).kneighbors(X_all)\n``` |
| | | `PCA` | 2-component principal component analysis for 2D macroscopic projection. | ```python\npca = PCA(n_components=2, random_state=42)\nX_pca = pca.fit_transform(X_all)\n``` |
| | | `RandomForestClassifier` | Supervised bagged tree classification of operational service tiers. | ```python\nrf = RandomForestClassifier(n_estimators=200, max_depth=10, random_state=42)\nrf.fit(X_train_clean, y_train)\n``` |
| | | `silhouette_score`, `davies_bouldin_score` | Quantitative cluster cohesion and separation validation metrics. | ```python\nsil = silhouette_score(X_val, val_preds, random_state=42)\n``` |
| **`xgboost`** | 3.4.1 | `XGBClassifier` | Regularized gradient boosted decision trees for service tier classification. | ```python\nxgb_model = xgb.XGBClassifier(n_estimators=100, max_depth=6, learning_rate=0.1, random_state=42)\n``` |
| **`matplotlib`** | 3.10.0 | `pyplot`, `figure`, `subplots`, `scatter`, `plot`, `bar` | Rendering publication-quality statistical charts, subplots, and curves. | ```python\nfig, ax = plt.subplots(figsize=(10, 6), dpi=300)\nax.plot(k_range, inertias, marker='o')\n``` |
| **`seaborn`** | 0.13.2 | `heatmap`, `boxplot`, `histplot`, `barplot` | Statistical correlation heatmaps and unscaled cluster boxplots. | ```python\nsns.heatmap(corr_matrix, annot=True, cmap='coolwarm', fmt='.2f')\n``` |
| **`folium`** | 0.19.4 | `Map`, `CircleMarker`, `PolyLine`, `HeatMap` | Geospatial mapping of stop locations, trajectories, and network density. | ```python\nm = folium.Map(location=[18.52, 73.85], zoom_start=12)\nHeatMap(stop_coords).add_to(m)\n``` |
| **`joblib`** | 1.4.2 | `dump`, `load` | High-performance serialization of models, transformers, and scalers. | ```python\njoblib.dump(km_model, 'models/kmeans_model.joblib')\n``` |
| **`pathlib`** | StdLib | `Path` | Object-oriented, platform-independent filesystem directory management. | ```python\nfrom pathlib import Path\nDATA_DIR = Path('RAW DATASET') / 'GTFS BENGALURU'\n``` |
