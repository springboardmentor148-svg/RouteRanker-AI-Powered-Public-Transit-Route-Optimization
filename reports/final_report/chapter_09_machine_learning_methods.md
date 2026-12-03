# Chapter 9: Machine Learning Methods

## 9.1 Unsupervised Clustering Foundations in Public Transit Analysis

In public transit network analysis, there are no universal, pre-labeled operational categories. While transit authorities categorize routes administratively (e.g. "Trunk", "Feeder", "Circulator", "Express"), these designations are defined locally and inconsistently across municipal borders. A route designated as an "Express" in Mumbai may operate with higher vehicle frequency than a standard "Trunk" route in a smaller tier-2 city.

Unsupervised machine learning provides an objective, data-driven methodology to discover latent operational structures directly from multidimensional feature distributions. By evaluating routes based on geometric proximity or density connectivity in a 12-dimensional normalized feature space, clustering algorithms group transit lines that share fundamental scheduling and spatial behaviors, independent of administrative labels.

In this research, two complementary clustering paradigms are implemented and compared:
1. **Geometric Partitioning (K-Means):** Partitions the network into $K$ convex, spherical clusters by minimizing within-cluster variance.
2. **Density-Based Reachability (DBSCAN):** Discovers arbitrarily shaped clusters separated by regions of low density and explicitly isolates atypical outlier routes as noise.

## 9.2 K-Means Partitioning: Mathematical Formulation and Convergence Mechanics

K-Means is a centroid-based clustering algorithm that partitions an unlabelled dataset $X = \{x_1, x_2, \dots, x_N\} \subset \mathbb{R}^D$ into $K$ non-overlapping clusters $C = \{C_1, C_2, \dots, C_K\}$.

### Optimization Objective (Inertia)
The algorithm seeks to minimize the Within-Cluster Sum of Squares (WCSS), commonly termed **Inertia** ($J$):

$$J(C, \mu) = \sum_{k=1}^{K} \sum_{x_i \in C_k} \|x_i - \mu_k\|^2 = \sum_{k=1}^{K} \sum_{x_i \in C_k} \sum_{j=1}^{D} (x_{ij} - \mu_{kj})^2$$

Where:
* $N = 7,386$ (the number of routes in the training partition).
* $D = 12$ (the dimensionality of the normalized feature matrix).
* $C_k$ is the set of routes assigned to cluster $k$.
* $\mu_k \in \mathbb{R}^D$ is the geometric centroid (mean vector) of cluster $k$:

$$\mu_k = \frac{1}{|C_k|} \sum_{x_i \in C_k} x_i$$

### Algorithmic Execution Steps (Lloyd’s Algorithm)
1. **Initialization:** Initialize $K$ cluster centroids $\{\mu_1, \mu_2, \dots, \mu_K\}$ using the `k-means++` seeding algorithm.
2. **Assignment Step:** Assign each route $x_i$ to its nearest centroid according to Euclidean distance:

   $$c(i) = \arg\min_{k \in \{1, \dots, K\}} \|x_i - \mu_k\|^2$$

3. **Update Step:** Recompute the centroid of each cluster as the arithmetic mean of all routes assigned to it in Step 2:

   $$\mu_k^{(t+1)} = \frac{1}{|C_k^{(t)}|} \sum_{x_i \in C_k^{(t)}} x_i$$

4. **Convergence Check:** Repeat Steps 2 and 3 until centroid positions stabilize ($\|\mu_k^{(t+1)} - \mu_k^{(t)}\| < \text{tol}$) or the maximum iteration limit (`max_iter=300`) is reached.

### Initialization via `k-means++` and Multi-Start Seeding
Standard random initialization is susceptible to suboptimal local minima. To ensure stable convergence, initialization was executed using `k-means++`:
1. The first centroid $\mu_1$ is selected uniformly at random from $X$.
2. Each subsequent centroid $\mu_k$ is chosen from the remaining points with probability proportional to the squared Euclidean distance to the nearest existing centroid:

   $$P(x_i) = \frac{D(x_i)^2}{\sum_{m=1}^{N} D(x_m)^2}$$

   Where $D(x_i) = \min_{j < k} \|x_i - \mu_j\|$.

