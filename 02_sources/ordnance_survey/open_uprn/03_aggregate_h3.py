"""Count distinct addressable locations in existing H3 cells; retain external context.

Inputs: checked native/context UPRN points and original H3 cells.
Outputs: distinct addressable-location counts, >20 flags and UPRN-to-H3 lookups.
"""

import json
from pathlib import Path

import geopandas as gpd
import h3
import pandas as pd
from shapely.geometry import Polygon


# 1. Load the shared inputs; run Python scripts from the repository root.
DEVELOPMENT_THRESHOLD = 20  # Strictly more than this number of addressable locations.
# 2. Validate the original IDs and inputs before calculating measures.
assert isinstance(DEVELOPMENT_THRESHOLD, int) and DEVELOPMENT_THRESHOLD >= 1
folder = Path("02_sources/ordnance_survey/open_uprn")
provenance = json.loads((folder / "collection.json").read_text())
assert provenance["complete_gb_supply_read"], "Do not replace unavailable counts with zeros."
points = gpd.read_file(folder / "open_uprn_checked.gpkg")
context_points = gpd.read_file(folder / "open_uprn_context_checked.gpkg")
grid = gpd.read_file("01_study_area/rushcliffe_hex/rushcliffe_h3.gpkg").to_crs(27700)
bbox = gpd.read_file("01_study_area/outputs/api_call_bbox.geojson").to_crs(4326)
assert points.crs == context_points.crs == grid.crs
assert points.UPRN.is_unique and context_points.UPRN.is_unique and grid.h3_id.is_unique
assert set(points.UPRN).issubset(set(context_points.UPRN))
original_ids = set(grid.h3_id)
context_ids = set(h3.h3shape_to_cells_experimental(h3.geo_to_h3shape(bbox.geometry.iloc[0]), res=9, contain="overlap")) | original_ids
extra_ids = sorted(context_ids - original_ids)
extra = gpd.GeoDataFrame({"h3_id": extra_ids}, geometry=[
    Polygon([(longitude, latitude) for latitude, longitude in h3.cell_to_boundary(cell)]) for cell in extra_ids
], crs=4326).to_crs(27700)
context = pd.concat([grid[["h3_id", "geometry"]], extra], ignore_index=True)
joined = gpd.sjoin(context_points[["UPRN", "geometry"]], context, how="left", predicate="intersects")
assert joined.h3_id.notna().all(), "Some checked UPRNs could not be assigned to a cell."
ties = joined.loc[joined.UPRN.duplicated(keep=False), ["UPRN", "h3_id"]]
# 3. Save results and retain the existing read-back/consistency checks.
ties.to_csv(folder / "boundary_assignments.csv", index=False)
# For exact shared-edge ties, prefer a native cell, then the alphabetically first ID.
joined["native"] = joined.h3_id.isin(original_ids)
lookup = joined.sort_values(["native", "h3_id"], ascending=[False, True]).drop_duplicates("UPRN")[["UPRN", "h3_id"]]
assert len(lookup) == len(context_points) and lookup.UPRN.is_unique
lookup.to_csv(folder / "h3_context_uprn_lookup.csv", index=False)
native_lookup = lookup.loc[lookup.h3_id.isin(original_ids)].copy()
assert set(native_lookup.UPRN) == set(points.UPRN)
native_lookup.to_csv(folder / "h3_uprn_lookup.csv", index=False)
features = context[["h3_id"]].copy()
features["uprn_count"] = features.h3_id.map(lookup.groupby("h3_id").UPRN.nunique()).fillna(0).astype(int)
features["uprn_present"] = features.uprn_count.gt(0)
features[f"uprn_{DEVELOPMENT_THRESHOLD}plus"] = features.uprn_count.gt(DEVELOPMENT_THRESHOLD)
assert features.uprn_count.sum() == len(context_points) and features.uprn_count.ge(0).all()
features.to_csv(folder / "h3_context_features.csv", index=False)
original = features.set_index("h3_id").loc[grid.h3_id].reset_index()
assert original.h3_id.tolist() == grid.h3_id.tolist() and original.h3_id.is_unique
assert not original.isna().any().any() and original.uprn_count.sum() == len(points)
assert original.uprn_count.mod(1).eq(0).all() and original.uprn_count.gt(0).any()
original.to_csv(folder / "h3_features.csv", index=False)
pd.testing.assert_frame_equal(pd.read_csv(folder / "h3_features.csv"), original)
print(f"Saved {len(original):,} original cells; {len(points):,} unique UPRNs; {original.uprn_present.sum():,} cells with UPRNs; "
      f"{original[f'uprn_{DEVELOPMENT_THRESHOLD}plus'].sum():,} cells above {DEVELOPMENT_THRESHOLD}.")
print(f"External context: {len(context_points) - len(points):,} extra points; {len(ties):,} shared-edge assignment rows.")
print("Verified source coverage permits genuine zeros. Counts are addressable locations, not households or occupied homes.")
