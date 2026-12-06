"""Check Output Area boundaries, retaining full polygons that meet the full H3 extent.

Inputs: this dataset's retained source records and the saved study-area footprint.
Outputs: checked GeoPackage, explicit QA/exclusion evidence and verified source-map
copy.
"""

import json
from pathlib import Path
from shutil import copy2

import geopandas as gpd
import pandas as pd


# 1. Load the shared inputs; run Python scripts from the repository root.
folder = Path("02_sources/ons/output_areas")
provenance = json.loads((folder / "raw/collection.json").read_text())
# 2. Check records before accepting geometry or interpreting missing values.
assert provenance["pagination_complete"]
pages = [gpd.read_file(folder / "raw" / page["file"]) for page in provenance["pages"]]
assert all(page.crs.to_epsg() == 27700 for page in pages)
data = gpd.GeoDataFrame(pd.concat(pages, ignore_index=True), crs=27700)
assert len(data) == provenance["returned_count"]
print(f"Collected {len(data)}; CRS {data.crs}; missing geometry {data.geometry.isna().sum()}; "
      f"empty {data.geometry.is_empty.sum()}; invalid {(~data.is_valid).sum()}; duplicate OA codes {data.CODE.duplicated().sum()}")
assert data.geometry.notna().all() and not data.geometry.is_empty.any() and data.is_valid.all()
assert data.geom_type.isin(["Polygon", "MultiPolygon"]).all()
assert data.CODE.notna().all() and data.CODE.is_unique and data.OBJECTID.is_unique
assert data.CODE.str.fullmatch(r"E\d{8}").all()
assert data.Shape__Area.notna().all() and (data.Shape__Area > 0).all()
assert (data.geometry.area - data.Shape__Area).abs().lt(1).all()
boundary = gpd.read_file("01_study_area/outputs/api_call_boundary.geojson").to_crs(27700)
intersects = data.intersects(boundary.geometry.iloc[0])
# 3. Save results and retain the existing read-back/consistency checks.
data.loc[~intersects, ["CODE"]].to_csv(folder / "outside_study_area.csv", index=False)
checked = data.loc[intersects].copy().reset_index(drop=True)
assert len(checked) > 0
union = checked.geometry.union_all()
overlap_area = checked.geometry.area.sum() - union.area
gap_area = boundary.geometry.iloc[0].difference(union).area
print(f"Retained {len(checked)}; excluded {(~intersects).sum()}; OA overlap {overlap_area:.6f} m²; study-area gap {gap_area:.6f} m².")
assert overlap_area < 1 and gap_area < 1, "Investigate gaps/overlaps before allocating statistics."
output = folder / "output_areas_checked.gpkg"
checked.to_file(output, layer="output_areas", driver="GPKG", index=False)
saved = gpd.read_file(output)
# GeoPackage promotes mixed Polygon/MultiPolygon rows to MultiPolygon without changing their shape.
assert saved.crs == checked.crs
assert saved.drop(columns="geometry").equals(checked.drop(columns="geometry"))
assert saved.geometry.geom_equals(checked.geometry).all()
map_copy = Path("02_sources/processed_layers/ons_output_areas.gpkg")
copy2(output, map_copy)
assert gpd.read_file(map_copy).equals(saved)
print(f"Verified {output} and {map_copy}.")