Furthermore, multi-start seeding (`n_init=10`) was enforced, executing Lloyd’s algorithm from 10 independent initializations and retaining the run that minimizes total inertia $J$.

## 9.3 Density-Based Spatial Clustering of Applications with Noise (DBSCAN)

While K-Means assumes convex, spherical clusters and forces every point into a cluster, Density-Based Spatial Clustering of Applications with Noise (DBSCAN) discovers clusters of arbitrary geometry and explicitly isolates peripheral or non-conformist routes as noise points.

### Fundamental Parameters
DBSCAN requires two user-defined parameters:
1. **$\epsilon$ (Neighborhood Radius):** The maximum Euclidean distance defining the neighborhood surrounding a point.
2. **$\text{MinPts}$ (`min_samples`):** The minimum number of points required within the $\epsilon$-neighborhood for a point to be designated as a core point.

### Point Classification Rules
For any point $p \in X$, its $\epsilon$-neighborhood is defined as:

$$N_\epsilon(p) = \{ q \in X \mid \|p - q\| \le \epsilon \}$$

Each point is categorized into one of three structural types:
* **Core Point:** Point $p$ is a core point if its neighborhood contains at least $\text{MinPts}$ points:

  $$|N_\epsilon(p)| \ge \text{MinPts}$$

* **Border Point:** Point $p$ is a border point if it is not a core point ($|N_\epsilon(p)| < \text{MinPts}$), but falls within the $\epsilon$-neighborhood of at least one core point $q$ ($p \in N_\epsilon(q)$).
* **Noise Point:** Point $p$ is an outlier/noise point if it is neither a core point nor a border point. Noise points are assigned cluster label `-1`.

### Density-Reachability and Cluster Formation
* **Direct Density-Reachability:** Point $p$ is directly density-reachable from point $q$ if $q$ is a core point and $p \in N_\epsilon(q)$.
* **Density-Reachability:** Point $p$ is density-reachable from $q$ if there exists a sequence of core points $p_1, p_2, \dots, p_m$ where $p_1 = q, p_m = p$, and each $p_{i+1}$ is directly density-reachable from $p_i$.
* **Density-Connectivity:** Points $p$ and $q$ are density-connected if there exists an intermediate point $o$ such that both $p$ and $q$ are density-reachable from $o$.
* **Cluster Definition:** A DBSCAN cluster $C$ is a non-empty subset satisfying:
  1. *Maximal Density Reachability:* $\forall p, q$: if $p \in C$ and $q$ is density-reachable from $p$, then $q \in C$.
  2. *Density Connectivity:* $\forall p, q \in C$: $p$ is density-connected to $q$.

### Nearest-Neighbor ($k$-Distance) Diagnostic for $\epsilon$
To avoid arbitrary parameter selection, candidate values for $\epsilon$ were identified using a sorted $k$-distance diagnostic plot:
1. For each point $x_i \in X$, calculate the Euclidean distance to its $k$-th nearest neighbor, where $k = \text{MinPts}$.
2. Sort all $k$-distances in ascending order.
3. Plot the sorted distance curve: the optimal neighborhood radius $\epsilon$ corresponds to the "knee" or sharp upward bend in the curve, representing the boundary where core neighborhood densities transition into sparse noise regions.

## 9.4 Dimensionality Reduction for High-Dimensional Visualization: PCA

The normalized feature matrix $X \in \mathbb{R}^{N \times 12}$ resides in a 12-dimensional space that cannot be directly inspected visually. Principal Component Analysis (PCA) was implemented to project the multi-dimensional clusters into two dimensions for macroscopic visualization.

PCA identifies an orthogonal coordinate system that maximizes data variance:
1. Compute the sample covariance matrix $\Sigma \in \mathbb{R}^{D \times D}$:

   $$\Sigma = \frac{1}{N-1} X^T X$$

2. Perform eigendecomposition of $\Sigma$:

   $$\Sigma v_j = \lambda_j v_j$$

   Where $\lambda_1 \ge \lambda_2 \ge \dots \ge \lambda_D \ge 0$ are the eigenvalues, and $v_j$ are the corresponding orthonormal eigenvectors (principal loadings).
