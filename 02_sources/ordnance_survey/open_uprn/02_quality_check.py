"""Check Open UPRN points and keep those intersecting the full saved H3 extent.

Inputs: this dataset's retained source records and the saved study-area footprint.
Outputs: checked GeoPackage, explicit QA/exclusion evidence and verified source-map
copy.
"""

import json
from pathlib import Path
from shutil import copy2

import geopandas as gpd


# 1. Load the shared inputs; run Python scripts from the repository root.
folder = Path("02_sources/ordnance_survey/open_uprn")
provenance = json.loads((folder / "collection.json").read_text())
# 2. Check records before accepting geometry or interpreting missing values.
assert provenance["complete_gb_supply_read"], "Failed/incomplete collection cannot establish zero counts."
data = gpd.read_file(folder / "uprn_collected.gpkg")
print(f"Collected {len(data):,}; CRS {data.crs}; missing geometry {data.geometry.isna().sum()}; "
      f"empty {data.geometry.is_empty.sum()}; invalid {(~data.is_valid).sum()}; duplicate UPRNs {data.UPRN.duplicated().sum()}")
assert len(data) > 0 and data.crs.to_epsg() == 27700
assert data.geometry.notna().all() and data.is_valid.all() and not data.geometry.is_empty.any()
assert data.geom_type.eq("Point").all()
assert data.UPRN.notna().all() and data.UPRN.is_unique
assert data.UPRN.astype(str).str.fullmatch(r"\d{1,12}").all()
boundary = gpd.read_file("01_study_area/outputs/api_call_boundary.geojson").to_crs(27700)
bbox = gpd.read_file("01_study_area/outputs/api_call_bbox.geojson").to_crs(27700)
context = data.loc[data.intersects(bbox.geometry.iloc[0])].copy().reset_index(drop=True)
# 3. Save results and retain the existing read-back/consistency checks.
context.to_file(folder / "open_uprn_context_checked.gpkg", layer="open_uprn", driver="GPKG", index=False)
intersects = data.intersects(boundary.geometry.iloc[0])
print(f"Excluded {(~intersects).sum():,} bounding-box false positives; retained {intersects.sum():,}.")
checked = data.loc[intersects].copy().reset_index(drop=True)
assert len(checked) > 0
output = folder / "open_uprn_checked.gpkg"
checked.to_file(output, layer="open_uprn", driver="GPKG", index=False)
assert gpd.read_file(output).equals(checked)
map_copy = Path("02_sources/processed_layers/ordnance_survey_open_uprn.gpkg")
copy2(output, map_copy)
assert gpd.read_file(map_copy).equals(checked)
print(f"Verified {output} and {map_copy}. UPRNs are addressable locations, not household counts.")
print(f"Retained {len(context):,} checked points across the collection box for external proximity context.")
