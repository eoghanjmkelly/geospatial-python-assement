"""Check roads geometry, identifiers and study-area membership.

Inputs: this dataset's retained source records and the saved study-area footprint.
Outputs: checked GeoPackage, explicit QA/exclusion evidence and verified source-map
copy.
"""

import json
from pathlib import Path
from shutil import copy2

import geopandas as gpd


# 1. Load the shared inputs; run Python scripts from the repository root.
folder = Path("02_sources/openstreetmap/roads")
provenance = json.loads((folder / "raw/collection.json").read_text())
# 2. Check records before accepting geometry or interpreting missing values.
assert provenance["complete_response"]
data = gpd.read_file(folder / "collected.geojson")
# GeoJSON may decode nested tags as dictionaries; preserve them as valid JSON text in GeoPackage.
data["tags_json"] = data.tags_json.map(lambda tags: json.dumps(tags, ensure_ascii=False) if isinstance(tags, dict) else tags)
assert len(data) == provenance["returned_count"] and data.crs.to_epsg() == 4326
print(f"Collected {len(data):,}; CRS {data.crs}; missing geometry {data.geometry.isna().sum()}; "
      f"empty {data.geometry.is_empty.sum()}; invalid {(~data.is_valid).sum()}; duplicate IDs {data.osm_id.duplicated().sum()}")
print(f"Missing names: {data['name'].isna().sum()} (reported, not filled or removed).")
assert data.geometry.notna().all() and data.is_valid.all() and not data.geometry.is_empty.any()
assert data.osm_id.notna().all() and data.osm_id.is_unique
assert data.tags_json.notna().all()
assert data.geom_type.eq("LineString").all()
assert data.highway.notna().all()
# Motorways/trunks were not queried. Exclude ways explicitly closed to public motor vehicles.
restricted = data.access.isin(["no", "private"]) | data.motor_vehicle.isin(["no", "private"])
print(f"Explicitly restricted roads excluded: {restricted.sum()}; unknown access tags: {data.access.isna().sum()}")

boundary = gpd.read_file("01_study_area/outputs/api_call_boundary.geojson").to_crs(27700)
data = data.to_crs(27700)
assert data.is_valid.all()
intersects = data.intersects(boundary.geometry.iloc[0])
excluded = data.loc[~intersects | restricted, ["osm_id"]].copy()
excluded["outside_study_area"] = ~intersects.loc[excluded.index]
excluded["restricted_access"] = restricted.loc[excluded.index]
# 3. Save results and retain the existing read-back/consistency checks.
excluded.to_csv(folder / "excluded_records.csv", index=False)
checked = data.loc[intersects & ~restricted].copy().reset_index(drop=True)
assert len(checked) > 0
assert checked.intersects(boundary.geometry.iloc[0]).all()
west, south, east, north = checked.total_bounds
assert 0 < west <= east < 700000 and 0 < south <= north < 1300000
print(f"Retained {len(checked):,}; outside extent {(~intersects).sum()}; excluded IDs and reasons saved.")
output = folder / "roads_checked.gpkg"
checked.to_file(output, layer="roads", driver="GPKG", index=False)
assert gpd.read_file(output).equals(checked)
map_copy = Path("02_sources/processed_layers/openstreetmap_roads.gpkg")
copy2(output, map_copy)
assert gpd.read_file(map_copy).equals(checked)
print(f"Verified {output} and {map_copy}; OSM mapping completeness is not guaranteed.")