3. The proportion of total variance explained by the $j$-th principal component is given by:

   $$\text{Explained Variance Ratio}(j) = \frac{\lambda_j}{\sum_{m=1}^{D} \lambda_m}$$

4. Transform the feature matrix into 2D projection space:

   $$Z_{2D} = X W_2$$

   Where $W_2 = [v_1, v_2] \in \mathbb{R}^{12 \times 2}$ contains the first two eigenvectors.

*Critical Projection Caveat:* PCA is a linear projection of a 12-dimensional manifold into 2D space. Apparent visual overlap between clusters in a 2D PCA scatter plot does **not** prove that clusters overlap in full 12-dimensional space. Points that appear adjacent in 2D may be widely separated along orthogonal components 3 through 12.

## 9.5 Quantitative Evaluation Metrics

Cluster quality and structural separation were validated using four established quantitative metrics:

### 1. Silhouette Score ($S$)
The Silhouette Score measures how tightly grouped a route is within its assigned cluster relative to the nearest neighboring cluster. For each route $i$:
* Compute $a(i)$, the mean Euclidean distance between route $i$ and all other routes in its assigned cluster $C_{c(i)}$:

  $$a(i) = \frac{1}{|C_{c(i)}| - 1} \sum_{j \in C_{c(i)}, j \ne i} \|x_i - x_j\|$$

* Compute $b(i)$, the minimum mean Euclidean distance from route $i$ to all points in any other cluster:

  $$b(i) = \min_{k \ne c(i)} \left\{ \frac{1}{|C_k|} \sum_{j \in C_k} \|x_i - x_j\| \right\}$$

* The silhouette coefficient for route $i$ is:

  $$s(i) = \frac{b(i) - a(i)}{\max(a(i), b(i))}$$

  Where $s(i) \in [-1, +1]$. A value near $+1$ indicates excellent cohesion and separation; a value near $0$ indicates a boundary point; a negative value indicates misassignment.
* The global silhouette score is the average over all routes:

  $$S = \frac{1}{N} \sum_{i=1}^{N} s(i)$$

### 2. Davies-Bouldin Index ($DB$)
The Davies-Bouldin Index measures the average similarity between each cluster and its most similar counterpart:
* Compute cluster dispersion $S_k$, the average distance between points in cluster $C_k$ and their centroid $\mu_k$:

  $$S_k = \frac{1}{|C_k|} \sum_{x_i \in C_k} \|x_i - \mu_k\|$$

* Compute centroid distance $M_{kl} = \|\mu_k - \mu_l\|$.
* Define cluster similarity $R_{kl}$:

  $$R_{kl} = \frac{S_k + S_l}{M_{kl}}$$

* The Davies-Bouldin index is:

  $$DB = \frac{1}{K} \sum_{k=1}^{K} \max_{l \ne k} \{ R_{kl} \}$$

  Where $DB \ge 0$. **Lower values indicate superior clustering** (compact clusters with wide inter-centroid separation).

### 3. Adjusted Rand Index ($ARI$)
The Adjusted Rand Index evaluates the agreement between two independent partitionings $U$ and $V$ (e.g. K-Means vs. DBSCAN labels), adjusted for chance:

$$ARI = \frac{\sum_{ij} \binom{n_{ij}}{2} - \left[ \sum_i \binom{a_i}{2} \sum_j \binom{b_j}{2} \right] / \binom{N}{2}}{\frac{1}{2} \left[ \sum_i \binom{a_i}{2} + \sum_j \binom{b_j}{2} \right] - \left[ \sum_i \binom{a_i}{2} \sum_j \binom{b_j}{2} \right] / \binom{N}{2}}$$

Where $n_{ij} = |U_i \cap V_j|$, $a_i = \sum_j n_{ij}$, and $b_j = \sum_i n_{ij}$. $ARI \in [-1, +1]$, where $1.0$ indicates perfect agreement and $0.0$ indicates random chance.

### 4. Adjusted Mutual Information ($AMI$)
Adjusted Mutual Information evaluates the shared information between two clusterings based on Shannon entropy, normalized and corrected for chance agreement:

