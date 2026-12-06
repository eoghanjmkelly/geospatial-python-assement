"""Measure unique mapped Flood Zone 3 coverage within each existing full H3 cell.

Inputs: checked constraint polygons and original full H3 cells.
Outputs: h3_features.csv with unique coverage in m² and percent of each full cell.
"""

from pathlib import Path

import geopandas as gpd
import pandas as pd
from shapely.geometry import box


# 1. Load the shared inputs; run Python scripts from the repository root.
folder = Path("02_sources/environment_agency/flood_zone_3")
constraints = gpd.read_file(folder / "flood_zone_3_checked.gpkg").to_crs(27700)
grid = gpd.read_file("01_study_area/rushcliffe_hex/rushcliffe_h3.gpkg").to_crs(27700)
# 2. Validate the original IDs and inputs before calculating measures.
assert len(constraints) > 0 and len(grid) > 0
assert grid["h3_id"].notna().all() and grid["h3_id"].is_unique
for data in (grid, constraints):
    assert data.geometry.notna().all() and not data.geometry.is_empty.any()
    assert data.geometry.is_valid.all()
    assert data.geom_type.isin(["Polygon", "MultiPolygon"]).all()

# Trim only a temporary constraint copy to the cell bounds to avoid processing distant river polygons.
# The checked source polygons and full H3 cells remain unchanged.
constraints = gpd.clip(constraints, box(*grid.total_bounds), keep_geom_type=True)
assert constraints.geometry.is_valid.all()
# Union removes double counting; separate polygon parts let the spatial index work efficiently.
constraint_union = constraints.geometry.union_all()
unique_constraint = gpd.GeoDataFrame(geometry=[constraint_union], crs=27700).explode(ignore_index=True)
assert unique_constraint.geometry.is_valid.all()
overlap_m2 = constraints.geometry.area.sum() - unique_constraint.geometry.area.sum()
print(f"Overlapping source area counted once: {overlap_m2:,.2f} m²")
# Boundary-only touches have zero area. Do not silently repair geometries in overlay.
intersections = gpd.overlay(grid[["h3_id", "geometry"]], unique_constraint,
                           how="intersection", keep_geom_type=True, make_valid=False)
covered_area = intersections.geometry.area.groupby(intersections["h3_id"]).sum()
features = grid[["h3_id"]].copy()
# Zero means no coverage in this API snapshot, not independently verified absence.
features["flood_zone_3_area_m2"] = features["h3_id"].map(covered_area).fillna(0.0)
cell_areas = grid.geometry.area
assert (cell_areas > 0).all()
features["flood_zone_3_pct"] = 100 * features["flood_zone_3_area_m2"] / cell_areas
assert features["flood_zone_3_area_m2"].ge(0).all()
assert (features["flood_zone_3_area_m2"] <= cell_areas + 0.01).all()
assert features["flood_zone_3_pct"].between(0, 100 + 1e-8).all()
assert not features.isna().any().any() and len(features) == len(grid)

# Independently reconcile summed cell areas with the full study-area intersection.
expected_area = grid.geometry.union_all().intersection(constraint_union).area
assert abs(features["flood_zone_3_area_m2"].sum() - expected_area) < 0.1
output = folder / "h3_features.csv"
# 3. Save results and retain the existing read-back/consistency checks.
features.to_csv(output, index=False)
saved = pd.read_csv(output, dtype={"h3_id": str})
assert saved["h3_id"].tolist() == grid["h3_id"].tolist()
assert saved["h3_id"].is_unique and not saved.isna().any().any()
assert abs(saved["flood_zone_3_area_m2"].sum() - expected_area) < 0.1
print(f"Saved {len(saved):,} H3 rows; {(saved.flood_zone_3_area_m2 > 0).sum():,} cells with mapped Flood Zone 3.")
print(f"Total unique coverage: {expected_area:,.2f} m²; percentage range: "
      f"{saved.flood_zone_3_pct.min():.6f}–{saved.flood_zone_3_pct.max():.6f}%")
print(f"Saved {output}; source snapshot limitations apply to all zero values.")
