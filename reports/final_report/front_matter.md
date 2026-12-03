# RouteRanker: Data Visualization and Analysis of Public Transit Route Data

## A Multi-City Empirical Study Across Eight Indian Bus Transit Networks

---

### Research Report

**Author:**  
[Author Name Placeholder]  
Department of Computer Science & Engineering / Data Science  
[Institution Name Placeholder]  

**Faculty Mentor / Project Advisor:**  
[Project Advisor / Mentor Name Placeholder]  
[Institution / Department Placeholder]  

**Submission Date:**  
November 2026  

---

## Abstract

Urban bus transit systems in rapidly growing metropolitan regions face immense structural complexity characterized by sprawling suburban expansions, high-frequency core spines, and irregular peri-urban feeder networks. This study presents a comprehensive, data-driven investigation into public bus transit networks across eight major Indian cities: Ahmedabad, Bengaluru, Davangere, Delhi, Hubballi-Dharwad, Mumbai, Pune, and Rajkot. Utilizing published General Transit Feed Specification (GTFS) timetable feeds comprising 9,915 cataloged routes, 244,169 scheduled daily trips, 37,649 physical stops, and over 7.82 million stop arrival and departure records, this research establishes an end-to-end analytical framework encompassing data extraction, relational quality verification, multi-dimensional feature engineering, exploratory spatial and temporal visualization, robust preprocessing, and machine learning.

Through systematic feature engineering, 12 orthogonal dimensions were formulated to characterize route operational scale, spatial trajectory length, diurnal peaking intensity, and operating longevity. Exploratory data analysis revealed universal bimodal temporal peaking across Indian cities (morning rush peaking at 08:00 with 17,289 scheduled trips and evening return peaking at 17:00 with 14,411 scheduled trips), while spatial overlap screening identified 8,241 candidate route pairs sharing 70% or more physical stops. Unsupervised geometric partitioning via K-Means ($K=5$) uncovered a universal transit backbone where standard all-day regular lines represent approximately 55% of all routes across every metropolitan system, alongside four specialized operational archetypes. Density-based clustering via DBSCAN ($\epsilon=1.0, \text{MinPts}=10$) identified 16 dense clusters and isolated 478 routes (5.18%) as operational noise. Root-cause investigation proved that 98.3% of these noise routes represent valid, specialized transit services—including midnight airport connectors, 24/7 heavy industrial corridors, and depot pull-outs—rather than data errors. Leakage-free supervised classification using Random Forest (76.45% accuracy) and XGBoost (77.10% accuracy) confirmed that planned service tiers can be reliably predicted from physical geometry and operating span without relying on raw trip volume. This empirical study provides a reproducible methodological foundation for transit network diagnostics and establishes quantitative candidates for operational timetable review.

**Keywords:** Public Transit Analytics, GTFS, Route Profiling, Data Visualization, K-Means Clustering, DBSCAN, Outlier Analysis, Supervised Learning, Indian Urban Mobility.

---

## Table of Contents

- **Front Matter**
  - Abstract
  - Table of Contents
  - List of Figures
  - List of Tables
  - List of Abbreviations
- **Chapter 1: Introduction**
  - 1.1 Background on Urban Bus Transit in Indian Cities
  - 1.2 The Challenge of Understanding Complex Route Networks
  - 1.3 Aim and Specific Objectives of the Study
  - 1.4 Scope and Methodological Boundaries
  - 1.5 Organization of the Report
- **Chapter 2: Data and Methodology Overview**
  - 2.1 End-to-End Analytical Pipeline Architecture
  - 2.2 Conceptual Pipeline Workflow
  - 2.3 Methodological Progression and Tooling Ecosystem
- **Chapter 3: Data Collection**
  - 3.1 The General Transit Feed Specification (GTFS) Standard
  - 3.2 Relational Structure of GTFS Files
  - 3.3 Data Provenance and Collection Protocol Across Eight Cities
  - 3.4 City-Wise Folder Organization and File Taxonomy
  - 3.5 Cross-City Dataset Inventory: File Availability and Record Volumes
  - 3.6 Structural and Syntactic Heterogeneity Across City Feeds
- **Chapter 4: Data Understanding and Quality Inspection**
  - 4.1 Deep Schema Inspection of Core GTFS Files
  - 4.2 Audit of Data Types, Null Values, and Duplicate Records
  - 4.3 Verification of Relational Foreign Key Integrity
  - 4.4 Temporal Integrity and Treatment of Overnight Timetables ($\ge 24:00:00$)
  - 4.5 Spatial Coordinate Audit and Geographic Boundary Validation
  4.6 Identification of Unscheduled Catalog Routes
  - 4.7 Consolidated Quality Audit Findings and Mitigation Strategies
