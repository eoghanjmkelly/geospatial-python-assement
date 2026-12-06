"""Check Census categories and attach their totals to the matching 2021 Output Areas.

Inputs: this dataset's retained source records and the saved study-area footprint.
Outputs: checked GeoPackage, explicit QA/exclusion evidence and verified source-map
copy.
"""

import json
from itertools import product
from pathlib import Path
from shutil import copy2

import geopandas as gpd
import pandas as pd


# 1. Load the shared inputs; run Python scripts from the repository root.
folder = Path("02_sources/ons/census_statistics")
provenance = json.loads((folder / "raw/collection.json").read_text())
# 2. Check records before accepting geometry or interpreting missing values.
assert provenance["complete_response"]
areas = gpd.read_file("02_sources/ons/output_areas/output_areas_checked.gpkg")
assert len(areas) == provenance["oa_count"] and areas.CODE.is_unique
checked = areas.copy()
for dataset, variable in [("TS001", "population_2021"), ("TS003", "households_2021")]:
    records = []
    for page in provenance["pages"]:
        if page["dataset"] != dataset:
            continue
        payload = json.loads((folder / "raw" / page["file"]).read_text())
        assert payload["blocked_areas"] == 0
        dimensions = payload["dimensions"]
        assert len(dimensions) == 2 and dimensions[0]["dimension_name"] == "oa"
        combinations = list(product(*[[option["id"] for option in dim["options"]] for dim in dimensions]))
        assert len(combinations) == len(payload["observations"]) == payload["total_observations"]
        records.extend({"CODE": codes[0], "category": codes[1], "value": value}
                       for codes, value in zip(combinations, payload["observations"]))
    data = pd.DataFrame(records)
    assert not data.duplicated(["CODE", "category"]).any()
    data["value"] = pd.to_numeric(data.value, errors="raise")
    assert data.value.notna().all() and data.value.ge(0).all()
    assert set(data.CODE) == set(areas.CODE)
    # Sum mutually exclusive categories, not an extra 'total' row. -8 means 'does not apply'.
    if dataset == "TS001":
        assert set(data.category) == {"1", "2"}
    else:
        assert set(data.category) == {"-8"} | {str(value) for value in range(1, 15)}
        print(f"TS003 'does not apply' observations (excluded): {data.loc[data.category.eq('-8'), 'value'].sum()}")
    totals = data.loc[data.category.ne("-8")].groupby("CODE").value.sum().rename(variable)
    checked = checked.merge(totals, left_on="CODE", right_index=True, how="left", validate="one_to_one")
    assert checked[variable].notna().all()
    print(f"{dataset}: {len(data)} category observations; {len(totals)} complete Output Area totals.")
assert checked.crs.to_epsg() == 27700 and checked.is_valid.all()
assert checked.geometry.notna().all() and not checked.geometry.is_empty.any()
output = folder / "census_checked.gpkg"
# 3. Save results and retain the existing read-back/consistency checks.
checked.to_file(output, layer="census_2021", driver="GPKG", index=False)
assert gpd.read_file(output)[checked.columns].equals(checked)
checked[["CODE", "population_2021", "households_2021"]].to_csv(folder / "oa_census.csv", index=False)
map_copy = Path("02_sources/processed_layers/ons_census_statistics.gpkg")
copy2(output, map_copy)
assert gpd.read_file(map_copy)[checked.columns].equals(checked)
print(f"Verified {len(checked)} Output Area records in {output} and {map_copy}.")
