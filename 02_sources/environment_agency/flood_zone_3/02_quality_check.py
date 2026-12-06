"""Check Flood Zone 3, explicitly audit small topology corrections, and save polygons.

Inputs: this dataset's retained source records and the saved study-area footprint.
Outputs: checked GeoPackage, explicit QA/exclusion evidence and verified source-map
copy.
"""

import json
from pathlib import Path
from shutil import copy2

import geopandas as gpd
import pandas as pd
from shapely import is_valid_reason


# 1. Load the shared inputs; run Python scripts from the repository root.
folder = Path("02_sources/environment_agency/flood_zone_3")
provenance = json.loads((folder / "raw/collection.json").read_text())
# 2. Check records before accepting geometry or interpreting missing values.
assert provenance["pagination_complete"]
pages = [gpd.read_file(folder / "raw" / page["file"]) for page in provenance["pages"]]
assert all(page.crs.to_epsg() == 4326 for page in pages)
data = gpd.GeoDataFrame(pd.concat(pages, ignore_index=True), crs=4326)
assert len(data) == provenance["returned_count"]
print(f"Collected {len(data)}; CRS {data.crs}; missing {data.geometry.isna().sum()}; "
      f"empty {data.geometry.is_empty.sum()}; invalid {(~data.is_valid).sum()}; "
      f"duplicate IDs {data['id'].duplicated().sum()}")
assert data.geometry.notna().all() and not data.geometry.is_empty.any()
assert data["id"].notna().all() and data["id"].is_unique
assert data.geom_type.isin(["Polygon", "MultiPolygon"]).all()
assert data["flood_zone"].eq("FZ3").all()
assert data[["origin", "flood_source"]].notna().all().all()
print("Origins:", data.origin.value_counts().to_dict(), "; flood sources:", data.flood_source.value_counts().to_dict())

# Preserve source invalidity reasons before projection; no source response is edited.
source_reasons = data.geometry.map(is_valid_reason)
data = data.to_crs(27700)
needs_review = source_reasons.ne("Valid Geometry") | ~data.is_valid
audit = data.loc[needs_review, ["id"]].copy()
audit["source_issue"] = source_reasons.loc[needs_review]
audit["projected_issue"] = data.loc[needs_review].geometry.map(is_valid_reason)
original_area = data.geometry.area
# Structure-based make_valid keeps polygon interiors; collapsed zero-area remnants are removed.
# Permit only tiny metric area changes; stop for an empty result or a larger correction.
data.loc[needs_review, "geometry"] = data.loc[needs_review].geometry.make_valid(
    method="structure", keep_collapsed=False,
)
area_change = data.geometry.area - original_area
audit["area_change_m2"] = area_change.loc[needs_review]
# 3. Save results and retain the existing read-back/consistency checks.
audit.to_csv(folder / "geometry_corrections.csv", index=False)
print(f"Topology audit: {len(audit)} features; absolute area change {area_change.abs().sum():.6f} m².")
assert area_change.abs().max() < 1 and area_change.abs().sum() < 5, "Review substantial topology changes."
assert data.is_valid.all() and not data.geometry.is_empty.any()
assert data.geom_type.isin(["Polygon", "MultiPolygon"]).all()

boundary = gpd.read_file("01_study_area/outputs/api_call_boundary.geojson").to_crs(27700)
intersects = data.intersects(boundary.geometry.iloc[0])
data.loc[~intersects, ["id"]].to_csv(folder / "outside_study_area.csv", index=False)
checked = data.loc[intersects].copy().reset_index(drop=True)
assert len(checked) > 0 and (checked.geometry.area > 0).all()
west, south, east, north = checked.total_bounds
assert 0 < west < east < 700000 and 0 < south < north < 1300000
print(f"Retained {len(checked)}; excluded {(~intersects).sum()} bounding-box false positives; EPSG:27700.")
output = folder / "flood_zone_3_checked.gpkg"
checked.to_file(output, layer="flood_zone_3", driver="GPKG", index=False)
assert gpd.read_file(output).equals(checked)
map_copy = Path("02_sources/processed_layers/environment_agency_flood_zone_3.gpkg")
copy2(output, map_copy)
assert gpd.read_file(map_copy).equals(checked)
print(f"Verified {output} and {map_copy}.")