- **Chapter 5: Feature Engineering**
  - 5.1 Operational Rationale for Multi-Dimensional Route Profiling
  - 5.2 Temporal Parsing and Cumulative Second Representations
  - 5.3 Operational Time Periods and Diurnal Allocation Rules
  - 5.4 Calendar Analysis: Scheduled Weekday vs. Weekend Service
  - 5.5 Service Intensity: Distinct Scheduled Trip Counts vs. Row Counts
  - 5.6 Accessibility: Distinct Physical Stop Counts
  - 5.7 Service Frequency and Headway Calculation Mechanics
  - 5.8 Spatial Trajectory Estimation: Shape Geometry vs. Stop Haversine
  - 5.9 Derivation of Diurnal Proportions and Operating Longevity
  - 5.10 Worked Numerical Example: Feature Derivation for Route `ahmedabad_AMC_1790`
  - 5.11 Comprehensive Master Feature Dictionary
- **Chapter 6: Exploratory Data Analysis and Visualization**
  - 6.1 Univariate Distribution Analysis of Core Route Attributes
  - 6.2 Diurnal Temporal Service Curves and Peaking Characteristics
  - 6.3 Operational Time Period Shares Across Metropolitan Networks
  - 6.4 Route-Level Comparative Profiling and Frequency Tier Stratification
  - 6.5 Geographical Stop Distribution and Spatial Network Density
  - 6.6 Stop Sharing and Potential Route Overlap Screening (Jaccard Index)
  - 6.7 Multivariate Correlation Analysis (Spearman vs. Pearson Formulations)
  - 6.8 Data Quality Anomaly Detection and Root-Cause Outlier Audit
  - 6.9 Empirical Answers to Core Transit Network Research Questions
- **Chapter 7: Data Preprocessing**
  - 7.1 Schema Harmonization and Isolation of Unserved Catalog Routes
  - 7.2 Investigation and Treatment of Missing Data
  - 7.3 Outlier Mitigation: Capping Trajectory Length Spikes
  - 7.4 Distributional Normalization via Logarithmic Transformation ($\ln(1+x)$)
  - 7.5 Categorical Encoding: Nominal Diurnal Period Indicators
  - 7.6 Robust Feature Scaling via Median and Interquartile Range
  - 7.7 Feature Selection: Multicollinearity Screening and Redundancy Elimination
  - 7.8 Stratified Train-Validation Splitting and Data Leakage Prevention
  - 7.9 Serialization of Preprocessing Transformers and Pipeline Objects
  - 7.10 Preprocessing Impact: Before-and-After Comparative Analysis
- **Chapter 8: Python Libraries and Their Practical Use Cases**
  - 8.1 Role of Open-Source Python in Transit Data Science
  - 8.2 Core Data Wrangling and Mathematics: Pandas and NumPy
  - 8.3 Machine Learning and Transformation: Scikit-Learn
  - 8.4 High-Performance Gradient Tree Boosting: XGBoost
  - 8.5 Spatial Geometry and Geospatial Mapping: Folium and GeoPandas
  - 8.6 Publication Visualization: Matplotlib and Seaborn
  - 8.7 Model Persistence and Pipeline Serialization: Joblib
  - 8.8 Comprehensive Library Reference Table with Verified Code Listings
- **Chapter 9: Machine Learning Methods**
  - 9.1 Unsupervised Clustering Foundations in Public Transit Analysis
  - 9.2 K-Means Partitioning: Mathematical Formulation and Convergence Mechanics
  - 9.3 Density-Based Spatial Clustering of Applications with Noise (DBSCAN)
  - 9.4 Dimensionality Reduction for High-Dimensional Visualization: PCA
  - 9.5 Quantitative Evaluation Metrics: Silhouette, Davies-Bouldin, and ARI
  - 9.6 Supervised Classification Algorithms: Random Forest and XGBoost
  - 9.7 Classification Performance Metrics: Accuracy, Precision, Recall, and Macro F1
- **Chapter 10: K-Means Results and Quantitative Calculations**
  - 10.1 Hyperparameter Evaluation Across $K \in [2, 10]$
  - 10.2 Mathematical Justification of Optimal Cluster Count ($K=5$)
  - 10.3 Worked Numerical Example: Real Route Distance and Centroid Assignment
  - 10.4 Worked Numerical Example: Silhouette Score Calculation for an Individual Point
  - 10.5 Out-of-Sample Structural Stability: Training vs. Validation Partitions
  - 10.6 Dimensionality Reduction: 2D Principal Component Projection
  - 10.7 Operational Characterization of the Five Transit Archetypes
  - 10.8 Cross-Tabulation Analysis: Municipal Agency Distribution Across Clusters
