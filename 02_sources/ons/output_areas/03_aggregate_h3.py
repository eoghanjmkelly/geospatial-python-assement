"""Save Output Area/H3 overlap fractions for transparent Census area allocation.

Inputs: checked Output Areas and original full H3 cells.
Outputs: full-OA overlap fractions and H3 coverage percentages for later allocation.
"""

from pathlib import Path

import geopandas as gpd
import pandas as pd


# 1. Load the shared inputs; run Python scripts from the repository root.
folder = Path("02_sources/ons/output_areas")
areas = gpd.read_file(folder / "output_areas_checked.gpkg").to_crs(27700)
grid = gpd.read_file("01_study_area/rushcliffe_hex/rushcliffe_h3.gpkg").to_crs(27700)
# 2. Validate the original IDs and inputs before calculating measures.
assert areas.CODE.is_unique and grid.h3_id.is_unique
assert areas.is_valid.all() and grid.is_valid.all()
areas["oa_area_m2"] = areas.geometry.area
overlaps = gpd.overlay(grid[["h3_id", "geometry"]], areas[["CODE", "oa_area_m2", "geometry"]],
                      how="intersection", keep_geom_type=True, make_valid=False)
overlaps["overlap_area_m2"] = overlaps.geometry.area
assert overlaps.overlap_area_m2.gt(0).all()
overlaps["oa_fraction"] = overlaps.overlap_area_m2 / overlaps.oa_area_m2
assert overlaps.oa_fraction.between(0, 1 + 1e-8).all()
# Full OA areas remain denominators: only the appropriate share of a border OA is allocated.
fractions = overlaps.groupby("CODE").oa_fraction.sum()
assert fractions.le(1 + 1e-8).all()
lookup = overlaps[["h3_id", "CODE", "overlap_area_m2", "oa_area_m2", "oa_fraction"]]
# 3. Save results and retain the existing read-back/consistency checks.
lookup.to_csv(folder / "h3_oa_intersections.csv", index=False)
features = grid[["h3_id"]].copy()
features["oa_overlap_count"] = features.h3_id.map(lookup.groupby("h3_id").CODE.nunique()).fillna(0).astype(int)
covered = lookup.groupby("h3_id").overlap_area_m2.sum()
features["oa_coverage_pct"] = 100 * features.h3_id.map(covered).fillna(0) / grid.geometry.area
assert features.oa_coverage_pct.between(99.999, 100.001).all()
assert abs(lookup.overlap_area_m2.sum() - grid.geometry.area.sum()) < 1
features.to_csv(folder / "h3_features.csv", index=False)
saved = pd.read_csv(folder / "h3_features.csv")
assert saved.h3_id.tolist() == grid.h3_id.tolist() and not saved.isna().any().any()
print(f"Saved {len(lookup):,} OA/H3 intersections and {len(saved):,} H3 geography coverage rows.")
print(f"OA coverage range {saved.oa_coverage_pct.min():.6f}–{saved.oa_coverage_pct.max():.6f}%.")
