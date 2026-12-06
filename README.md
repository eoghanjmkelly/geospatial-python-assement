# Rushcliffe geospatial assessment

The assessment will identify and rank areas potentially suitable for future housing
development in Rushcliffe, Nottinghamshire (district code **E07000176**). The
boundary, Geohash/H3 grids, source aggregation and proximity data are prepared.
Executed EDA and illustrative weighted suitability screening are available, with
saved rankings, sensitivity scenarios and candidate groups. These are assessment
screening outputs rather than a development recommendation or final report.

## Simple project structure

- `Study_Area/rushcliffe/`: the original ONS file, one boundary script and its cleaned GeoPackage.
- `Study_Area/rushcliffe_grid/`: the Geohash generator and its GeoJSON, CSV and GeoPackage outputs.
- `Study_Area/rushcliffe_hex/`: the H3 generator and its GeoJSON, CSV and GeoPackage outputs.
- `Study_Area/rushcliffe_hex/02_api_call_boundary.py`: dissolves the saved H3 cells
  into `api_call_boundary.geojson` for source-data searches, without clipping them.
- `sources/`: provider/dataset folders for planning, flood, transport, UPRN and Census data.
- `sources/processed_layers/`: copies of final GeoPackages that have passed QA.
- `outputs/mapping_qa/`: the Folium map script, which writes `outputs/data_layers.html`.
- `proximity_calculations/`: three independent H3 step calculations using the saved grid and source data.
- `model/`: the combined dataset, executed EDA and suitability notebooks, and saved model outputs.
- `outputs/maps/create_maps.py`: generates two lightweight demonstration maps from saved outputs.
- `model/01_combine_data.py`: joins available features into the checked CSV used by EDA and modelling.

Checks sit alongside processing in each script. There are no helper modules,
classes, separate tests or processing configuration files.

## Setup and processing commands