- **Chapter 11: DBSCAN Results and Noise Analysis**
  - 11.1 Nearest-Neighbor Distance Diagnostics ($k$-Distance Knee Identification)
  - 11.2 Systematic Parameter Grid Sweep across 27 Configurations
  - 11.3 Analysis of Degenerate Parameter Regimes
  - 11.4 Selected Configuration ($\epsilon=1.0, \text{MinPts}=10$) and Core Density Properties
  - 11.5 Worked Numerical Example: Core Point Density Reachability Verification
  - 11.6 Taxonomic Root-Cause Audit of Identified Noise Routes
  - 11.7 Spatial and Feature Visualization of Density Components and Noise Outliers
- **Chapter 12: Comparative Evaluation of Clustering Paradigms**
  - 12.1 Geometric Partitioning vs. Density Reachability: Architectural Trade-Offs
  - 12.2 Quantitative Cluster Agreement and Cross-Tabulation Matrix
  - 12.3 Centroid Distance Diagnostics: Analyzing Noise Position in K-Means Space
  - 12.4 Methodological Strengths, Limitations, and Operational Applicability
- **Chapter 13: Supervised Classification Results**
  - 13.1 Operational Service-Level Target Formulation
  - 13.2 Complete Elimination of Target Leakage
  - 13.3 Hyperparameter Tuning and Cross-Validation Strategy
  - 13.4 Out-of-Sample Model Performance Comparison (Random Forest vs. XGBoost)
  - 13.5 Confusion Matrix Analysis Across Service Tiers
  - 13.6 Feature Importance Rankings: Identifying Drivers of Planned Frequency
- **Chapter 14: Discussion**
  - 14.1 Insights into Planned Urban Transit Topologies in India
  - 14.2 Translating Unsupervised Archetypes into Candidate Planning Insights
  - 14.3 Decision Support for Stop Consolidation and Schedule Coordination
  - 14.4 The Critical Gap: Supplemental Datasets Required for Operational Deployment
- **Chapter 15: Assumptions and Limitations**
  - 15.1 Scheduled Timetable Constraints: Absence of Passenger Demand Data
  - 15.2 Geographic and Institutional Sample Limitations (Eight Cities)
  - 15.3 Feed Heterogeneity, Shape Data Omissions, and Geometric Approximations
  - 15.4 Mathematical Sensitivity of Distance Metrics and Scaling Regimes
  - 15.5 Policy Perspective: Archetypes as Descriptive Baselines, Not Mandates
- **Chapter 16: Conclusion and Future Work**
  - 16.1 Summary of Methodological Contributions and Key Findings
  - 16.2 Strategic Recommendations for Transit Data Governance
  - 16.3 Directions for Future Transit Analytics and Machine Learning Research
- **References**
- **Appendices**
  - Appendix A: Complete Master Feature Dictionary
  - Appendix B: City-Wise Dataset Inventory and File Specification Table
  - Appendix C: Key Python Code Listings from Executed Notebooks
  - Appendix D: Full Hyperparameter Search Tables (K-Means and DBSCAN)
  - Appendix E: Additional Per-City Distribution Summaries and Profiles

---

## List of Figures

