"""Left-join measured/estimated H3 features into one checked dataset before EDA.

Inputs: original H3 IDs, source H3 CSVs and the three proximity outputs.
Outputs: numeric combined data, dictionary and join/missingness audits in
04_model/outputs/.
"""

from pathlib import Path

import geopandas as gpd
import h3
import pandas as pd


# 1. Load the shared inputs; run Python scripts from the repository root.
grid = gpd.read_file("01_study_area/rushcliffe_hex/rushcliffe_h3.gpkg")
# 2. Validate the original IDs and inputs before calculating measures.
assert grid.h3_id.notna().all() and grid.h3_id.is_unique
assert all(h3.is_valid_cell(cell) and h3.get_resolution(cell) == 9 for cell in grid.h3_id)
original_ids = grid.h3_id.tolist()
# Keep the saved full-cell area; geometry can be rejoined from the unchanged GeoPackage.
combined = pd.DataFrame(grid[["h3_id", "cell_area_m2"]]).copy()
sources = {"h3_id": "saved H3 grid", "cell_area_m2": "saved H3 grid"}
files = sorted(Path("02_sources").rglob("h3_features.csv"))
files += sorted(Path("03_proximity_calculations/outputs").glob("*proximity.csv"))
assert files
join_summary = []
for path in files:
    data = pd.read_csv(path, dtype={"h3_id": str})
    assert data.h3_id.notna().all() and data.h3_id.is_unique, f"Missing/duplicate IDs: {path}"
    assert set(data.h3_id).issubset(set(original_ids)), f"Unexpected external IDs in original-cell table: {path}"
    assert "geometry" not in data
    columns = [column for column in data if column != "h3_id"]
    assert not set(columns) & set(combined.columns), f"Conflicting column names: {path}"
    for column in columns:
        if column.endswith(("_present", "_limited")) or (column.startswith("uprn_") and column.endswith("plus")):
            # Encode flags as 0/1 for ordinary pandas CSV use, preserving every missing value.
            flags = data[column].map({True: 1, False: 0, "True": 1, "False": 0}).astype("Int64")
            assert flags.notna().sum() == data[column].notna().sum(), f"Invalid flag: {column}"
            data[column] = flags
        else:
            data[column] = pd.to_numeric(data[column], errors="raise")
        sources[column] = str(path)
    matched = int(data.h3_id.isin(original_ids).sum())
    combined = combined.merge(data, on="h3_id", how="left", validate="one_to_one", sort=False)
    assert combined.h3_id.tolist() == original_ids and len(combined) == len(grid)
    join_summary.append({"dataset": str(path), "input_rows": len(data), "matched_ids": matched, "variables": len(columns)})
    print(f"Joined {path}: {matched:,}/{len(grid):,} IDs; {len(columns)} variables.")

uprn_source = Path("02_sources/ordnance_survey/open_uprn/h3_features.csv")
if not uprn_source.exists():
    assert "uprn_count" not in combined
    print("UPRN source counts unavailable: no count measurement invented; existing UPRN proximity nulls retained.")
assert combined.h3_id.is_unique and combined.h3_id.notna().all()
assert combined.h3_id.tolist() == original_ids and "geometry" not in combined
for column in combined.columns.drop("h3_id"):
    assert pd.api.types.is_numeric_dtype(combined[column]), f"Nonnumeric feature: {column}"
    values = combined[column].dropna()
    assert values.ge(0).all() and values.ne(float("inf")).all(), f"Impossible value: {column}"
    if column.endswith("_pct"):
        # Preserve source values; allow only numerical rounding at 100, never clip measurements.
        assert values.le(100 + 1e-8).all(), f"Percentage outside 0–100: {column}"
    if column.endswith(("_steps", "_count")):
        assert values.mod(1).eq(0).all(), f"Fractional steps/counts: {column}"

output_folder = Path("04_model/outputs")
output_folder.mkdir(parents=True, exist_ok=True)
output = output_folder / "h3_modelling_dataset.csv"
# 3. Save results and retain the existing read-back/consistency checks.
combined.to_csv(output, index=False)
saved = pd.read_csv(output, dtype={"h3_id": str})
assert saved.h3_id.tolist() == original_ids and saved.h3_id.is_unique
pd.testing.assert_frame_equal(saved.convert_dtypes(), combined.convert_dtypes(), check_dtype=False, rtol=1e-12, atol=1e-12)
pd.DataFrame(join_summary).to_csv(output_folder / "join_summary.csv", index=False)