Use Python 3.11. GeoPandas, Shapely, Folium, `polygon-geohasher`, `h3`, `requests` and OSMnx are the
direct dependencies. Supporting libraries are installed automatically. The
versions below were used for validation and are recorded in `pyproject.toml`.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install geopandas==1.2.1 shapely==2.2.0 folium==0.20.0 polygon-geohasher==0.0.2 h3==4.5.1 requests==2.34.2 osmnx==2.1.2
python Study_Area/rushcliffe/rushcliffe_boundary_qa.py
python Study_Area/rushcliffe_grid/01_generate_grids.py
python Study_Area/rushcliffe_hex/01_create_rushcliffe_hex.py
python outputs/mapping_qa/create_layers_map.py
```

Run commands from the repository root and in this order. Each grid script creates
un-clipped cells and writes its GeoJSON, centre/area CSV and local GeoPackage beside
the script. It also checks a GeoPackage copy into `sources/processed_layers/` for
the map. The map script reads those copies and saves an interactive map to
`outputs/data_layers.html`; each dataset is a separate,
toggleable layer. Map display copies use latitude/longitude; area calculations use
EPSG:27700. Do not use Python's `-O` option when running either grid generator:
it disables their assertion-based checks.
All data and output paths are explicit and relative to the repository root, so
run each command from that folder.

## Boundary source and provenance

The original file is a Rushcliffe-only extract from the official ONS
[Local Authority Districts (December 2025) Boundaries UK BFE](https://ckan.publishing.service.gov.uk/dataset/local-authority-districts-december-2025-boundaries-uk-bfe).
BFE means full resolution, including the extent of the realm. The
[ONS item](https://www.arcgis.com/home/item.html?id=4ae93fdfb0624230aca0b83c92d6c2e6)
identifies this product and links to its licence terms.

- Acquired successfully on **6 December 2026** using the exact code `E07000176`.
- Native CRS (coordinate reference system): **EPSG:27700**, British National Grid.
  Its coordinates use metres; calculated areas therefore use square metres.
- The local original is `Study_Area/rushcliffe/rushcliffe_original_boundary.geojson`.
  It contains the single district returned by the ONS query, with all source attributes.
- The GeoJSON response explicitly declares EPSG:27700; it is a source file for
  GeoPandas, rather than a latitude/longitude web-map interchange file.
- The processed file is `Study_Area/rushcliffe/rushcliffe_boundary.gpkg`.
  It retains the full-resolution geometry and source attributes. `FID` is renamed
  `ons_fid` because GeoPackage reserves FID as its internal row identifier.
- The script checks that the source already uses EPSG:27700, so no coordinate
  transformation is needed. No geometry repairs or simplification are applied.

If the original file needs replacing, open this [direct ONS query](https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Local_Authority_Districts_DEC_2025_Boundaries_UK_BFE/FeatureServer/0/query?where=LAD25CD%3D%27E07000176%27&f=geojson&outFields=%2A&outSR=27700&returnGeometry=true&resultRecordCount=2)
and save the response as `Study_Area/rushcliffe/rushcliffe_original_boundary.geojson`.
Inspect a changed download before replacing the retained original. If that service
is unavailable, use the catalogue's ONS portal link to download the 2025 BFE
GeoJSON, save it at the same path and rerun the boundary script. It selects the
code from either a district-only extract or the complete dataset. Do not substitute
another year or resolution without recording the change.

The boundary QA checks passed: **one valid, non-empty polygon**, EPSG:27700,
**409,223,764.53 m² (409.224 km²)**, agreement with the ONS area attribute and
an unchanged GeoPackage read-back. The empty Welsh-name field (`LAD25NMW`) is
expected for this English district.

## Alternative indexed grids

The Geohash grid uses precision 7 (29,665 cells). The saved H3 grid now uses
resolution 9 (4,605 cells averaging 93,718.72 m²); older log entries describe the
previous resolution-10 run. Neither grid is clipped to the district.

For data collection, run `python Study_Area/rushcliffe_hex/02_api_call_boundary.py`
from the repository root. It reads the saved H3 GeoPackage and writes one valid
EPSG:4326 polygon covering 431.575 km². It preserves the full cell extent,
including about 22.351 km² outside the district. This boundary is for collecting
data, rather than defining developable land. Do not regenerate the H3 grid during
source-data collection.

## Source collection and H3 measurements

The short `Study_Area/rushcliffe_hex/03_api_call_bbox.py` script saves
`api_call_bbox.geojson` around all full H3 cells. API searches use this rectangle;
quality checks retain features intersecting the exact dissolved full-cell boundary.
The full boundary was too long for Planning Data's GET URL (HTTP 414). The grid
itself is valid and is not regenerated. Run both boundary scripts before collecting.

For Green Belt, run these commands from the repository root:

```bash
python sources/planning_data/green_belt/01_collect.py
python sources/planning_data/green_belt/02_quality_check.py
python sources/planning_data/green_belt/03_aggregate_h3.py
python outputs/mapping_qa/create_layers_map.py
```

Original API responses, metadata, URLs, access times and licensing are retained in
each dataset's `raw/` folder. Rename that folder before refreshing a collection;
the collector will not overwrite the original snapshot. QA writes a local checked
GeoPackage and a verified copy into `sources/processed_layers/` for the shared map.
Run scripts without `-O`, which would disable assertions.

Each dataset's `h3_features.csv` uses the existing native `h3_id`. Green Belt
variables are `green_belt_area_m2` and `green_belt_pct`: unique mapped constraint
area and its percentage of the **whole** cell, calculated in EPSG:27700. Source
overlaps are dissolved before intersection. Zero means no mapped coverage in the
retrieved snapshot; it does not establish that land has no designation. Green Belt
is an annual-return snapshot and may lag local changes. It is not a suitability score.
Source: [Planning Data Green Belt](https://www.planning.data.gov.uk/dataset/green-belt),
Open Government Licence v3.0; contains OS data © Crown copyright and database right 2026.

Flood Zone scripts follow the same three-step order under
`sources/environment_agency/flood_zone_2/` and `flood_zone_3/`. They query the
[current Environment Agency Flood Zones service](https://environment.data.gov.uk/dataset/04532375-a198-476e-985e-0579a0a11b47).
The current FZ2 band excludes FZ3; do not interpret it as the older combined FZ2+FZ3
extent. Variables are `flood_zone_2_area_m2`, `flood_zone_2_pct` and the corresponding
Zone 3 names. They describe present-day river/sea hazard ignoring defences, not
surface-water or future-climate flood risk. Tiny topology corrections are explicitly
audited in `geometry_corrections.csv`, with strict area-change checks; excluded
bounding-box false positives are listed separately. Large raw flood pages and
checked GeoPackages stay local and are excluded from Git. Their provenance,
audits, scripts and H3 CSVs are versioned. Contains Environment Agency information
© Environment Agency and/or database right 2025, Open Government Licence v3.0.

Conservation areas use the same workflow under `sources/planning_data/conservation_areas/`,
with `conservation_area_area_m2` and `conservation_area_pct` variables. Overlapping
and duplicate source geometry is counted once. Provider quality labels (including
five retained records labelled `some`) are listed in `source_quality.csv`; coverage
is not independently confirmed against every local authority's current records.
Source: [Planning Data conservation areas](https://www.planning.data.gov.uk/dataset/conservation-area).

ONS runs in this order: the three `sources/ons/output_areas/` scripts, then the
three `sources/ons/census_statistics/` scripts. The boundary collector uses the
[current ONS full-resolution BFC service](https://www.arcgis.com/home/item.html?id=2a9066801de24e919fa4071792d2f8cc)
because the older service required a token. The current portal is Alpha; this is
recorded in provenance. QA verifies complete full-cell OA coverage before estimation.
The geography workflow saves `h3_oa_intersections.csv` and its own `h3_features.csv`.

The Census workflow queries official [ONS Census 2021 observations](https://developer.ons.gov.uk/censusobservations/)
for TS001 usual residents and TS003 household composition. It allocates counts in
proportion to each full Output Area's overlap with each H3 cell. Its CSV contains
`population_estimate`, `households_estimate`, `population_density_per_km2` and
`census_area_coverage_pct`. The method assumes uniform density within an OA, which
is often unrealistic in rural areas. These are fractional estimates for 21 March
2021, with statistical disclosure control, rather than observed cell or UPRN counts.
Border OAs contribute only their overlapping share; incomplete coverage leaves
estimates missing. No UPRN weighting is applied.

For OS Open UPRN, follow the [collection and QA instructions](sources/ordnance_survey/open_uprn/README.md).
The verified October 2026 GB supply yields 88,198 distinct addressable locations
in the original H3 footprint, counts and presence/development-proxy flags for all
4,605 cells, plus local validation lookups and external proximity context.
OS Open Roads was [investigated but not collected](sources/ordnance_survey/open_roads/README.md)
to avoid duplicating the current road measurements.

OpenStreetMap roads use the three scripts in `sources/openstreetmap/roads/`.
`road_length_m` measures unique mapped centre-line length inside each cell;
`distance_to_road_m` is a straight-line distance from the full cell's geometric
centre to the nearest collected eligible way. Motorways/trunks and explicitly
restricted roads are excluded; unknown access tags do not establish public access.
`road_distance_edge_limited` flags cells where a closer uncollected outside road
could exist. Mapping may be incomplete, and none of these measures establishes
legal/physical site access. Source: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

| Dataset folder | Current result |
| --- | --- |
| `planning_data/green_belt` | Complete: checked polygons and 4,605 H3 rows |
| `environment_agency/flood_zone_2` | Complete: checked polygons, correction audit and 4,605 H3 rows |
| `environment_agency/flood_zone_3` | Complete: checked polygons, correction audit and 4,605 H3 rows |
| `planning_data/conservation_areas` | Complete: source-quality record and 4,605 H3 rows |
| `openstreetmap/roads` | Complete: length/distance measures for all 4,605 cells |
| `ons/output_areas` | Complete: 488 checked OAs and 8,017 OA/H3 overlap records |
| `ons/census_statistics` | Complete: area-weighted 2021 estimates for all 4,605 cells |
| `ons/age_demographics` | Complete: all 18 TS007A age bands, totals and six summary groups |
| `openstreetmap/railway_stations` | Complete: 14 passenger stations, including five in the study area |
| `openstreetmap/amenities` | Complete: 1,468 facilities across the collection context |
| `ordnance_survey/open_uprn` | Complete: verified official GB supply, 88,198 native UPRNs, counts, flags and lookup |

Run the three existing scripts in each OSM dataset folder in numerical order.
Collections reuse retained raw snapshots. Amenities use OSMnx to reconstruct real
point/area geometry from OSM XML; stations use a successful retained station-node
response after intermittent XML/API failures. Tourism stations are excluded and
all five named Rushcliffe passenger stations pass plausibility checks. Area-only
station representations can be missed by this fallback.

QA audits duplicate representations using a shared category, matching name/stable
ID and geometry within 25 m, preferring footprints. Facility counts assign each
facility once. Separate `*_present` booleans mark every cell touched by a footprint,
so a campus or park can be present in several cells without multiplying its count.
`h3_context_features.csv` retains external destinations across the collection box;
`h3_features.csv` retains the original 4,605 IDs. The broad `healthcare` group is a
non-additive union of doctors, hospitals and clinics. These remain mapped facilities,
not a verified exhaustive register, service capacity or travel routes.

The shared map includes the checked station and amenity layers. It initially shows the district and
H3 grid; enable other layers individually. Flood display copies alone are clipped
to the API bounds and simplified by 1 m, clearly labelled on the map. Full-detail
checked data and all measurement outputs remain intact. The local HTML embeds
the geometries and is large; browser interaction has not been tested.

## H3 proximity before exploration and modelling

Run from the repository root, using the existing Python environment and no `-O`:

```bash
python proximity_calculations/01_spatial_proximity.py
python proximity_calculations/02_uprn_proximity.py
python proximity_calculations/03_road_network_proximity.py
```

Each script writes its own CSV beside the scripts in `proximity_calculations/`, retaining all **4,605 original
resolution-9 H3 IDs in their original order**. All new measures end in `_steps`.
Zero means presence/destination reached; a blank means unavailable data or no
reachable known destination. Original coverage/count variables remain unchanged.
There are no new dependencies, scores, statistical proximity variables or saved grids.

- **`spatial_proximity.csv`:** `green_belt_steps`, `flood_zone_2_steps`,
  `flood_zone_3_steps` and `conservation_area_steps`. Positive source coverage
  identifies zero-distance cells. Multi-source breadth-first search expands all
  seeds together, one H3 edge per step, until every original cell is reached.
  Paths may cross outside the saved grid. Temporary cells over the API bounding
  box identify additional outside seeds using available source geometry: complete
  collected Green Belt/conservation pages and full corrected flood polygons.
  Detailed polygons stay in their validated native CRS; simple cells are projected
  for the presence checks. No other constraint datasets are currently available.
- **`uprn_proximity.csv`:** `nearest_uprn_steps` and `uprn_over_20_steps` use counts
  of at least one and strictly more than 20 respectively. Change
  `DEVELOPMENT_THRESHOLD` near the top of the script to change the latter measure
  and its column name. The same ordinary H3 search accepts extra counted external
  IDs as seeds from the verified context counts. Both ordinary fields are complete.
  Concentration is a development proxy, not an urban classification.
- **`road_network_proximity.csv`:** `road_access_steps` measures steps to the
  nearest eligible road cell. The graph includes temporary cells and collected
  roads across the API box, beyond the administrative boundary and saved grid.
  Roads must meet the common H3 edge to connect neighbouring occupied cells;
  all equally nearest entrance cells are retained. Destination searches attach
  UPRNs, stations and amenities to their nearest roads, then expand the lowest total cost
  first using multi-source Dijkstra search. Every road edge costs one step;
  initial access and final exit steps are included. A destination in the starting
  cell is zero. `uprn_road_steps` and `uprn_over_20_road_steps` target at least one
  and strictly more than 20 UPRNs. Match `DEVELOPMENT_THRESHOLD` in aggregation
  and both proximity scripts if changing it. Stations, schools, doctors, hospitals, combined healthcare,
  pharmacies, supermarkets, convenience stores and parks each have ordinary
  `*_steps` and approximate `*_road_steps` fields. Seeds use whole-geometry presence
  from the context table, including external facilities. `collection_edge_steps`
  measures steps to the edge of that context. `*_ordinary_boundary_limited` and
  `*_road_boundary_limited` flag values that uncollected exterior data could shorten;
  these are uncertainty flags, not corrections. Geometry-free reruns can use road
  coverage with a labelled, weaker occupied-cell adjacency fallback.

These measure proximity to **known mapped features**, not necessarily the nearest
feature outside the collected extent. Whole cells can contain disconnected or
grade-separated roads; one-way restrictions, junctions, entrances and travel time
are not modelled. Null road results mean no path under the nearest-road attachment
rule within the available graph, not proof of real-world isolation. Temporary-fixture
checks cover external seeds, the strict threshold, both off-road legs, tied
entrances and disconnected adjacent roads. The road graph has 96 components;
252 origins lack routes to most destinations under the nearest-road attachment
rule (243 for convenience stores; 220 for parks). Keep those nulls. Diagnostics,
including component membership, unreachable origins and valid/null/min/median/max
step summaries, are in `outputs/data_preparation_qa/`. Any-UPRN road steps are
complete; the >20 proxy has 220 graph-unreachable origins (4.78%). These nulls are
explained by component membership under the nearest-road attachment rule.

## Census age demographics

Run the three scripts in `sources/ons/age_demographics/` in numerical order.
They use the official [Nomis TS007A bulk CSV](https://www.nomisweb.co.uk/sources/census_2021_bulk)
because that table was not exposed by the ONS API used for TS001. The 5.7 MB
original archive is retained locally; provenance includes its URL and hash.
All 488 required Census 2021 OAs are matched, with every five-year band from
0–4 through 80–84 and the open-ended 85+ band, plus the published total.

The existing full-OA overlap fractions estimate counts inside each full H3 cell.
`age_*_estimate` fields retain fractional counts; `age_*_pct` divides each count by
`age_total_population_estimate`, rather than averaging OA percentages. Summary
groups are 0–14, 15–19, 20–34, 35–49, 50–64 and 65+, with no overlapping age bands.
Zero estimated population leaves percentages null. All original five-year bands
are retained; the 15–19 summary uses the same field as that original age band.

TS007A bands reconcile exactly with their own totals. Differences from the
separately published TS001 totals range from −8 to +7 people per OA, recorded in
`population_reconciliation.csv`; five OAs trigger the documented review threshold.
IDs/year match and original values are retained. Disclosure control can produce
cross-table differences, so the two totals are not forced equal. These uniform-area
estimates are contextual 2021 indicators, not observed H3/UPRN demographics or
evidence that young-adult concentration implies housing need.

## Combined dataset ready for the next stage

Run `python model/01_combine_data.py` from the repository root. It starts with the
saved native H3 IDs and area, then left-joins the eleven available source H3 tables
and three proximity tables with one-to-one validation. It writes:

- `model/outputs/h3_modelling_dataset.csv`: **4,605 rows and 140 columns**, with no geometry.
- `model/outputs/data_dictionary.csv`: field meanings, source paths, units and null meanings.
- `model/outputs/join_summary.csv`: matches and variables from each input.
- `model/outputs/missing_values.csv`: valid/null counts and null percentages for every field.

All features are numeric in an ordinary `pandas.read_csv` result; boolean flags
are encoded as 0/1 while missing flags remain missing. Original measurements,
counts, estimates and H3 steps are retained. Coverage/age percentage checks allow
only floating-point rounding at 100%; values are not clipped or imputed.

There are **4,894 null entries across 20 fields**: 2,447 unreachable road
accessibility values and 2,447 corresponding unassessed boundary flags. All UPRN
counts, flags and ordinary distances are complete, as are ages 20–34 and all other
source variables. The >20 road proxy has 220 nulls; the existing amenity/station
routes retain their documented component-related nulls. Source zeros and
graph-unreachable routes remain distinct. See `outputs/data_preparation_qa/`
for source counts, component diagnostics and step summaries.

The subsequent executed notebooks are
`model/exploratory_data_analysis/01_exploratory_data_analysis.ipynb` and
`model/suitability_modelling/01_suitability_model.ipynb`. The latter saves scores,
eligibility, ranks, sensitivity results and 22 candidate-group summaries. These
are illustrative screening results, not verified developable sites. The saved
model has 3,732 eligible cells and 374 top-decile candidate cells.

The approved optional notebook packages can be installed with
`python -m pip install matplotlib==3.11.2 ipykernel==7.4.0 nbclient==0.11.0`.
They are also recorded in the `eda` optional dependency group in `pyproject.toml`.
Map generation uses the existing base libraries.

## Lightweight interview maps

Run `python outputs/maps/create_maps.py` from the repository root. It reads saved
H3 data, suitability scores and candidate membership; no collection, EDA or model
execution is needed. The modelling notebook now prints paths/instructions rather
than constructing interactive maps or loading their complete HTML into Python.

- `outputs/maps/01_h3_variables.html`: **2.34 MB**, down from 26.30 MB. One geometry
  layer and six dropdown choices: Green Belt %, Flood Zone 3 %, ordinary steps to
  >20 UPRNs, road-access steps, supermarket road-cell steps and age 20–34 %.
- `outputs/maps/02_housing_suitability.html`: **3.10 MB**, down from 28.39 MB. One
  score layer, exclusion colours, saved ranks/reasons and all 22 candidate outlines.
- `outputs/maps/map_summary.json`: feature counts, property lists, nulls and sizes.

Both retain all 4,605 existing H3 cells and the administrative boundary. Coordinates
are rounded on a display copy to six decimal places (about 0.1 m); source geometry
and numerical attributes are unchanged. Missing/unreachable values are grey and
remain distinct from zero. Explorer colour tails are capped where labelled, while
tooltips retain actual values. The six themes avoid the EDA's strongly associated
Flood Zone 2/3 and supermarket/healthcare pairs; age is contextual, not housing need.

Open each HTML file directly in a browser; no Python server is needed. Internet
access is needed for Leaflet/Folium assets and Esri background tiles. Generated
HTML stays local and Git-ignored; the short Python script reproduces both maps.
The obsolete `outputs/mapping_qa/processed_layers_map.html` (19.01 MB) was removed.
The current detailed source-QA map, `outputs/data_layers.html` (119.90 MB), remains
available for specialist layer inspection and is outside this demonstration-map
optimisation; avoid opening that large map in VS Code.

## Final model evaluation

The executed suitability notebook now includes a final internal evaluation. Corrected
scenario comparisons select high scores consistently, including threshold ties.
`model/suitability_modelling/outputs/sensitivity_analysis.csv` records top-cell
retention, Jaccard similarity and Spearman correlations on the same eligible H3 IDs.
Baseline retention/Jaccard are 100%/1; alternative weightings retain 91.2% and 91.7%.

The same folder contains `model_evaluation.csv`, `candidate_validation.csv`,
`factor_weights.csv`, `factor_contributions.csv`, `score_distribution_summary.csv`
and two static PNG charts. Baseline scores, rankings, candidates and planning
assumptions are unchanged. Of 374 top-decile cells, 329 have more than 20 UPRNs:
high accessibility often describes existing development, not demonstrated land
availability. This is internal consistency/sensitivity evaluation; independent
observed development outcomes are unavailable.

## Findings summary

`outputs/final_submission/01_findings_summary.md` is the editable source for
`01_findings_summary.pdf`, checked as one readable A4 page. Regenerate it with
`python outputs/final_submission/create_findings_pdf.py` after any text changes.
It reports corrected sensitivity and the distinction between accessible existing
settlements and unassessed development-land availability. The supplied full Stage 4 checklist is available; review against the separate
employer brief remains unverified because that document was not supplied.

## Interview walkthrough

Open `model/interview_walkthrough/01_interview_walkthrough.ipynb` for the intended
10-minute discussion. Its ten sections include speaking notes, real saved tables
and small static plots, with paths to detailed implementations. All eleven code
cells executed in 16.82 seconds (about 214 MiB peak resident memory measured).
No API collection, grid regeneration, model fitting or interactive-map embedding
is needed. The speaking-note timings total ten minutes; rehearse the narrative.

## Final submission entry point

Start at [outputs/final_submission/README.md](outputs/final_submission/README.md)
for direct links to the findings, model, evaluation, candidate summary, small HTML
maps and interview notebook. All four deliverables in the supplied Stage 4 list
are present. The separate original employer brief remains unavailable for a full
original-instructions cross-check. HTML maps remain local/ignored, not committed;
include the two small maps in a handover or regenerate them from saved outputs.

## Licence and interpretation

[ONS licensing terms](https://www.ons.gov.uk/methodology/geography/licences)
state that digital boundaries are supplied under the Open Government Licence v3.0.
The catalogue itself has an empty licence field, so the ONS item and licensing
page were checked directly.

Source: Office for National Statistics licensed under the Open Government Licence v.3.0.
Contains OS data © Crown copyright and database right 2025.

This is a December 2025 administrative boundary, not a map of developable land.
The source, EDA and illustrative suitability stages are available. Final assessment reporting remains separate.

## Project records

[AGENTS.md](AGENTS.md) contains operating instructions. [TASKS.md](TASKS.md),
[LOG.md](LOG.md) and [CHANGELOG.md](CHANGELOG.md) record progress and decisions.

## Development timeline

- **6 December 2026:** Renamed the boundary script to `rushcliffe_boundary_qa.py`
  and simplified its GeoPandas validation checks.
- **6 December 2026:** Added a shared folder for QA-passed GeoPackages and a
  standalone Folium script that maps each processed layer independently.
- **6 December 2026:** Replaced script-relative path discovery with explicit
  repository-root-relative input and output locations.
- **6 December 2026:** Split Geohash and H3 generation into separate scripts in
  `Study_Area/rushcliffe_grid/` and `Study_Area/rushcliffe_hex/`.
- **6 December 2026:** Switched the Folium basemap from OpenStreetMap tiles to
  Esri World Street Map tiles, with Esri attribution.
