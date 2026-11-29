import pandas as pd
from pathlib import Path

route_profile = pd.read_csv(
	"data/processed/module2/all_cities_route_profile.csv"
)

clusters = pd.read_csv(
	"data/processed/module5/module5_route_features_with_clusters.csv"
)

features = [
	"trip_count",
	"distinct_stop_count",
	"average_stops_per_trip"
]

valid_mask = route_profile[features].notna().all(axis=1)
filtered_routes = route_profile.loc[valid_mask].reset_index(drop=True)

assert len(filtered_routes) == len(clusters), (
	f"Row mismatch: {len(filtered_routes)} routes vs "
	f"{len(clusters)} cluster rows"
)

route_cluster_details = filtered_routes[
	[
		"city",
		"route_id",
		"route_short_name",
		"route_long_name",
		"trip_count",
		"distinct_stop_count",
		"average_stops_per_trip"
	]
].copy()

route_cluster_details["kmeans_cluster"] = clusters["kmeans_cluster"].values
route_cluster_details["dbscan_cluster"] = clusters["dbscan_cluster"].values

output_path = Path("data/processed/module5/module5_route_cluster_details.csv")
route_cluster_details.to_csv(output_path, index=False)

print("Created file:", output_path.resolve())
print("Shape:", route_cluster_details.shape)
print(route_cluster_details.head().to_string(index=False))
