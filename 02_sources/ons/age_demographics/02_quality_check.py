"""Check all TS007A five-year counts and their match to existing Output Areas.

Inputs: this dataset's retained source records and the saved study-area footprint.
Outputs: checked GeoPackage, explicit QA/exclusion evidence and verified source-map
copy.
"""

from pathlib import Path
from shutil import copy2

import geopandas as gpd
import pandas as pd


# 1. Load the shared inputs; run Python scripts from the repository root.
folder = Path("02_sources/ons/age_demographics")
data = pd.read_csv(folder / "oa_age_collected.csv", dtype={"geography code": str})
areas = gpd.read_file("02_sources/ons/output_areas/output_areas_checked.gpkg")
# 2. Check records before accepting geometry or interpreting missing values.
assert data["geography code"].notna().all() and data["geography code"].is_unique
assert data.date.eq(2021).all() and data.geography.eq(data["geography code"]).all()
assert set(data["geography code"]) == set(areas.CODE)
bands = [("0_4", "Age: Aged 4 years and under", 0, 4)]
bands += [(f"{lower}_{lower+4}", f"Age: Aged {lower} to {lower+4} years", lower, lower+4) for lower in range(5, 85, 5)]
bands += [("85_plus", "Age: Aged 85 years and over", 85, None)]
assert {column for column in data if column.startswith("Age: Aged")} == {band[1] for band in bands}
numeric_columns = ["Age: Total"] + [band[1] for band in bands]
data[numeric_columns] = data[numeric_columns].apply(pd.to_numeric, errors="raise")
assert data[numeric_columns].notna().all().all() and data[numeric_columns].ge(0).all().all()
assert data[numeric_columns].mod(1).eq(0).all().all()

# Keep all published values. Report within-table reconciliation and the separate TS001 comparison.
audit = data[["geography code", "Age: Total"]].rename(columns={"geography code": "CODE", "Age: Total": "ts007a_total"})
audit["sum_age_bands"] = data[[band[1] for band in bands]].sum(axis=1)
audit["band_total_difference"] = audit.sum_age_bands - audit.ts007a_total
population = pd.read_csv("02_sources/ons/census_statistics/oa_census.csv")
audit = audit.merge(population[["CODE", "population_2021"]], on="CODE", how="left", validate="one_to_one")
assert audit.population_2021.notna().all()
audit["ts001_difference"] = audit.ts007a_total - audit.population_2021
# 3. Save results and retain the existing read-back/consistency checks.
audit.to_csv(folder / "population_reconciliation.csv", index=False)
print("Largest absolute age-band / total difference:", audit.band_total_difference.abs().max())
print("Largest absolute TS007A / TS001 difference:", audit.ts001_difference.abs().max())
# A gross discrepancy stops processing. The 5-person/2% check is a review threshold,
# not an ONS guarantee; disclosure control can create small differences between tables.
tolerance = (audit.ts007a_total * 0.02).clip(lower=5)
assert audit.band_total_difference.abs().le(tolerance).all(), "Review age categories versus published totals."
# Cross-table totals are not forced equal: Nomis documents independent cell-key perturbation.
# OA IDs/year match and this table's own categories reconcile; retain and flag discrepancies.
review = audit.loc[audit.ts001_difference.abs().gt(tolerance)]
print(f"Cross-table review flags: {len(review)} OAs; original values and differences retained in population_reconciliation.csv.")

names = {"geography code": "CODE", "Age: Total": "age_total_population_count"}
names.update({label: f"age_{band}_count" for band, label, _, _ in bands})
checked_counts = data[["geography code"] + numeric_columns].rename(columns=names)
checked_counts.to_csv(folder / "oa_age_checked.csv", index=False)
pd.DataFrame([{"field": f"age_{band}", "source_label": label, "lower_age": lower, "upper_age": upper}
              for band, label, lower, upper in bands]).to_csv(folder / "age_band_definitions.csv", index=False)
checked = areas.merge(checked_counts, on="CODE", how="left", validate="one_to_one")
assert len(checked) == len(areas) and checked.is_valid.all()
assert checked[checked_counts.columns].notna().all().all()
output = folder / "age_demographics_checked.gpkg"
checked.to_file(output, layer="age_demographics", driver="GPKG", index=False)
saved = gpd.read_file(output)
assert saved.drop(columns="geometry").equals(checked.drop(columns="geometry"))
assert saved.crs == checked.crs and saved.geometry.geom_equals(checked.geometry).all()
map_copy = Path("02_sources/processed_layers/ons_age_demographics.gpkg")
copy2(output, map_copy)
assert gpd.read_file(map_copy).equals(saved)
print(f"QA passed: {len(checked)} matched OAs; all {len(bands)} age bands and the published total retained.")