$$AMI(U, V) = \frac{MI(U, V) - \mathbb{E}[MI(U, V)]}{\frac{1}{2}(H(U) + H(V)) - \mathbb{E}[MI(U, V)]}$$

Where $H(U)$ is entropy and $MI(U, V)$ is mutual information.

## 9.6 Supervised Classification Algorithms: Random Forest and XGBoost

To evaluate whether a route's operational frequency tier can be predicted from its spatial geometry, temporal span, and diurnal peaking when total trip count is strictly withheld, two ensemble classification algorithms were implemented:

### Random Forest Classifier
Random Forest is a bootstrap-aggregated (bagged) ensemble of $B$ independent decision trees $\{T_1, T_2, \dots, T_B\}$:
1. **Bootstrap Resampling:** For each tree $b \in \{1, \dots, B\}$, draw a bootstrap sample $\mathcal{D}_b$ of size $N$ with replacement from the training set.
2. **Random Subspace Selection:** At each decision node, randomly select a subset of $m \approx \sqrt{D}$ features to consider for splitting, de-correlating individual trees.
3. **Recursive Splitting:** Split nodes by maximizing Gini impurity reduction:

   $$\Delta I_G = I_G(parent) - \left( \frac{N_L}{N} I_G(L) + \frac{N_R}{N} I_G(R) \right)$$

   Where $I_G(p) = 1 - \sum_{c=1}^{C} p_c^2$.
4. **Majority Voting:** Final class predictions are aggregated across all $B=200$ trees:

   $$\hat{y}(x) = \arg\max_{c \in \{0, 1, 2\}} \sum_{b=1}^{B} \mathbb{I}(T_b(x) = c)$$

### Extreme Gradient Boosting (XGBoost)
Unlike Random Forest (which trains trees independently), XGBoost builds trees sequentially in an additive manner. Each new tree $f_t(x)$ is fitted to correct the residual errors of the existing ensemble:

$$\hat{y}_i^{(t)} = \hat{y}_i^{(t-1)} + \eta f_t(x_i)$$

Where $\eta \in (0, 1]$ is the learning rate (shrinkage factor, set to $0.10$).

The regularized objective function minimized at step $t$ is:

$$\mathcal{L}^{(t)} = \sum_{i=1}^{N} l(y_i, \hat{y}_i^{(t-1)} + f_t(x_i)) + \Omega(f_t)$$

Where $l$ is multi-class cross-entropy loss, and $\Omega(f_t)$ penalizes model complexity:

$$\Omega(f_t) = \gamma T + \frac{1}{2} \lambda \sum_{j=1}^{T} w_j^2$$

Where $T$ is the number of terminal leaves, $w_j$ are leaf weights, $\gamma$ is the minimum loss reduction required to split, and $\lambda$ is an $L_2$ regularization penalty. Using a second-order Taylor expansion, XGBoost calculates optimal leaf weights using exact first-order gradients ($g_i$) and second-order Hessians ($h_i$):

$$w_j^* = -\frac{\sum_{i \in I_j} g_i}{\sum_{i \in I_j} h_i + \lambda}$$

## 9.7 Classification Performance Metrics

Classifier performance was evaluated across the test partition ($N=1,847$) using four standard multi-class metrics:

* **Accuracy:** Overall proportion of correctly predicted routes:

  $$\text{Accuracy} = \frac{\sum_{c=1}^{C} TP_c}{N_{\text{test}}}$$

* **Precision (Class $c$):** Exactness of positive predictions:

  $$\text{Precision}_c = \frac{TP_c}{TP_c + FP_c}$$

* **Recall (Class $c$):** Sensitivity or coverage of actual instances:

  $$\text{Recall}_c = \frac{TP_c}{TP_c + FN_c}$$

* **$F_1$-Score (Class $c$):** Harmonic mean of Precision and Recall:

  $$F_{1, c} = 2 \times \frac{\text{Precision}_c \times \text{Recall}_c}{\text{Precision}_c + \text{Recall}_c}$$

* **Macro-Averaged Metrics:** The unweighted arithmetic mean across all $C=3$ classes, ensuring that smaller service tiers receive equal evaluative weight:

  $$\text{Macro } F_1 = \frac{1}{C} \sum_{c=1}^{C} F_{1, c}$$
