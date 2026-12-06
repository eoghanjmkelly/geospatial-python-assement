"""Count mapped railway station nodes and measure straight-line cell-centre distances."""

from pathlib import Path

import geopandas as gpd
import pandas as pd


folder = Path("sources/openstreetmap/railway_stations")
points = gpd.read_file(folder / "railway_stations_checked.gpkg").to_crs(27700)
grid = gpd.read_file("Study_Area/rushcliffe_hex/rushcliffe_h3.gpkg").to_crs(27700)
boundary = gpd.read_file("Study_Area/rushcliffe_hex/api_call_boundary.geojson").to_crs(27700)
assert points.osm_id.is_unique and grid.h3_id.is_unique
assert points.is_valid.all() and grid.is_valid.all()
joined = gpd.sjoin(points[["osm_id", "geometry"]], grid[["h3_id", "geometry"]], how="left", predicate="intersects")
assert joined.h3_id.notna().all()
ties = joined.loc[joined.osm_id.duplicated(keep=False), ["osm_id", "h3_id"]]
ties.to_csv(folder / "boundary_assignments.csv", index=False)
# Resolve a point exactly on a shared edge once, with a reproducible native-ID tie break.
lookup = joined.sort_values("h3_id").drop_duplicates("osm_id")[["osm_id", "h3_id"]]
lookup.to_csv(folder / "point_h3_lookup.csv", index=False)
features = grid[["h3_id"]].copy()
features["station_osm_object_count"] = features.h3_id.map(lookup.groupby("h3_id").size()).fillna(0).astype(int)
centres = gpd.GeoDataFrame(grid[["h3_id"]], geometry=grid.geometry.centroid, crs=27700)
nearest = gpd.sjoin_nearest(centres, points[["geometry"]], how="left", distance_col="distance_m")
features["distance_to_station_m"] = features.h3_id.map(nearest.groupby("h3_id").distance_m.min())
features["station_distance_edge_limited"] = features.distance_to_station_m > centres.distance(boundary.geometry.iloc[0].boundary)
assert features.station_osm_object_count.sum() == len(points)
assert features.distance_to_station_m.ge(0).all() and not features.isna().any().any()
features.to_csv(folder / "h3_features.csv", index=False)
saved = pd.read_csv(folder / "h3_features.csv")
assert saved.h3_id.tolist() == grid.h3_id.tolist() and not saved.isna().any().any()
print(f"Saved {len(saved):,} H3 rows and {len(lookup)} station assignments; {len(ties)} boundary-tie rows.")
print(f"Station distances {saved.distance_to_station_m.min():.2f}–{saved.distance_to_station_m.max():.2f} m; "
      f"{saved.station_distance_edge_limited.sum()} cells potentially limited by collection edges.")
print("Distances are from full-cell centres to mapped station nodes inside the collection area, not walking routes.")
