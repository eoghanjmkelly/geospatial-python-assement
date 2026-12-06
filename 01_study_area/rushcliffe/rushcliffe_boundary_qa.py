"""Prepare and quality-check the official ONS Rushcliffe district boundary.

Inputs: retained official ONS GeoJSON in EPSG:27700.
Outputs: checked district GeoPackage and verified source-map copy; areas are m².
"""

from math import isclose
from shutil import copy2
from pathlib import Path

import geopandas as gpd


# 1. Load the shared inputs; run Python scripts from the repository root.
source_file = Path("01_study_area/rushcliffe/rushcliffe_original_boundary.geojson")
output_file = Path("01_study_area/rushcliffe/rushcliffe_boundary.gpkg")
processed_layers_folder = Path("02_sources/processed_layers")

boundary = gpd.read_file(source_file)

required_fields = {"LAD25CD", "LAD25NM", "Shape__Area"}

missing_fields = required_fields.difference(boundary.columns)
if missing_fields:
    raise ValueError(f"Source is missing expected fields: {sorted(missing_fields)}")

if boundary.crs is None or boundary.crs.to_epsg() != 27700:
    raise ValueError("Expected the source boundary to use EPSG:27700.")

boundary = boundary.loc[boundary["LAD25CD"] == "E07000176"].copy()
if len(boundary) != 1 or boundary["LAD25NM"].iloc[0] != "Rushcliffe":
    raise ValueError("Expected exactly one district named Rushcliffe (E07000176).")

geometry = boundary.geometry
if geometry.isna().any() or geometry.is_empty.any() or not geometry.is_valid.all():
    raise ValueError("Boundary geometry is missing, empty or invalid.")
if not geometry.geom_type.isin(["Polygon", "MultiPolygon"]).all():
    raise ValueError("Expected the district boundary to be polygon geometry.")

area_m2 = geometry.area.iloc[0]
ons_area_m2 = boundary["Shape__Area"].iloc[0]
# Compare geometry and published area with only small numerical tolerance.
if not isclose(area_m2, ons_area_m2, abs_tol=0.1, rel_tol=1e-8):
    raise ValueError("Calculated area does not match the ONS Shape__Area value.")

# GeoPackage reserves FID, so preserve the original identifier under a clear name.
boundary = boundary.rename(columns={"FID": "ons_fid"})
# 3. Save results and retain the existing read-back/consistency checks.
boundary.to_file(output_file, layer="rushcliffe_boundary", driver="GPKG", index=False)

saved_boundary = gpd.read_file(output_file, layer="rushcliffe_boundary")
if not saved_boundary.equals(boundary):
    raise ValueError("Saved GeoPackage does not match the checked boundary.")

processed_layers_folder.mkdir(parents=True, exist_ok=True)
processed_boundary_file = Path("02_sources/processed_layers/rushcliffe_boundary.gpkg")
copy2(output_file, processed_boundary_file)
processed_boundary = gpd.read_file(processed_boundary_file, layer="rushcliffe_boundary")
if not processed_boundary.equals(saved_boundary):
    raise ValueError("Processed-layers copy does not match the checked boundary.")

print(
    f"Boundary QA passed: {len(saved_boundary)} valid district, "
    f"{saved_boundary.crs}, {area_m2:,.2f} m². Saved to {output_file} "
    f"and {processed_boundary_file}."
)
