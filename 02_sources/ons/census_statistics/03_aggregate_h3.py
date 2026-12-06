"""Estimate Census counts in full H3 cells by transparent Output Area overlap fractions.

Inputs: checked 2021 OA counts and shared OA-to-H3 overlap fractions.
Outputs: fractional H3 population/household or age estimates; percentages are
counts-first ratios.
"""

from pathlib import Path

import geopandas as gpd
import pandas as pd


# 1. Load the shared inputs; run Python scripts from the repository root.
folder = Path("02_sources/ons/census_statistics")
statistics = pd.read_csv(folder / "oa_census.csv")
overlaps = pd.read_csv("02_sources/ons/output_areas/h3_oa_intersections.csv")
coverage = pd.read_csv("02_sources/ons/output_areas/h3_features.csv").set_index("h3_id").oa_coverage_pct
grid = gpd.read_file("01_study_area/rushcliffe_hex/rushcliffe_h3.gpkg").to_crs(27700)
# 2. Validate the original IDs and inputs before calculating measures.
assert statistics.CODE.is_unique and grid.h3_id.is_unique
assert overlaps.oa_fraction.between(0, 1 + 1e-8).all()
allocation = overlaps.merge(statistics, on="CODE", how="left", validate="many_to_one")
assert allocation[["population_2021", "households_2021"]].notna().all().all()
features = grid[["h3_id"]].copy()
features["census_area_coverage_pct"] = features.h3_id.map(coverage)
for source_variable, estimate_variable in [("population_2021", "population_estimate"),
                                            ("households_2021", "households_estimate")]:
    # Uniform density within each OA is an assumption, especially weak in rural areas.
    # Do not distribute these estimates to individual UPRNs or round them into observed counts.
    allocation["allocated"] = allocation[source_variable] * allocation.oa_fraction
    estimates = allocation.groupby("h3_id").allocated.sum(min_count=1)
    features[estimate_variable] = features.h3_id.map(estimates).where(features.census_area_coverage_pct >= 99.999)
    assert abs(estimates.sum() - allocation.allocated.sum()) < 1e-6
    assert features[estimate_variable].dropna().ge(0).all()
features["population_density_per_km2"] = features.population_estimate / (grid.geometry.area / 1_000_000)
assert len(features) == len(grid) and features.h3_id.is_unique
assert features.census_area_coverage_pct.notna().all()
# 3. Save results and retain the existing read-back/consistency checks.
features.to_csv(folder / "h3_features.csv", index=False)
saved = pd.read_csv(folder / "h3_features.csv")
assert saved.h3_id.tolist() == grid.h3_id.tolist()
assert saved.population_estimate.isna().sum() == features.population_estimate.isna().sum()
print(f"Saved {len(saved):,} H3 rows; missing population estimates: {saved.population_estimate.isna().sum()}.")
print(f"Allocated population {saved.population_estimate.sum():,.2f}; households {saved.households_estimate.sum():,.2f}.")
print("These are 2021 area-weighted estimates, not observed cell/UPRN counts; no UPRN weighting or suitability score is used.")
