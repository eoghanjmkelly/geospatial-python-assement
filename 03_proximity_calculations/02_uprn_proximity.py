"""Find H3 steps to recorded UPRNs and to cells above an adjustable UPRN threshold.

Inputs: existing H3 IDs, source coverage/counts and available external context.
Outputs: one CSV in 03_proximity_calculations/outputs/; distances are H3 steps, not
metres or time.
"""

from collections import deque
from pathlib import Path

import geopandas as gpd
import h3
import pandas as pd


# 1. Load the shared inputs; run Python scripts from the repository root.
DEVELOPMENT_THRESHOLD = 20  # Strictly more than this count, rather than at least this count.
# 2. Validate the original IDs and inputs before calculating measures.
assert isinstance(DEVELOPMENT_THRESHOLD, int) and DEVELOPMENT_THRESHOLD >= 1
grid = gpd.read_file("01_study_area/rushcliffe_hex/rushcliffe_h3.gpkg")
assert grid.h3_id.notna().all() and grid.h3_id.is_unique
assert all(h3.is_valid_cell(cell) and h3.get_resolution(cell) == 9 for cell in grid.h3_id)
original_ids = set(grid.h3_id)
result = grid[["h3_id"]].copy()
source = Path("02_sources/ordnance_survey/open_uprn/h3_features.csv")
context_source = source.with_name("h3_context_features.csv")
if context_source.exists():
    source = context_source
counts = None
if source.exists():
    counts = pd.read_csv(source, dtype={"h3_id": str})
    assert counts.h3_id.notna().all() and counts.h3_id.is_unique
    assert original_ids.issubset(set(counts.h3_id)), "UPRN counts have missing original IDs."
    assert all(h3.is_valid_cell(cell) and h3.get_resolution(cell) == 9 for cell in counts.h3_id)
    assert counts.uprn_count.notna().all() and counts.uprn_count.ge(0).all()
    assert counts.uprn_count.mod(1).eq(0).all(), "UPRN counts must be whole numbers."

for column, minimum_count in [("nearest_uprn_steps", 1),
                               (f"uprn_over_{DEVELOPMENT_THRESHOLD}_steps", DEVELOPMENT_THRESHOLD + 1)]:
    result[column] = pd.Series(pd.NA, index=result.index, dtype="Int64")
    if counts is None:
        print(f"{column}: UPRN counts unavailable; {len(grid):,} null distances.")
        continue
    # Extra, already-counted external H3 IDs are also allowed as seeds.
    seeds = set(counts.loc[counts.uprn_count.ge(minimum_count), "h3_id"])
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
    assert set(result.loc[result[column].eq(0), "h3_id"]) == seeds & original_ids
    assert result[column].dropna().ge(0).all()
    print(f"{column}: {len(seeds)} seeds; {result[column].isna().sum()} null/unreachable cells.")
    print(f"Outside-grid counted seeds: {len(seeds - original_ids)}; uncollected outside counts remain unknown.")

if counts is not None:
    comparable = result.nearest_uprn_steps.notna() & result[f"uprn_over_{DEVELOPMENT_THRESHOLD}_steps"].notna()
    assert (result.loc[comparable, f"uprn_over_{DEVELOPMENT_THRESHOLD}_steps"] >= result.loc[comparable, "nearest_uprn_steps"]).all()
assert result.h3_id.tolist() == grid.h3_id.tolist() and result.h3_id.is_unique
output = Path("03_proximity_calculations/outputs/uprn_proximity.csv")
output.parent.mkdir(parents=True, exist_ok=True)
# 3. Save results and retain the existing read-back/consistency checks.
result.to_csv(output, index=False)
assert pd.read_csv(output).h3_id.tolist() == grid.h3_id.tolist()
print(f"Saved {len(result):,} cells and two variables to {output}.")
print("UPRN concentration is an approximate development proxy, not an official urban classification or household count.")
