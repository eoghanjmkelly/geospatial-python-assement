# OS Open UPRN: manual input required

Download **OS Open UPRN, CSV, full Great Britain supply** from
[OS Data Hub](https://osdatahub.os.uk/downloads/open/OpenUPRN). Extract the CSV and
save it as `sources/ordnance_survey/open_uprn/raw/os_open_uprn.csv`. Keep the supplied
metadata and record the edition, download date and licence attribution in
`raw/download_notes.txt`. The large national input is excluded from Git.

[OS product documentation](https://docs.os.uk/os-downloads/products/addresses-and-names-portfolio/os-open-uprn/os-open-uprn-overview/product-supply)
confirms that this free product is supplied in full, with no area-of-interest download.
The national file has **not** been downloaded here. No UPRN counts or lookup have
been produced. The three scripts are ready to run in numerical order from the
repository root once the input is present; their results still need validation on
the real file. `01_collect.py` reads the file in chunks to keep memory use modest.

The coordinates `X_COORDINATE` and `Y_COORDINATE` are in EPSG:27700. QA selects
the full H3 extent; aggregation writes `h3_uprn_lookup.csv` (`UPRN,h3_id`) and
`h3_features.csv` (`h3_id,uprn_count`). A point exactly on a shared edge is assigned
to the alphabetically first H3 ID and recorded in `boundary_assignments.csv`.
UPRNs identify addressable locations, including non-residential objects. They do
not establish numbers of homes, occupied dwellings or households.
