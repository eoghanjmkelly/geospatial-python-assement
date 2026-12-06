"""Find the nearest mapped constraint in ordinary H3 neighbour steps.

Inputs: existing H3 IDs, source coverage/counts and available external context.
Outputs: one CSV in 03_proximity_calculations/outputs/; distances are H3 steps, not
metres or time.
"""

from collections import deque
from pathlib import Path

import geopandas as gpd
import h3
import pandas as pd
from shapely import relate_pattern
from shapely.geometry import Polygon


# 1. Load the shared inputs; run Python scripts from the repository root.
grid = gpd.read_file("01_study_area/rushcliffe_hex/rushcliffe_h3.gpkg")
# 2. Validate the original IDs and inputs before calculating measures.
assert grid.h3_id.notna().all() and grid.h3_id.is_unique
assert all(h3.is_valid_cell(cell) and h3.get_resolution(cell) == 9 for cell in grid.h3_id)
original_ids = set(grid.h3_id)
result = grid[["h3_id"]].copy()
bbox = gpd.read_file("01_study_area/outputs/api_call_bbox.geojson").to_crs(4326)
assert len(bbox) == 1 and bbox.geometry.is_valid.all()
outside_ids = sorted(set(h3.h3shape_to_cells_experimental(
    h3.geo_to_h3shape(bbox.geometry.iloc[0]), res=9, contain="overlap",
)) - original_ids)
# Only temporary outside neighbours need geometry; the saved H3 grid is untouched.
outside = gpd.GeoDataFrame({"h3_id": outside_ids}, geometry=[
    Polygon([(longitude, latitude) for latitude, longitude in h3.cell_to_boundary(cell)])
    for cell in outside_ids
], crs=4326)

# Explicitly select spatial constraints: Census and Output Area statistics are excluded.
constraints = [
    ("green_belt", "planning_data/green_belt", "green_belt_area_m2", "green_belt_checked.gpkg"),
    ("flood_zone_2", "environment_agency/flood_zone_2", "flood_zone_2_area_m2", "flood_zone_2_checked.gpkg"),
    ("flood_zone_3", "environment_agency/flood_zone_3", "flood_zone_3_area_m2", "flood_zone_3_checked.gpkg"),
    ("conservation_area", "planning_data/conservation_areas", "conservation_area_area_m2", "conservation_area_checked.gpkg"),
]
for name, relative_folder, coverage_field, checked_filename in constraints:
    folder = Path("02_sources") / relative_folder
    column = f"{name}_steps"
    result[column] = pd.Series(pd.NA, index=result.index, dtype="Int64")
    if not (folder / "h3_features.csv").exists():
        print(f"{name}: unavailable coverage CSV; {len(grid):,} null distances.")
        continue
    coverage = pd.read_csv(folder / "h3_features.csv", dtype={"h3_id": str})
    assert coverage.h3_id.notna().all() and coverage.h3_id.is_unique
    assert original_ids.issubset(set(coverage.h3_id)), f"{name}: missing original IDs."
    assert coverage[coverage_field].notna().all() and coverage[coverage_field].ge(0).all()
    assert all(h3.is_valid_cell(cell) and h3.get_resolution(cell) == 9 for cell in coverage.h3_id)
    seeds = set(coverage.loc[coverage[coverage_field].gt(0), "h3_id"])
    original_seeds = seeds & original_ids

    # The planning raw pages already passed geometry QA before spatial filtering.
    # Reuse all their bounding-box matches, including features wholly outside the saved grid.
    # Flood raw pages have topology errors: use the corrected full checked polygons instead.
    context_files = [folder / checked_filename]
    if name in ("green_belt", "conservation_area"):
        context_files = sorted((folder / "raw").glob("page_*.geojson")) or context_files
    for path in context_files:
        if not path.exists():
            print(f"{name}: no {path.name}; outside-grid geometry unavailable.")
            continue
        polygons = gpd.read_file(path)
        assert polygons.crs is not None
        assert polygons.geometry.notna().all() and polygons.geometry.is_valid.all()
        assert not polygons.geometry.is_empty.any()
        # Keep detailed source polygons in their validated native CRS; project the simple cells.
        matches = gpd.sjoin(outside.to_crs(polygons.crs), polygons[["geometry"]], predicate="intersects")
        # Polygon interiors must overlap, matching positive area coverage rather than a boundary touch.
        covered = relate_pattern(matches.geometry.to_numpy(),
                                 polygons.geometry.loc[matches.index_right].to_numpy(), "T********")
        seeds.update(matches.loc[covered, "h3_id"])

    # All seeds start at zero. Each queue expansion crosses one H3 edge.
    # Search is not confined to the district/grid: paths can cross its concave boundary.
    distances = dict.fromkeys(seeds, 0)
    queue = deque(sorted(seeds))
    remaining = original_ids - seeds
    while queue and remaining:
        cell = queue.popleft()
        for neighbour in h3.grid_disk(cell, 1):
            if neighbour not in distances:
                distances[neighbour] = distances[cell] + 1
                queue.append(neighbour)
                remaining.discard(neighbour)
    result[column] = result.h3_id.map(distances).astype("Int64")
    assert set(result.loc[result[column].eq(0), "h3_id"]) == original_seeds
    assert result[column].dropna().ge(0).all()
    print(f"{name}: {len(original_seeds):,} original seeds; {len(seeds - original_ids):,} outside-grid seeds; "
          f"{result[column].isna().sum():,} null/unreachable; maximum {result[column].max()} steps.")

assert result.h3_id.tolist() == grid.h3_id.tolist() and result.h3_id.is_unique
output = Path("03_proximity_calculations/outputs/spatial_proximity.csv")
output.parent.mkdir(parents=True, exist_ok=True)
# 3. Save results and retain the existing read-back/consistency checks.
result.to_csv(output, index=False)
assert pd.read_csv(output).h3_id.tolist() == grid.h3_id.tolist()
print(f"Saved {len(result):,} cells and {len(result.columns) - 1} variables to {output}.")
print("Nearest mapped features only. Beyond the collected extent, closer uncollected features cannot be ruled out.")