# A short per-field dictionary records units, source and the reason a value can be missing.
dictionary = []
for column in combined:
    units = "identifier"
    meaning = "Native resolution-9 H3 identifier"
    null_reason = "No missing values expected"
    if column.startswith("uprn_") and column.endswith("plus"):
        units = "flag (0=no, 1=yes)"
        threshold = column.removeprefix("uprn_").removesuffix("plus")
        meaning = f"More than {threshold} addressable locations; development proxy, not an official urban classification"
    elif column == "uprn_count":
        units = "addressable locations"
        meaning = "Distinct OS Open UPRNs; not households, occupied homes or residential-only locations"
        null_reason = "Unavailable or incomplete source collection; verified empty cells have zero"
    elif column.endswith(("_present", "_limited")):
        units = "flag (0=no, 1=yes)"
        meaning = "Mapped geometry present in cell" if column.endswith("_present") else "Potential source-extent effect; not a corrected distance"
        null_reason = "Unavailable source/presence coverage" if column.endswith("_present") else "Boundary effect unassessed when the corresponding distance is unavailable"
    elif column.endswith("_steps"):
        units = "H3 steps"
        meaning = "Ordinary neighbour steps to known presence; zero means present"
        if column.endswith("_road_steps"):
            meaning = "Approximate road-cell steps including initial access and final exit"
            null_reason = "No path under nearest-road attachment in the known graph"
        elif column in ("nearest_uprn_steps", "uprn_over_20_steps"):
            meaning = "Steps to >=1 UPRN" if column == "nearest_uprn_steps" else "Steps to >20 UPRNs; development proxy, not urban classification"
            null_reason = "UPRN counts unavailable" if not uprn_source.exists() else "No qualifying known UPRN cell"
        elif column == "road_access_steps":
            meaning = "Ordinary steps to the nearest known eligible road cell"
        elif column == "collection_edge_steps":
            meaning = "Steps to a cell at the collected context's edge"
    elif column == "age_area_coverage_pct":
        units = "%"
        meaning = "Output Area geography coverage used for age allocation"
    elif column.startswith("age_"):
        units = "%" if column.endswith("_pct") else "estimated people"
        meaning = column.removesuffix("_estimate").removesuffix("_pct").replace("_", " ") + "; TS007A 2021, uniform-area allocation"
        null_reason = "Incomplete OA coverage; percentages also null for zero estimated population"
    elif column.endswith("_pct"):
        units = "%"
        meaning = "Unique mapped coverage as a percentage of the full cell" if "coverage" not in column else "Source geography coverage of the full cell"
    elif column.endswith("_m2"):
        units = "m²"
        meaning = "Full cell area as saved" if column == "cell_area_m2" else "Unique mapped constraint area inside the full cell"
    elif column.endswith("_m"):
        units = "metres"
        meaning = "Unique within-cell road length" if column == "road_length_m" else "Existing straight-line centre-to-road measurement; distinct from H3 steps"
    elif column.endswith("_count"):
        units = "OAs" if column == "oa_overlap_count" else "mapped facilities"
        meaning = "Intersecting Output Areas" if column == "oa_overlap_count" else "Unique mapped facilities assigned once; legacy osm_object_count field name retained"
    elif column == "population_density_per_km2":
        units = "estimated people/km²"
        meaning = "TS001 area-weighted 2021 population divided by full cell area"
    elif column in ("population_estimate", "households_estimate"):
        units = "estimated people" if column == "population_estimate" else "estimated households"
        meaning = "Census 2021 OA counts allocated by full-OA overlap fraction"
        null_reason = "Incomplete OA coverage or unavailable source counts"
    if column.startswith("healthcare_"):
        meaning += "; healthcare is a non-additive union of doctors, hospitals and clinics"
    dictionary.append({"field": column, "source": sources[column], "units": units, "meaning": meaning, "null_meaning": null_reason})
pd.DataFrame(dictionary).to_csv(output_folder / "data_dictionary.csv", index=False)
missing = pd.DataFrame({"field": combined.columns, "valid": combined.notna().sum().to_numpy(),
                        "null": combined.isna().sum().to_numpy()})
missing["null_pct"] = 100 * missing["null"] / len(combined)
missing.to_csv(output_folder / "missing_values.csv", index=False)
proximity_summary = []
for column in combined:
    if column.endswith("_steps"):
        values = combined[column].dropna()
        proximity_summary.append({"field": column, "valid": len(values), "null": len(combined) - len(values),
                                  "null_pct": 100 * (len(combined) - len(values)) / len(combined),
                                  "minimum": values.min(), "median": values.median(), "maximum": values.max(),
                                  "source": sources[column]})
qa_folder = Path("03_proximity_calculations/outputs/qa")
qa_folder.mkdir(parents=True, exist_ok=True)
pd.DataFrame(proximity_summary).to_csv(qa_folder / "proximity_summary.csv", index=False)
print(f"Saved {output}: {len(saved):,} rows, {len(saved.columns)} columns, {int(saved.isna().sum().sum()):,} null entries.")
print(missing.to_string(index=False, float_format=lambda value: f"{value:.2f}"))
print("No imputation, feature selection, weights or scores applied to this preparation dataset.")