- **Figure 1**: RouteRanker End-to-End Transit Research Pipeline Architecture
- **Figure 2**: GTFS Relational Schema and Entity Interconnections Across Public Transit Feeds
- **Figure 3**: Geographic Distribution and Network Scale of the Eight Analyzed Indian Transit Systems
- **Figure 4**: Pune Metropolitan Transit Network (PMPML): Spatial Stop Density
- **Figure 5**: Pune Metropolitan Transit Network: Sample Route Trajectory Shapes from High-Resolution GTFS
- **Figure 6**: Distribution of Daily Scheduled Trip Counts Across All 9,233 Active Routes
- **Figure 7**: Distribution of Distinct Physical Stop Counts Across All 9,233 Active Routes
- **Figure 8**: Distribution of Estimated Route Lengths (km) Across All 9,233 Active Routes
- **Figure 9**: Distribution of Scheduled Trips by Departure Hour (24-Hour National Profile)
- **Figure 10**: Distribution of Operational Service Span (Hours/Day) Across All Routes
- **Figure 11**: Route Counts by Transit Network and Route Length Estimation Methodology
- **Figure 12**: Combined 24-Hour Scheduled Departure Profile Across All Eight Indian Cities
- **Figure 13**: City-Wise Faceted Hourly Departure Profiles Illustrating Diverse Scheduling Philosophies
- **Figure 14**: Proportion of Scheduled Trips Across Four Standardized Operational Time Periods by City
- **Figure 15**: Top Ten Public Transit Routes by Daily Scheduled Trips and Stop Counts in India
- **Figure 16**: Bivariate Scatter Plots: Scheduled Daily Trips vs. Route Length (km) and Stop Counts
- **Figure 17**: Conceptual Illustration of the Jaccard Stop Overlap Index for Corridor Screening
- **Figure 18**: Distribution of Jaccard Stop Similarity Across 8,241 Candidate Overlapping Route Pairs
- **Figure 19**: Classification Breakdown of 2,023 Low-Activity Candidate Routes by Operating Category
- **Figure 20**: Overall Spearman Rank Correlation Heatmap Across Core Transit Route Features
- **Figure 21**: Per-City Correlation Heatmaps Contrasting Structural Relationships Across Municipal Feeds
- **Figure 22**: Scatter Plots of the Strongest and Weakest Feature Pairs Highlighting Operational Mechanics
- **Figure 23**: Data Quality Outlier Detection: Standardized Boxplots Highlighting Extreme Values
- **Figure 24**: Conceptual Illustration: K-Means Geometric Centroid Partitioning in Feature Space
- **Figure 25**: Multi-Metric Evaluation Curves for K-Means Clustering Across $K = 2$ to $10$
- **Figure 26**: Two-Dimensional Principal Component Analysis (PCA) Projection of K-Means Clusters
- **Figure 27**: Centroid Standardized Feature Profile Deviations for the Five Discovered Service Archetypes
- **Figure 28**: Unscaled Feature Boxplots Across K-Means Clusters for Daily Trips, Span, and Length
- **Figure 29**: Route Length vs. Daily Scheduled Trips Scatter Plot Color-Coded by K-Means Service Archetype
- **Figure 30**: Municipal Agency Composition and Proportional Share Across the Five K-Means Clusters
- **Figure 31**: Conceptual Illustration: DBSCAN Density Reachability (Core, Border, and Noise Points)
- **Figure 32**: Sorted $k$-Distance Diagnostics ($k \in \{5, 10, 20\}$) for Identifying the Optimal Neighborhood Radius $\epsilon$
- **Figure 33**: DBSCAN Parameter Grid Sensitivity Curves: Cluster Counts and Noise Percentages vs. $\epsilon$
- **Figure 34**: Unscaled Feature Distributions Comparing DBSCAN Core/Border Routes Against Noise Points
- **Figure 35**: Two-Dimensional PCA Projection of DBSCAN Density Clusters with Noise Points Highlighted
- **Figure 36**: Comparative Diagnostics: K-Means Centroid Distance Distributions and Noise Route Proportions
- **Figure 37**: Supervised Service Level Classification: Confusion Matrices and Feature Importance Rankings

---

## List of Tables

