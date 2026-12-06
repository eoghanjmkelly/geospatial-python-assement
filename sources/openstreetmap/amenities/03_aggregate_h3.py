"""Count selected amenity objects and measure distances to their mapped representative points."""

from pathlib import Path

import geopandas as gpd
import pandas as pd


folder = Path("sources/openstreetmap/amenities")
points = gpd.read_file(folder / "amenities_checked.gpkg").to_crs(27700)
grid = gpd.read_file("Study_Area/rushcliffe_hex/rushcliffe_h3.gpkg").to_crs(27700)
boundary = gpd.read_file("Study_Area/rushcliffe_hex/api_call_boundary.geojson").to_crs(27700)
assert points.osm_id.is_unique and grid.h3_id.is_unique
points["category"] = points.amenity.where(points.amenity.isin(["school", "doctors", "hospital"]), points.shop)
assert points.category.isin(["school", "doctors", "hospital", "supermarket"]).all()
joined = gpd.sjoin(points[["osm_id", "category", "geometry"]], grid[["h3_id", "geometry"]], how="left", predicate="intersects")
assert joined.h3_id.notna().all()
ties = joined.loc[joined.osm_id.duplicated(keep=False), ["osm_id", "h3_id"]]
ties.to_csv(folder / "boundary_assignments.csv", index=False)
lookup = joined.sort_values("h3_id").drop_duplicates("osm_id")[["osm_id", "category", "h3_id"]]
assert len(lookup) == len(points)
lookup.to_csv(folder / "point_h3_lookup.csv", index=False)
features = grid[["h3_id"]].copy()
centres = gpd.GeoDataFrame(grid[["h3_id"]], geometry=grid.geometry.centroid, crs=27700)
edge_distance = centres.distance(boundary.geometry.iloc[0].boundary)
for category in ["school", "doctors", "hospital", "supermarket"]:
    locations = points.loc[points.category.eq(category)]
    counts = lookup.loc[lookup.category.eq(category)].groupby("h3_id").size()
    features[f"{category}_osm_object_count"] = features.h3_id.map(counts).fillna(0).astype(int)
    assert features[f"{category}_osm_object_count"].sum() == len(locations)
    if locations.empty:
        features[f"distance_to_{category}_m"] = float("nan")  # No measured distance, not zero.
        features[f"{category}_distance_edge_limited"] = True
        print(f"No mapped {category} objects: distances left missing.")
        continue
    nearest = gpd.sjoin_nearest(centres, locations[["geometry"]], how="left", distance_col="distance_m")
    distance = features.h3_id.map(nearest.groupby("h3_id").distance_m.min())
    assert distance.notna().all() and distance.ge(0).all()
    features[f"distance_to_{category}_m"] = distance
    features[f"{category}_distance_edge_limited"] = distance > edge_distance
features.to_csv(folder / "h3_features.csv", index=False)
saved = pd.read_csv(folder / "h3_features.csv")
assert saved.h3_id.tolist() == grid.h3_id.tolist()
print(f"Saved {len(saved):,} H3 rows; object counts {lookup.category.value_counts().to_dict()}; {len(ties)} boundary-tie rows.")
print("Counts are OSM objects, not confirmed establishments; polygon objects use bbox centres, not entrances.")
