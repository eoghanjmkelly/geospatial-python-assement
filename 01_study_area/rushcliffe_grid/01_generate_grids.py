"""Generate and quality-check complete Geohash cells for Rushcliffe.

Inputs: checked district boundary; optional Geohash comparison, unused by the H3 model.
Outputs: full Geohash cells, centre coordinates and m² areas.
"""

from pathlib import Path
from shutil import copy2

import geopandas as gpd
from polygon_geohasher.polygon_geohasher import geohash_to_polygon, polygon_to_geohashes


# 1. Load the shared inputs; run Python scripts from the repository root.
boundary = gpd.read_file("01_study_area/rushcliffe/rushcliffe_boundary.gpkg")
# 2. Validate the original IDs and inputs before calculating measures.
assert boundary.crs is not None and boundary.crs.to_epsg() == 27700
assert len(boundary) == 1 and boundary["LAD25CD"].iloc[0] == "E07000176"

boundary_wgs84 = boundary.to_crs(epsg=4326)
boundary_geometry = boundary_wgs84.geometry.iloc[0]
district_geometry = boundary.geometry.iloc[0]

# This optional comparison uses complete precision-7 rectangles, not the model grid.
geohash_ids = sorted(
    polygon_to_geohashes(boundary_geometry, precision=7, inner=False)
)
geohash_geometries = [geohash_to_polygon(geohash_id) for geohash_id in geohash_ids]
geohash_grid = gpd.GeoDataFrame(
    {"geohash_id": geohash_ids}, geometry=geohash_geometries, crs="EPSG:4326"
)

geohash_projected = geohash_grid.to_crs(epsg=27700)

geohash_grid["cell_area_m2"] = geohash_projected.geometry.area
geohash_centres = gpd.GeoSeries(
    geohash_projected.geometry.centroid, crs="EPSG:27700"
).to_crs(epsg=4326)
geohash_grid["centre_latitude"] = geohash_centres.y
geohash_grid["centre_longitude"] = geohash_centres.x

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

output_folder = Path("01_study_area/rushcliffe_grid")
output_folder.mkdir(parents=True, exist_ok=True)

# 3. Save results and retain the existing read-back/consistency checks.
geohash_grid.to_file(
    output_folder / "rushcliffe_geohash.geojson", driver="GeoJSON", index=False
)
geohash_grid[
    ["geohash_id", "centre_latitude", "centre_longitude", "cell_area_m2"]
].to_csv(output_folder / "rushcliffe_geohash.csv", index=False)

geohash_file = output_folder / "rushcliffe_geohash.gpkg"
geohash_grid.to_file(geohash_file, layer="rushcliffe_geohash", driver="GPKG", index=False)
saved_geohash = gpd.read_file(geohash_file, layer="rushcliffe_geohash")
assert saved_geohash.drop(columns="geometry").equals(geohash_grid.drop(columns="geometry"))
assert saved_geohash.geometry.geom_equals(geohash_grid.geometry).all()

processed_folder = Path("02_sources/processed_layers")
processed_folder.mkdir(parents=True, exist_ok=True)
processed_geohash_file = processed_folder / "rushcliffe_geohash.gpkg"
copy2(geohash_file, processed_geohash_file)
processed_geohash = gpd.read_file(processed_geohash_file, layer="rushcliffe_geohash")
assert processed_geohash.drop(columns="geometry").equals(saved_geohash.drop(columns="geometry"))
assert processed_geohash.geometry.geom_equals(saved_geohash.geometry).all()
print(f"Saved Geohash GeoJSON, CSV, and GeoPackage beside the script: {output_folder}")
print(f"Verified map copy: {processed_geohash_file}")
