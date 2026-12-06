"""Check conservation area source features and retain polygons intersecting the full H3
extent.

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
folder = Path("02_sources/planning_data/conservation_areas")
provenance = json.loads((folder / "raw/collection.json").read_text())
# 2. Check records before accepting geometry or interpreting missing values.
assert provenance["pagination_complete"]
# Construct from the raw features so mixed blank/date strings keep the same type across pages.
pages = [gpd.GeoDataFrame.from_features(
    json.loads((folder / "raw" / page["file"]).read_text())["features"], crs=4326,
) for page in provenance["pages"]]
assert all(page.crs is not None and page.crs.to_epsg() == 4326 for page in pages)
data = gpd.GeoDataFrame(pd.concat(pages, ignore_index=True), crs=4326)
assert len(data) == provenance["returned_count"] and len(data) > 0

# Print issues before stopping; no repairs or silent removal of questionable data.
print(f"Collected: {len(data)}; CRS: {data.crs}; missing geometry: {data.geometry.isna().sum()}; "
      f"empty: {data.geometry.is_empty.sum()}; invalid: {(~data.geometry.is_valid).sum()}; "
      f"duplicate IDs: {data['entity'].duplicated().sum()}")
assert data.geometry.notna().all() and not data.geometry.is_empty.any()
assert data.geometry.is_valid.all(), "Investigate invalid source geometry."
assert data.geom_type.isin(["Polygon", "MultiPolygon"]).all()
required = ["entity", "name", "dataset", "reference"]
missing = {column: int((data[column].isna() | data[column].eq("")).sum()) for column in required}
print(f"Missing important attributes: {missing}")
print(f"Blank optional dates: start={data['start-date'].eq('').sum()}, end={data['end-date'].eq('').sum()}")
assert not any(missing.values()) and data["entity"].is_unique
assert data["dataset"].eq("conservation-area").all()
assert data["end-date"].fillna("").eq("").all()

boundary = gpd.read_file("01_study_area/outputs/api_call_boundary.geojson").to_crs(4326)
assert len(boundary) == 1 and boundary.geometry.is_valid.all()
intersects = data.intersects(boundary.geometry.iloc[0])
# 3. Save results and retain the existing read-back/consistency checks.
data.loc[~intersects, ["entity", "name"]].to_csv(folder / "outside_study_area.csv", index=False)
print(f"Outside full-H3 boundary (excluded): {(~intersects).sum()}; identifiers saved in outside_study_area.csv")
# Remove only bounding-box false positives; retain full polygons and all source attributes.
checked = data.loc[intersects].copy().reset_index(drop=True).to_crs(27700)
checked[["entity", "name", "reference", "quality"]].to_csv(folder / "source_quality.csv", index=False)
print("Provider quality labels:", checked.quality.value_counts().to_dict(),
      "; exact duplicate geometries:", checked.geometry.to_wkb().duplicated().sum())
assert len(checked) > 0 and checked.geometry.is_valid.all()
assert checked.intersects(boundary.to_crs(27700).geometry.iloc[0]).all()
west, south, east, north = checked.total_bounds
assert 0 < west < east < 700000 and 0 < south < north < 1300000
assert (checked.geometry.area > 0).all()
print(f"Checked: {len(checked)}; CRS: {checked.crs}; bounds (metres): {checked.total_bounds}")

output = folder / "conservation_area_checked.gpkg"
checked.to_file(output, layer="conservation_area", driver="GPKG", index=False)
saved = gpd.read_file(output, layer="conservation_area")
assert saved[checked.columns].equals(checked), "GeoPackage read-back differs from checked data."
map_copy = Path("02_sources/processed_layers/planning_data_conservation_area.gpkg")
copy2(output, map_copy)
assert gpd.read_file(map_copy, layer="conservation_area").equals(saved)
print(f"Saved {output} and verified map copy {map_copy}.")
