"""Generate and quality-check complete H3 hexagons for Rushcliffe.

Inputs: checked Rushcliffe boundary; regeneration utility, not needed for presentation.
Outputs: full resolution-9 H3 geometry, IDs, centre coordinates and m² areas.
"""

from pathlib import Path
from shutil import copy2

import geopandas as gpd
import h3
from shapely.geometry import Polygon


# 1. Load the shared inputs; run Python scripts from the repository root.
boundary = gpd.read_file("01_study_area/rushcliffe/rushcliffe_boundary.gpkg")
# 2. Validate the original IDs and inputs before calculating measures.
assert boundary.crs is not None and boundary.crs.to_epsg() == 27700
assert len(boundary) == 1 and boundary["LAD25CD"].iloc[0] == "E07000176"

boundary_wgs84 = boundary.to_crs(epsg=4326)
boundary_geometry = boundary_wgs84.geometry.iloc[0]
district_geometry = boundary.geometry.iloc[0]

h3_boundary = h3.geo_to_h3shape(boundary_geometry)
# Select every overlapping resolution-9 cell, retaining its full geometry.
h3_ids = sorted(
    h3.h3shape_to_cells_experimental(h3_boundary, res=9, contain="overlap")
)
h3_geometries = [
    Polygon([(longitude, latitude) for latitude, longitude in h3.cell_to_boundary(h3_id)])
    for h3_id in h3_ids
]
h3_grid = gpd.GeoDataFrame(
    {"h3_id": h3_ids}, geometry=h3_geometries, crs="EPSG:4326"
)

# British National Grid gives square metres; H3 selection itself uses latitude/longitude.
h3_projected = h3_grid.to_crs(epsg=27700)
h3_grid["cell_area_m2"] = h3_projected.geometry.area
h3_centres = gpd.GeoSeries(
    h3_projected.geometry.centroid, crs="EPSG:27700"
).to_crs(epsg=4326)
h3_grid["centre_latitude"] = h3_centres.y
h3_grid["centre_longitude"] = h3_centres.x

assert len(h3_grid) > 0
assert h3_grid["h3_id"].is_unique
assert h3_grid.crs is not None and h3_grid.crs.to_epsg() == 4326
assert h3_projected.geometry.is_valid.all()
assert not h3_projected.geometry.is_empty.any()
all_cells_intersect = h3_projected.geometry.intersects(district_geometry).all()
assert all_cells_intersect
# Full cells must cover the district; boundary-edge cells are not clipped.
h3_union = h3_projected.geometry.union_all()
uncovered_area_m2 = district_geometry.difference(h3_union).area
district_is_covered = uncovered_area_m2 < 1.0
assert district_is_covered

cell_areas = h3_projected.geometry.area
print(f"H3 cells: {len(h3_grid)}; unique IDs: {h3_grid['h3_id'].nunique()}")
print(
    f"CRS: {h3_grid.crs}; valid: {h3_projected.geometry.is_valid.sum()}; "
    f"empty: {h3_projected.geometry.is_empty.sum()}"
)
print(f"All selected cells intersect Rushcliffe: {all_cells_intersect}")
print(f"District covered: {district_is_covered}; uncovered area: {uncovered_area_m2:.6f} m²")
print(
    f"Cell area (m²): min {cell_areas.min():,.2f}; "
    f"max {cell_areas.max():,.2f}; mean {cell_areas.mean():,.2f}"
)

output_folder = Path("01_study_area/rushcliffe_hex")
output_folder.mkdir(parents=True, exist_ok=True)
# 3. Save results and retain the existing read-back/consistency checks.
h3_grid.to_file(output_folder / "rushcliffe_h3.geojson", driver="GeoJSON", index=False)
h3_grid[["h3_id", "centre_latitude", "centre_longitude", "cell_area_m2"]].to_csv(
    output_folder / "rushcliffe_h3.csv", index=False
)

h3_file = output_folder / "rushcliffe_h3.gpkg"
h3_grid.to_file(h3_file, layer="rushcliffe_h3", driver="GPKG", index=False)
saved_h3 = gpd.read_file(h3_file, layer="rushcliffe_h3")
assert saved_h3.drop(columns="geometry").equals(h3_grid.drop(columns="geometry"))
assert saved_h3.geometry.geom_equals(h3_grid.geometry).all()

processed_folder = Path("02_sources/processed_layers")
processed_folder.mkdir(parents=True, exist_ok=True)
processed_h3_file = processed_folder / "rushcliffe_h3.gpkg"
copy2(h3_file, processed_h3_file)
processed_h3 = gpd.read_file(processed_h3_file, layer="rushcliffe_h3")
assert processed_h3.drop(columns="geometry").equals(saved_h3.drop(columns="geometry"))
assert processed_h3.geometry.geom_equals(saved_h3.geometry).all()
print(f"Saved H3 GeoJSON, CSV, and GeoPackage beside the script: {output_folder}")
print(f"Verified map copy: {processed_h3_file}")
