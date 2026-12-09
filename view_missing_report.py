
from pathlib import Path
import pandas as pd

report = Path(__file__).resolve().parent / "gtfs_missing_analysis"

details = pd.read_csv(report / "gtfs_missing_details.csv")

print("\nMISSING VALUES BY CITY, FILE AND COLUMN\n")
print(details.to_string(index=False))

print("\nMOST AFFECTED COLUMNS\n")
print(
    details.sort_values("Missing Values", ascending=False)
    .head(20)
    .to_string(index=False)
)
