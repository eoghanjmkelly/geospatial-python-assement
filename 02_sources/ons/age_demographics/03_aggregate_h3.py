"""Estimate all age bands in H3 cells, then calculate percentages from estimated counts.

Inputs: checked 2021 OA counts and shared OA-to-H3 overlap fractions.
Outputs: fractional H3 population/household or age estimates; percentages are
counts-first ratios.
"""

from pathlib import Path

import geopandas as gpd
import pandas as pd


# 1. Load the shared inputs; run Python scripts from the repository root.
folder = Path("02_sources/ons/age_demographics")
counts = pd.read_csv(folder / "oa_age_checked.csv")
bands = pd.read_csv(folder / "age_band_definitions.csv")
overlaps = pd.read_csv("02_sources/ons/output_areas/h3_oa_intersections.csv")
coverage = pd.read_csv("02_sources/ons/output_areas/h3_features.csv").set_index("h3_id").oa_coverage_pct
grid = gpd.read_file("01_study_area/rushcliffe_hex/rushcliffe_h3.gpkg")
# 2. Validate the original IDs and inputs before calculating measures.
assert counts.CODE.is_unique and grid.h3_id.notna().all() and grid.h3_id.is_unique
assert overlaps.oa_fraction.between(0, 1 + 1e-8).all()
assert overlaps.groupby("CODE").oa_fraction.sum().le(1 + 1e-8).all()
allocation = overlaps.merge(counts, on="CODE", how="left", validate="many_to_one")
count_columns = [column for column in counts if column.endswith("_count")]
assert allocation[count_columns].notna().all().all()
features = grid[["h3_id"]].copy()
features["age_area_coverage_pct"] = features.h3_id.map(coverage)
complete = features.age_area_coverage_pct.ge(99.999)
# Use exactly the existing uniform-within-OA area allocation, retaining fractional estimates.
for column in count_columns:
    allocated = allocation[column] * allocation.oa_fraction
    estimates = allocated.groupby(allocation.h3_id).sum(min_count=1)
    assert abs(estimates.sum() - allocated.sum()) < 1e-6
    features[column.removesuffix("_count") + "_estimate"] = features.h3_id.map(estimates).where(complete)

# The six requested summary groups partition the five-year age bands without overlap.
groups = [("0_14", 0, 14), ("15_19", 15, 19), ("20_34", 20, 34),
          ("35_49", 35, 49), ("50_64", 50, 64), ("65_plus", 65, float("inf"))]
used_bands = []
for group, lower, upper in groups:
    included = bands.loc[bands.lower_age.between(lower, upper), "field"].tolist()
    assert included
    used_bands.extend(included)
    features[f"age_{group}_estimate"] = features[[field + "_estimate" for field in included]].sum(axis=1, min_count=len(included))
assert len(used_bands) == len(set(used_bands)) == len(bands)
assert set(used_bands) == set(bands.field)

# Divide estimated counts, never average OA percentages. Zero population has no defined percentage.
denominator = features.age_total_population_estimate.where(features.age_total_population_estimate.gt(0))
estimate_columns = [column for column in features if column.endswith("_estimate") and column != "age_total_population_estimate"]
for column in estimate_columns:
    percentage = column.removesuffix("_estimate") + "_pct"
    features[percentage] = features[column] / denominator * 100
    assert features[percentage].dropna().between(0, 100 + 1e-8).all()
    assert features.loc[features.age_total_population_estimate.eq(0), percentage].isna().all()
assert features.filter(regex="_estimate$").stack().ge(0).all()
assert features.h3_id.tolist() == grid.h3_id.tolist() and features.h3_id.is_unique
# 3. Save results and retain the existing read-back/consistency checks.
features.to_csv(folder / "h3_features.csv", index=False)
saved = pd.read_csv(folder / "h3_features.csv")
assert saved.h3_id.tolist() == grid.h3_id.tolist()
print(f"Saved {len(saved):,} cells and {len(saved.columns)-1} age variables; "
      f"missing totals {saved.age_total_population_estimate.isna().sum()}; zero-population cells {saved.age_total_population_estimate.eq(0).sum()}.")
print("Age 20–34 percentage range:", saved.age_20_34_pct.min(), saved.age_20_34_pct.max())
print("2021 area-weighted contextual estimates, not observed H3/UPRN ages or evidence of housing need.")
