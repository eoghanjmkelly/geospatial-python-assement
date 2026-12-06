"""Generate and quality-check complete H3 hexagons for Rushcliffe."""

# Create the output folder and explicit repository-root-relative paths.
from pathlib import Path
from shutil import copy2

# Read the boundary and project geometries for metric area calculations.
import geopandas as gpd
# Generate H3 indexes and convert the boundary to the H3 geographic shape.
import h3
# Build a polygon from each complete H3 cell boundary.
from shapely.geometry import Polygon


# Load the existing validated boundary without downloading it again.
boundary = gpd.read_file("Study_Area/rushcliffe/rushcliffe_boundary.gpkg")
# Confirm the boundary uses the expected projected CRS and district code.
assert boundary.crs is not None and boundary.crs.to_epsg() == 27700
assert len(boundary) == 1 and boundary["LAD25CD"].iloc[0] == "E07000176"

# Convert the boundary to latitude and longitude for H3 cell selection.
boundary_wgs84 = boundary.to_crs(epsg=4326)
boundary_geometry = boundary_wgs84.geometry.iloc[0]
# Retain the projected district geometry for area and coverage QA.
district_geometry = boundary.geometry.iloc[0]

# Convert the study area to the H3 shape format.
h3_boundary = h3.geo_to_h3shape(boundary_geometry)
# Include every resolution-10 hexagon that overlaps any part of Rushcliffe.
h3_ids = sorted(
    h3.h3shape_to_cells_experimental(h3_boundary, res=10, contain="overlap")
)
# Convert each H3 boundary from (latitude, longitude) to polygon (x, y) order.
h3_geometries = [
    Polygon([(longitude, latitude) for latitude, longitude in h3.cell_to_boundary(h3_id)])
    for h3_id in h3_ids
]
# Keep the native H3 IDs and full hexagons in WGS 84 without clipping.
h3_grid = gpd.GeoDataFrame(
    {"h3_id": h3_ids}, geometry=h3_geometries, crs="EPSG:4326"
)

# Project complete cells to British National Grid to calculate square-metre areas.
h3_projected = h3_grid.to_crs(epsg=27700)
h3_grid["cell_area_m2"] = h3_projected.geometry.area
# Find each cell's projected geometric centre and convert it to latitude/longitude.
h3_centres = gpd.GeoSeries(
    h3_projected.geometry.centroid, crs="EPSG:27700"
).to_crs(epsg=4326)
h3_grid["centre_latitude"] = h3_centres.y
h3_grid["centre_longitude"] = h3_centres.x

# Check that the grid contains cells, unique IDs, valid polygons, and the right CRS.
assert len(h3_grid) > 0
assert h3_grid["h3_id"].is_unique
assert h3_grid.crs is not None and h3_grid.crs.to_epsg() == 4326
assert h3_projected.geometry.is_valid.all()
assert not h3_projected.geometry.is_empty.any()
# Check that each selected full hexagon intersects the district.
all_cells_intersect = h3_projected.geometry.intersects(district_geometry).all()
assert all_cells_intersect
# Confirm the union of complete hexagons covers the whole Rushcliffe boundary.
h3_union = h3_projected.geometry.union_all()
uncovered_area_m2 = district_geometry.difference(h3_union).area
district_is_covered = uncovered_area_m2 < 1.0
assert district_is_covered

# Print the H3 count, geometry checks, coverage result, and cell-area summary.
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

# Create the output folder beside this script if it does not already exist.
output_folder = Path("Study_Area/rushcliffe_hex")
output_folder.mkdir(parents=True, exist_ok=True)
# Save complete H3 cells and their native IDs beside this script.
h3_grid.to_file(output_folder / "rushcliffe_h3.geojson", driver="GeoJSON", index=False)
# Save H3 IDs, centre coordinates, and cell areas as CSV.
h3_grid[["h3_id", "centre_latitude", "centre_longitude", "cell_area_m2"]].to_csv(
    output_folder / "rushcliffe_h3.csv", index=False
)

# Save the complete H3 cells and native IDs as a local GeoPackage.
h3_file = output_folder / "rushcliffe_h3.gpkg"
h3_grid.to_file(h3_file, layer="rushcliffe_h3", driver="GPKG", index=False)
# Read the GeoPackage back to check that the local copy preserved attributes and geometry.
saved_h3 = gpd.read_file(h3_file, layer="rushcliffe_h3")
assert saved_h3.drop(columns="geometry").equals(h3_grid.drop(columns="geometry"))
assert saved_h3.geometry.geom_equals(h3_grid.geometry).all()

# Copy the checked GeoPackage to the shared folder used by the HTML map generator.
processed_folder = Path("sources/processed_layers")
processed_folder.mkdir(parents=True, exist_ok=True)
processed_h3_file = processed_folder / "rushcliffe_h3.gpkg"
copy2(h3_file, processed_h3_file)
# Check that the mapped copy matches the local GeoPackage.
processed_h3 = gpd.read_file(processed_h3_file, layer="rushcliffe_h3")
assert processed_h3.drop(columns="geometry").equals(saved_h3.drop(columns="geometry"))
assert processed_h3.geometry.geom_equals(saved_h3.geometry).all()
print(f"Saved H3 GeoJSON, CSV, and GeoPackage beside the script: {output_folder}")
print(f"Verified map copy: {processed_h3_file}")