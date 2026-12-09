
import os
import pandas as pd

csv_path = r"E:\Infosys\module2_feature_engineering\outputs\all_cities_route_features_with_length_and_headway.csv"

print("Checking complete dataset...")

try:
    df = pd.read_csv(csv_path, low_memory=False)

    print("\nComplete dataset loaded successfully!")
    print("Dataset shape:", df.shape)
    print("Total records:", len(df))
    print("Total features:", len(df.columns))
    print("Cities:", df["city"].nunique())
    print("\nCity-wise records:")
    print(df["city"].value_counts())

except Exception as e:
    print("Error loading complete dataset:", e)
