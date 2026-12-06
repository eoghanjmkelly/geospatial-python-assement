"""Dissolve the existing full H3 cells into one reusable API search boundary.

Inputs: unchanged saved resolution-9 H3 GeoPackage.
Outputs: reusable EPSG:4326 search geometry in 01_study_area/outputs/.
"""

from pathlib import Path

import geopandas as gpd


# Use the saved cells, including the parts outside the administrative boundary.
# 1. Load the shared inputs; run Python scripts from the repository root.
grid = gpd.read_file("01_study_area/rushcliffe_hex/rushcliffe_h3.gpkg")
# 2. Validate the original IDs and inputs before calculating measures.
assert grid.crs is not None
assert len(grid) > 0 and grid["h3_id"].notna().all() and grid["h3_id"].is_unique
assert not grid.geometry.isna().any() and not grid.geometry.is_empty.any()
assert grid.geometry.is_valid.all()
grid = grid.to_crs(epsg=4326)

# Union removes shared cell edges; there is no clipping or simplification.
full_extent = grid.geometry.union_all()
assert full_extent.is_valid and not full_extent.is_empty
assert full_extent.geom_type in ("Polygon", "MultiPolygon")
assert grid.geometry.covered_by(full_extent).all()
api_boundary = gpd.GeoDataFrame(
    {"name": ["Full Rushcliffe H3 extent"], "h3_cell_count": [len(grid)]},
    geometry=[full_extent], crs="EPSG:4326",
)

output = Path("01_study_area/outputs/api_call_boundary.geojson")
# 3. Save results and retain the existing read-back/consistency checks.
api_boundary.to_file(output, driver="GeoJSON", index=False)
saved = gpd.read_file(output)
assert saved.crs.to_epsg() == 4326 and len(saved) == 1
# GeoJSON decimal serialisation can change the last floating-point digit.
assert saved.geometry.iloc[0].equals_exact(full_extent, tolerance=1e-12)
assert saved.geometry.is_valid.all() and not saved.geometry.is_empty.any()
print(f"API boundary: {len(grid):,} original cells; {full_extent.geom_type}; valid and non-empty")
print(f"Bounds (west, south, east, north): {tuple(saved.total_bounds)}")
print(f"Full cell area: {api_boundary.to_crs(27700).geometry.area.sum():,.2f} m²")
print(f"Saved {output}")
