"""Measure mapped eligible road lengths and straight-line centre-to-road distances.

Inputs: checked eligible road geometries and original full H3 cells.
Outputs: within-cell road length and existing straight-line centre-to-road distance,
both metres.
"""

from pathlib import Path

import geopandas as gpd
import pandas as pd


# 1. Load the shared inputs; run Python scripts from the repository root.
folder = Path("02_sources/openstreetmap/roads")
roads = gpd.read_file(folder / "roads_checked.gpkg").to_crs(27700)
grid = gpd.read_file("01_study_area/rushcliffe_hex/rushcliffe_h3.gpkg").to_crs(27700)
boundary = gpd.read_file("01_study_area/outputs/api_call_boundary.geojson").to_crs(27700)
# 2. Validate the original IDs and inputs before calculating measures.
assert roads.osm_id.is_unique and grid.h3_id.is_unique
assert roads.is_valid.all() and grid.is_valid.all()
assert roads.geometry.length.gt(0).all()
intersections = gpd.overlay(roads[["geometry"]], grid[["h3_id", "geometry"]],
                           how="intersection", keep_geom_type=True, make_valid=False)
# Union coincident line sections within a cell, avoiding duplicate mapped lengths.
lengths = intersections.dissolve(by="h3_id").geometry.length
features = grid[["h3_id"]].copy()
features["road_length_m"] = features.h3_id.map(lengths).fillna(0)
centres = gpd.GeoDataFrame(grid[["h3_id"]], geometry=grid.geometry.centroid, crs=27700)
nearest = gpd.sjoin_nearest(centres, roads[["geometry"]], how="left", distance_col="distance_m")
features["distance_to_road_m"] = features.h3_id.map(nearest.groupby("h3_id").distance_m.min())
# An outside road could be nearer where its possible distance is smaller than the measured one.
distance_to_edge = centres.distance(boundary.geometry.iloc[0].boundary)
features["road_distance_edge_limited"] = features.distance_to_road_m > distance_to_edge
assert features.road_length_m.ge(0).all() and features.distance_to_road_m.ge(0).all()
assert not features.isna().any().any()
expected_length = roads.geometry.union_all().intersection(grid.geometry.union_all()).length
assert abs(features.road_length_m.sum() - expected_length) < 0.1
# 3. Save results and retain the existing read-back/consistency checks.
features.to_csv(folder / "h3_features.csv", index=False)
saved = pd.read_csv(folder / "h3_features.csv")
assert saved.h3_id.tolist() == grid.h3_id.tolist() and not saved.isna().any().any()
print(f"Saved {len(saved):,} H3 rows; unique road length {saved.road_length_m.sum():,.2f} m.")
print(f"Nearest-road distances {saved.distance_to_road_m.min():.2f}–{saved.distance_to_road_m.max():.2f} m; "
      f"{saved.road_distance_edge_limited.sum()} cells potentially limited by collection edges.")
print("Distances use full-cell geometric centres, not routes or verified site access. Motorways/trunks are excluded.")
