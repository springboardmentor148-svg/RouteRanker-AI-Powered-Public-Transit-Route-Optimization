
import pandas as pd
import os

base_path = r"E:\Infosys\module5_model_development\outputs"

files = [
    "kmeans_clustered_dataset.csv",
    "dbscan_clustered_dataset.csv",
    "kmeans_cluster_summary.csv",
    "kmeans_cluster_profile.csv",
    "kmeans_cluster_distribution.csv",
    "dbscan_cluster_distribution.csv",
    "clustering_model_comparison.csv"
]

for file in files:
    file_path = os.path.join(base_path, file)

    print("\n" + "=" * 60)
    print("FILE:", file)

    if os.path.exists(file_path):
        df = pd.read_csv(file_path, nrows=5)

        print("COLUMNS:", list(df.columns))
        print("\nFIRST 3 RECORDS:")
        print(df.head(3).to_string(index=False))
    else:
        print("FILE NOT FOUND")
