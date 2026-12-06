"""Save a WGS 84 bounding box around the existing full H3 grid for API calls.

Inputs: unchanged saved resolution-9 H3 GeoPackage.
Outputs: reusable EPSG:4326 search geometry in 01_study_area/outputs/.
"""

import geopandas as gpd
from shapely.geometry import box


# 1. Load the shared inputs; run Python scripts from the repository root.
grid = gpd.read_file("01_study_area/rushcliffe_hex/rushcliffe_h3.gpkg").to_crs(4326)
# 2. Validate the original IDs and inputs before calculating measures.
assert len(grid) > 0 and grid["h3_id"].is_unique
assert grid.geometry.notna().all() and grid.geometry.is_valid.all()
assert not grid.geometry.is_empty.any()

# Enclose every full cell, including the parts outside Rushcliffe.
west, south, east, north = grid.total_bounds
bbox = box(west, south, east, north)
assert bbox.is_valid and not bbox.is_empty
assert grid.geometry.covered_by(bbox).all()
output = "01_study_area/outputs/api_call_bbox.geojson"
# 3. Save results and retain the existing read-back/consistency checks.
gpd.GeoDataFrame({"name": ["Rushcliffe H3 API bounding box"]},
                 geometry=[bbox], crs=4326).to_file(output, driver="GeoJSON", index=False)
saved = gpd.read_file(output)
assert saved.crs.to_epsg() == 4326 and saved.geometry.is_valid.all()
assert saved.geometry.iloc[0].equals_exact(bbox, tolerance=1e-12)
print(f"{len(grid):,} unchanged H3 cells; valid bounding box in EPSG:4326")
print(f"west={west:.9f}, south={south:.9f}, east={east:.9f}, north={north:.9f}")
print(f"Saved {output}. Filter collected features against api_call_boundary.geojson.")