- **Table 1**: Primary GTFS File Definitions and Functional Roles in Public Transit Data Modeling
- **Table 2**: Data Provenance, Public Repositories, and Download Timestamps Across the Eight Transit Systems
- **Table 3**: Cross-City GTFS Dataset Inventory: File Availability and Record Counts Across Core Files
- **Table 4**: Structural Column Heterogeneity and Optional File Availability Matrix Across Municipalities
- **Table 5**: Automated Data Quality Audit Findings Across All Eight Transit Networks
- **Table 6**: Inactive Catalog Routes Identified per Municipal Transit Agency
- **Table 7**: Distribution of Scheduled Departures at or Beyond 24:00:00 (Overnight Services)
- **Table 8**: Operational Time Period Boundaries and Diurnal Categorization Rules
- **Table 9**: Worked Numerical Example: Feature Engineering Profile for Route `ahmedabad_AMC_1790`
- **Table 10**: Complete Master Route Feature Dictionary (Schema Definition and Engineering Methods)
- **Table 11**: Parametric and Non-Parametric Summary Statistics for Core Continuous Transit Attributes
- **Table 12**: National 24-Hour Scheduled Trip Departure Distribution (Hourly Trip Counts and Percentages)
- **Table 13**: Operational Time Period Allocations and Proportional Trip Shares Across the Eight Cities
- **Table 14**: Top 10 Scheduled Routes in India Ranked by Daily Scheduled Trip Volume
- **Table 15**: Top 10 Scheduled Routes in India Ranked by Distinct Physical Stop Counts
- **Table 16**: Top Candidate Route Overlap Pairs Ranked by Jaccard Stop Similarity
- **Table 17**: Taxonomic Classification of 2,023 Low-Activity Candidate Routes
- **Table 18**: Overall Feature Correlation Matrix (Pearson $r$ vs. Spearman $\rho$)
- **Table 19**: Interquartile Range (IQR) Outlier Boundaries and Anomaly Prevalence Across Core Features
- **Table 20**: Preprocessing Feature Architecture: Inclusions, Exclusions, and Mathematical Rationale
- **Table 21**: RobustScaler Parameters (Median Center and Interquartile Range Scale) Fitted on Training Split
- **Table 22**: Stratified 80:20 Train-Validation Split Distribution Preserving Municipal Network Proportions
- **Table 23**: Comprehensive Open-Source Python Libraries, Core Classes, and Pipeline Applications
- **Table 24**: Quantitative K-Means Hyperparameter Comparison Across $K \in [2, 10]$
- **Table 25**: Worked Numerical Example: K-Means Euclidean Distance and Centroid Assignment for Route `delhi_36`
- **Table 26**: Worked Numerical Example: Individual Point Silhouette Score Calculation ($a(i), b(i), s(i)$)
- **Table 27**: Out-of-Sample Clustering Stability: Training Split vs. Validation Split Metrics
- **Table 28**: Empirical Unscaled Cluster Profiles (Mean and Median Values) for the Five Service Archetypes
- **Table 29**: Cross-Tabulation Matrix: Municipal Transit Agency Distribution Across K-Means Archetypes
- **Table 30**: DBSCAN Hyperparameter Grid Sweep Results Across 27 Combinations of $\epsilon$ and $\text{MinPts}$
- **Table 31**: Worked Numerical Example: Core Point Density Reachability Verification for Route `ahmedabad_AMC_1790`
- **Table 32**: Taxonomic Root-Cause Distribution of the 478 Identified DBSCAN Noise Routes
- **Table 33**: Multi-Dimensional Comparative Architecture Matrix: K-Means vs. DBSCAN
- **Table 34**: Contingency Cross-Tabulation Matrix: K-Means Clusters vs. DBSCAN Density Clusters & Noise
- **Table 35**: Distance to Assigned K-Means Centroid: Comparing Core Routes vs. DBSCAN Noise Points
- **Table 36**: Supervised Classification Performance Comparison on the Test Partition (Random Forest vs. XGBoost)
- **Table 37**: Feature Importance Rankings from Tuned Random Forest and XGBoost Models

---

## List of Abbreviations

- **AFC**: Automated Fare Collection
- **AMTS**: Ahmedabad Municipal Transport Service
- **APC**: Automated Passenger Counting
- **ARI**: Adjusted Rand Index
- **AMI**: Adjusted Mutual Information
- **AVL**: Automated Vehicle Location
- **BEST**: Brihanmumbai Electric Supply and Transport (Mumbai)
- **BMTC**: Bengaluru Metropolitan Transport Corporation
- **BRTS**: Bus Rapid Transit System
- **CSV**: Comma-Separated Values
- **CV**: Cross-Validation
- **DBSCAN**: Density-Based Spatial Clustering of Applications with Noise
- **DIMTS**: Delhi Integrated Multi-Modal Transit System
- **DTC**: Delhi Transport Corporation
- **EDA**: Exploratory Data Analysis
- **FK**: Foreign Key
- **GPS**: Global Positioning System
- **GTFS**: General Transit Feed Specification
- **HDBRT**: Hubballi-Dharwad Bus Rapid Transit
- **IQR**: Interquartile Range ($Q_3 - Q_1$)
- **KDMT**: Kalyan-Dombivli Municipal Transport (Mumbai Metropolitan Region)
- **KNN**: $k$-Nearest Neighbors
- **NCMC**: National Common Mobility Card
- **NWKRTC**: North Western Karnataka Road Transport Corporation
- **PCA**: Principal Component Analysis
- **PK**: Primary Key
- **PMPML**: Pune Mahanagar Parivahan Mahamandal Limited
- **Q1 / Q3**: First Quartile (25th Percentile) / Third Quartile (75th Percentile)
- **RF**: Random Forest
- **RMTS**: Rajkot Municipal Transport Service
- **TMT**: Thane Municipal Transport (Mumbai Metropolitan Region)
- **URI / URL**: Uniform Resource Identifier / Uniform Resource Locator
- **UTC**: Coordinated Universal Time
- **VIF**: Variance Inflation Factor
- **WCSS**: Within-Cluster Sum of Squares (Inertia)
- **XGBoost**: Extreme Gradient Boosting
