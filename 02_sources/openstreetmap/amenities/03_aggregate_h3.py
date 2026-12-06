"""Count facilities once, and separately mark every H3 cell touched by their real geometry.

Inputs: checked facility geometry, original H3 cells and external collection context.
Outputs: unique facility counts and separate geometry-presence flags; context is
retained.
"""

from pathlib import Path

import geopandas as gpd
import h3
import pandas as pd
from shapely.geometry import Polygon


# 1. Load the shared inputs; run Python scripts from the repository root.
folder = Path("02_sources/openstreetmap/amenities")
facilities = gpd.read_file(folder / "amenities_checked.gpkg").to_crs(27700)
grid = gpd.read_file("01_study_area/rushcliffe_hex/rushcliffe_h3.gpkg")
boundary = gpd.read_file("01_study_area/outputs/api_call_boundary.geojson").to_crs(27700)
bbox = gpd.read_file("01_study_area/outputs/api_call_bbox.geojson").to_crs(4326)
# 2. Validate the original IDs and inputs before calculating measures.
assert facilities.osm_id.is_unique and grid.h3_id.notna().all() and grid.h3_id.is_unique
assert facilities.is_valid.all() and grid.is_valid.all()
categories = ["school", "doctors", "hospital", "clinic", "healthcare", "pharmacy", "supermarket", "convenience", "park"]
context_ids = set(h3.h3shape_to_cells_experimental(h3.geo_to_h3shape(bbox.geometry.iloc[0]), res=9, contain="overlap"))
original_ids = set(grid.h3_id)
assert original_ids.issubset(context_ids)
extra_ids = sorted(context_ids - original_ids)
extra = gpd.GeoDataFrame({"h3_id": extra_ids}, geometry=[
    Polygon([(longitude, latitude) for latitude, longitude in h3.cell_to_boundary(cell)]) for cell in extra_ids
], crs=4326)
context = pd.concat([grid[["h3_id", "geometry"]].to_crs(4326), extra], ignore_index=True).to_crs(27700)

# One representative point per facility prevents duplicate counts across several hexagons.
# Prefer its study-area part, otherwise its collection-box part; original footprints stay intact.
inside = facilities.intersects_study_area
anchor_shapes = facilities.geometry.copy()
anchor_shapes.loc[inside] = facilities.loc[inside].geometry.intersection(boundary.geometry.iloc[0])
anchor_shapes.loc[~inside] = facilities.loc[~inside].geometry.intersection(bbox.to_crs(27700).geometry.iloc[0])
assert not anchor_shapes.is_empty.any()
anchors = anchor_shapes.representative_point().to_crs(4326)
lookup = facilities[["osm_id"] + ["is_" + category for category in categories]].copy()
lookup["h3_id"] = [h3.latlng_to_cell(latitude, longitude, 9) for latitude, longitude in zip(anchors.y, anchors.x)]
assert set(lookup.h3_id).issubset(context_ids)
# 3. Save results and retain the existing read-back/consistency checks.
lookup.to_csv(folder / "point_h3_lookup.csv", index=False)

# Presence uses the whole point/polygon geometry: a park or campus can occupy several cells.
# Presence is a boolean, never a duplicated facility count.
hits = gpd.sjoin(context, facilities[["geometry"]], predicate="intersects")
features = context[["h3_id"]].copy()
summary = pd.read_csv(folder / "feature_summary.csv").set_index("category")
for category in categories:
    mask = lookup["is_" + category]
    counts = lookup.loc[mask].groupby("h3_id").size()
    count_field = "station_osm_object_count" if category == "railway_station" else category + "_osm_object_count"
    features[count_field] = features.h3_id.map(counts).fillna(0).astype(int)
    matching_ids = set(facilities.index[facilities["is_" + category]])
    presence = set(hits.loc[hits.index_right.isin(matching_ids), "h3_id"])
    features[category + "_present"] = features.h3_id.isin(presence)
    assert features[count_field].sum() == int(mask.sum())
    assert features.loc[features[count_field].gt(0), category + "_present"].all()
    summary.loc[category, "assigned_original"] = int(lookup.loc[mask, "h3_id"].isin(original_ids).sum())
    summary.loc[category, "assigned_context"] = int(mask.sum())
    summary.loc[category, "original_presence_cells"] = len(presence & original_ids)
features.to_csv(folder / "h3_context_features.csv", index=False)
original = features.set_index("h3_id").loc[grid.h3_id].reset_index()
assert original.h3_id.tolist() == grid.h3_id.tolist() and not original.isna().any().any()
original.to_csv(folder / "h3_features.csv", index=False)
summary.reset_index().to_csv(folder / "feature_summary.csv", index=False)
print(summary.to_string())
print(f"Saved {len(original):,} original H3 rows and {len(features):,} context rows; {len(lookup)} unique facility assignments.")
