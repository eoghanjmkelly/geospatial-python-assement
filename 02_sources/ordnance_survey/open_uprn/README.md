# OS Open UPRN

Run `01_collect.py`, `02_quality_check.py` and `03_aggregate_h3.py` in order from
the repository root. The collector discovers the official full-GB CSV ZIP through
the [OS Downloads API](https://docs.os.uk/os-apis/accessing-os-apis/os-downloads-api/technical-specification).
Open-data downloads need no API key. There is no assumed point-query API: the whole
national supply is downloaded and read in chunks, with local spatial filtering.
Saved metadata fixes the edition for reproducible reruns. The 620 MB archive stays
local; no multi-gigabyte extraction is needed. If downloading manually, use the
CSV, GB edition at [OS Data Hub](https://osdatahub.os.uk/downloads/open/OpenUPRN)
and retain the matching filename, size and checksum metadata in `raw/`.

The October 2026 supply contained 41,712,217 national rows. Published size and MD5
matched, and every chunk was read successfully. All national rows had finite,
nonmissing British National Grid coordinates (`X_COORDINATE`, `Y_COORDINATE`,
EPSG:27700). The 449,967 local candidates had unique, valid UPRNs and valid point
geometries. National duplicate checking is not claimed; identifiers are checked
for duplicates throughout the selected collection area.

QA retained **88,198** points intersecting the dissolved original H3 footprint,
and separately **442,547** across the collection box for proximity beyond the
boundary. The existing 4,605 native cell geometries are reused. Temporary outside
cells are only context, matching the existing road workflow; no grid is regenerated.
Points exactly on shared edges would prefer an original cell, then the first H3
ID alphabetically, with ties recorded. There were no such ties in this supply.

Outputs:

- `h3_features.csv`: every original ID, `uprn_count`, `uprn_present`, `uprn_20plus`.
- `h3_context_features.csv`: the same fields across the 9,604 context cells.
- `h3_uprn_lookup.csv` and `h3_context_uprn_lookup.csv`: distinct UPRN-to-H3 assignments.
- `collection.json`: edition, source URL, checksum and complete-read evidence.
- Checked GeoPackages and the inspection-map copy: local point-level QA data.

Both lookups and point files are retained locally and excluded from Git to keep
the repository lightweight. Original counts sum to 88,198, with 2,678 nonempty cells
and 641 cells above 20. The 1,927 empty cells have verified genuine zero counts.
`DEVELOPMENT_THRESHOLD = 20` near the top of aggregation means **strictly more
than 20**, not at least 20. Match it in both proximity scripts if changed.

UPRNs identify addressable locations, including non-residential objects. Counts
are not homes, occupied dwellings or households. The threshold is a development
proxy, not an official urban classification. Context boundary cells have partial
collection coverage; exterior source completeness is not claimed beyond the box.
Contains OS data © Crown copyright and database right, under OGL v3.0.
