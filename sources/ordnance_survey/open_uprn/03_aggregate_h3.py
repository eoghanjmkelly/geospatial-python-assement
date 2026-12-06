"""Assign UPRNs to the existing H3 cells and count addressable locations."""

from pathlib import Path

import geopandas as gpd
import pandas as pd


folder = Path("sources/ordnance_survey/open_uprn")
points = gpd.read_file(folder / "open_uprn_checked.gpkg")
grid = gpd.read_file("Study_Area/rushcliffe_hex/rushcliffe_h3.gpkg").to_crs(27700)
assert points.crs == grid.crs and points.UPRN.is_unique and grid.h3_id.is_unique
joined = gpd.sjoin(points[["UPRN", "geometry"]], grid[["h3_id", "geometry"]], how="left", predicate="intersects")
assert joined.h3_id.notna().all(), "Some checked UPRNs could not be assigned to a cell."
ties = joined.loc[joined.UPRN.duplicated(keep=False), ["UPRN", "h3_id"]]
ties.to_csv(folder / "boundary_assignments.csv", index=False)
# A point exactly on a shared edge belongs to the alphabetically first native H3 ID.
lookup = joined.sort_values("h3_id").drop_duplicates("UPRN")[["UPRN", "h3_id"]]
assert len(lookup) == len(points) and lookup.UPRN.is_unique
lookup.to_csv(folder / "h3_uprn_lookup.csv", index=False)
features = grid[["h3_id"]].copy()
features["uprn_count"] = features.h3_id.map(lookup.groupby("h3_id").size()).fillna(0).astype(int)
assert features.uprn_count.sum() == len(points)
features.to_csv(folder / "h3_features.csv", index=False)
saved = pd.read_csv(folder / "h3_features.csv")
assert len(saved) == len(grid) and saved.h3_id.is_unique and not saved.isna().any().any()
assert saved.uprn_count.sum() == len(points)
print(f"Saved {len(lookup):,} lookup rows and {len(saved):,} H3 counts; {ties.UPRN.nunique()} boundary ties resolved.")
print("Counts represent addressable locations, including non-residential features; not occupied homes or households.")
