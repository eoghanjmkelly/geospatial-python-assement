"""Check Green Belt source features and retain polygons intersecting the full H3 extent."""

import json
from pathlib import Path
from shutil import copy2

import geopandas as gpd
import pandas as pd


folder = Path("sources/planning_data/green_belt")
provenance = json.loads((folder / "raw/collection.json").read_text())
assert provenance["pagination_complete"]
pages = [gpd.read_file(folder / "raw" / page["file"]) for page in provenance["pages"]]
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
required = ["entity", "name", "dataset", "reference", "local-authority-district"]
missing = {column: int((data[column].isna() | data[column].eq("")).sum()) for column in required}
print(f"Missing important attributes: {missing}")
print(f"Blank optional dates: start={data['start-date'].eq('').sum()}, end={data['end-date'].eq('').sum()}")
assert not any(missing.values()) and data["entity"].is_unique
assert data["dataset"].eq("green-belt").all()
assert data["end-date"].fillna("").eq("").all()
assert data["local-authority-district"].eq("E07000176").any(), "Rushcliffe designation missing."

boundary = gpd.read_file("Study_Area/rushcliffe_hex/api_call_boundary.geojson").to_crs(4326)
assert len(boundary) == 1 and boundary.geometry.is_valid.all()
intersects = data.intersects(boundary.geometry.iloc[0])
print("Outside full-H3 boundary (excluded):", data.loc[~intersects, ["entity", "name"]].to_dict("records"))
# Remove only bounding-box false positives; retain full polygons and all source attributes.
checked = data.loc[intersects].copy().reset_index(drop=True).to_crs(27700)
assert len(checked) > 0 and checked.geometry.is_valid.all()
assert checked.intersects(boundary.to_crs(27700).geometry.iloc[0]).all()
west, south, east, north = checked.total_bounds
assert 0 < west < east < 700000 and 0 < south < north < 1300000
assert (checked.geometry.area > 0).all()
print(f"Checked: {len(checked)}; CRS: {checked.crs}; bounds (metres): {checked.total_bounds}")

output = folder / "green_belt_checked.gpkg"
checked.to_file(output, layer="green_belt", driver="GPKG", index=False)
saved = gpd.read_file(output, layer="green_belt")
assert saved.equals(checked), "GeoPackage read-back differs from checked data."
map_copy = Path("sources/processed_layers/planning_data_green_belt.gpkg")
copy2(output, map_copy)
assert gpd.read_file(map_copy, layer="green_belt").equals(saved)
print(f"Saved {output} and verified map copy {map_copy}.")
