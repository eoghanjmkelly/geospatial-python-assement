"""Generate and quality-check complete Geohash cells for Rushcliffe."""

# Create the output folder and explicit repository-root-relative file paths.
from pathlib import Path
from shutil import copy2

# Read vector data and transform geometries between the required CRSs.
import geopandas as gpd
# Convert Geohash IDs to polygons and find cells overlapping the boundary.
from polygon_geohasher.polygon_geohasher import geohash_to_polygon, polygon_to_geohashes


# Load the existing, validated Rushcliffe boundary without downloading it again.
boundary = gpd.read_file("Study_Area/rushcliffe/rushcliffe_boundary.gpkg")
# Confirm the supplied boundary has its documented British National Grid CRS.
assert boundary.crs is not None and boundary.crs.to_epsg() == 27700
# Confirm the file contains only the expected Rushcliffe district.
assert len(boundary) == 1 and boundary["LAD25CD"].iloc[0] == "E07000176"

# Convert a copy to longitude and latitude for Geohash cell selection.
boundary_wgs84 = boundary.to_crs(epsg=4326)
# Keep the Rushcliffe polygon for the Geohash coverage method.
boundary_geometry = boundary_wgs84.geometry.iloc[0]
# Keep the projected study-area geometry for metric QA calculations.
district_geometry = boundary.geometry.iloc[0]

# Generate all Geohash IDs that overlap the boundary at precision 7.
geohash_ids = sorted(
    polygon_to_geohashes(boundary_geometry, precision=7, inner=False)
)
# Convert each ID to its complete rectangular cell geometry without clipping.
geohash_geometries = [geohash_to_polygon(geohash_id) for geohash_id in geohash_ids]
# Store native Geohash IDs and complete cells in a WGS 84 GeoDataFrame.
geohash_grid = gpd.GeoDataFrame(
    {"geohash_id": geohash_ids}, geometry=geohash_geometries, crs="EPSG:4326"
)

# Project full Geohash cells to British National Grid for metric calculations.
geohash_projected = geohash_grid.to_crs(epsg=27700)

# Calculate each complete Geohash cell's area in square metres.
geohash_grid["cell_area_m2"] = geohash_projected.geometry.area
# Find each Geohash cell's projected geometric centre and convert it to WGS 84.
geohash_centres = gpd.GeoSeries(
    geohash_projected.geometry.centroid, crs="EPSG:27700"
).to_crs(epsg=4326)
# Store centre coordinates as latitude and longitude columns for the CSV.
geohash_grid["centre_latitude"] = geohash_centres.y
geohash_grid["centre_longitude"] = geohash_centres.x

# Check counts, IDs, CRS, geometries, cell areas, intersections, and coverage.
cell_areas = geohash_projected.geometry.area
assert len(geohash_grid) > 0
assert geohash_grid["geohash_id"].is_unique
assert geohash_grid.crs is not None and geohash_grid.crs.to_epsg() == 4326
assert geohash_projected.geometry.is_valid.all()
assert not geohash_projected.geometry.is_empty.any()
all_cells_intersect = geohash_projected.geometry.intersects(district_geometry).all()
assert all_cells_intersect
cell_union = geohash_projected.geometry.union_all()
uncovered_area_m2 = district_geometry.difference(cell_union).area
district_is_covered = uncovered_area_m2 < 1.0
assert district_is_covered
print(f"Geohash cells: {len(geohash_grid)}; unique IDs: {geohash_grid['geohash_id'].nunique()}")
print(
    f"CRS: {geohash_grid.crs}; valid: {geohash_projected.geometry.is_valid.sum()}; "
    f"empty: {geohash_projected.geometry.is_empty.sum()}"
)
print(f"All selected cells intersect Rushcliffe: {all_cells_intersect}")
print(f"District covered: {district_is_covered}; uncovered area: {uncovered_area_m2:.6f} m²")
print(
    f"Cell area (m²): min {cell_areas.min():,.2f}; "
    f"max {cell_areas.max():,.2f}; mean {cell_areas.mean():,.2f}"
)

# Create the output folder beside this script if it does not already exist.
output_folder = Path("Study_Area/rushcliffe_grid")
output_folder.mkdir(parents=True, exist_ok=True)

# Save complete Geohash cells and their native IDs beside this script.
geohash_grid.to_file(
    output_folder / "rushcliffe_geohash.geojson", driver="GeoJSON", index=False
)
# Save Geohash IDs, centres, and square-metre cell areas as CSV.
geohash_grid[
    ["geohash_id", "centre_latitude", "centre_longitude", "cell_area_m2"]
].to_csv(output_folder / "rushcliffe_geohash.csv", index=False)

# Save the complete Geohash cells and native IDs as a local GeoPackage.
geohash_file = output_folder / "rushcliffe_geohash.gpkg"
geohash_grid.to_file(geohash_file, layer="rushcliffe_geohash", driver="GPKG", index=False)
# Read the GeoPackage back to check that the local copy preserved attributes and geometry.
saved_geohash = gpd.read_file(geohash_file, layer="rushcliffe_geohash")
assert saved_geohash.drop(columns="geometry").equals(geohash_grid.drop(columns="geometry"))
assert saved_geohash.geometry.geom_equals(geohash_grid.geometry).all()

# Copy the checked GeoPackage to the shared folder used by the HTML map generator.
processed_folder = Path("sources/processed_layers")
processed_folder.mkdir(parents=True, exist_ok=True)
processed_geohash_file = processed_folder / "rushcliffe_geohash.gpkg"
copy2(geohash_file, processed_geohash_file)
# Check that the mapped copy matches the local GeoPackage.
processed_geohash = gpd.read_file(processed_geohash_file, layer="rushcliffe_geohash")
assert processed_geohash.drop(columns="geometry").equals(saved_geohash.drop(columns="geometry"))
assert processed_geohash.geometry.geom_equals(saved_geohash.geometry).all()
print(f"Saved Geohash GeoJSON, CSV, and GeoPackage beside the script: {output_folder}")
print(f"Verified map copy: {processed_geohash_file}")