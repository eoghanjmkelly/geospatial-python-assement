# Development log

## 2026-12-07 - Editable findings document

- Created `06_final_submission/01_findings_summary.docx` from the current findings
  source as an editable one-page A4 Word document. Also placed a byte-identical copy
  in the standalone results package and `/home/eoghan/Documents/vs_code/`.
- Updated the results-package instructions to deliver DOCX as its findings document;
  kept the existing PDF in the project as an optional print copy.
- **Validation:** Opened the DOCX with `python-docx`; LibreOffice rendered it to one
  A4 page. All three DOCX copies are identical. The Word file was not added to any
  dependency manifest.

## 2026-12-06 - EPC external validation readiness check

- Verified current inputs without changing them: the combined dataset contains
  4,605 unique H3 IDs; suitability scores contain the same 4,605 IDs; the OS
  lookup contains 88,198 distinct UPRNs assigned to 2,678 H3 cells. The model,
  evaluation and interview notebooks, plus the findings summary, are present.
- Reviewed official MHCLG EPC API documentation and the domestic CSV data
  dictionary. Domestic search supports `council[]=Rushcliffe`, date filters and
  up to 5,000 results per page. API requests require a bearer token from the
  service's My Account. A no-token request returned HTTP 403. No EPC-token
  environment variables or local EPC data were found. The alternative full
  domestic CSV is a multi-gigabyte download requiring GOV.UK One Login.
- Official statistics identify new dwellings by assessment methodology: SAP is
  used for new dwellings and RdSAP for existing homes. New dwellings include
  conversions and changes of use; EPC counts are an early supply indicator, not
  definitive net additions. The CSV dictionary maps `REPORT_TYPE` 3 to SAP and
  2 to RdSAP. `TRANSACTION_TYPE` describes why an EPC was produced and is not a
  substitute. The API uses a separate JSON schema; its corresponding field must
  be confirmed from authenticated records before filtering.
- MHCLG warns EPC UPRNs may be missing, incorrect or assigned to nearby addresses,
  particularly for new builds. Any future H3 match must report this limitation.
- **Outcome:** No EPC records were obtained, filtered, joined or counted. No
  external-validation notebook, outputs, walkthrough edits or findings-summary
  edits were created; existing model and presentation outputs remain untouched.
  Resume when an API bearer token is configured locally or an authorised CSV is
  available. Do not send credentials through chat or commit them.

## 2026-12-06 - EPC external validation completed

- Reused the user's local, Git-ignored `EPC_API_TOKEN`; the cache-first collector
  made one authenticated domestic search for Rushcliffe records lodged in
  2022–2025. It retrieved 14,965 records across three pages and saved only
  certificate/date/UPRN/schema fields, excluding addresses. Later runs reuse the
  ignored raw CSV.
- The search summary supplied `schema_type`, not full `REPORT_TYPE` or
  `TRANSACTION_TYPE`. SAP/RdSAP schema variants were checked against MHCLG's
  assessment-method definition and certificate samples. SAP is used as the new-
  dwelling category; this includes conversions and changes of use. One exact
  duplicate API row was removed; conflicting duplicate IDs fail QA.
- Of 4,183 SAP certificates, 29 had no usable UPRN. After retaining one earliest
  SAP certificate per valid UPRN, 4,119 distinct dwellings remained; all 4,119
  matched the OS lookup (100% of valid distinct UPRNs). The raw-certificate
  match is 98.5%; missing UPRNs are unresolved, not zero development.
- All 4,605 original H3 IDs appear once in the aggregate. Counts reconcile to
  4,119 matched distinct UPRNs; 232 cells contain at least one matched record.
- **Comparison:** 112/374 top-decile eligible cells (29.9%) and 98/3,358 other
  eligible cells (2.9%) contain a matched SAP EPC UPRN. Occurrence-rate uplift is
  10.26. Current UPRN-density groups show 0.0% occurrence in zero-UPRN cells,
  2.8% in 1–20 cells and 30.5% in >20 cells, suggesting existing density is a
  substantial diagnostic. This is retrospective geography, not future prediction;
  current UPRNs may overlap the EPC period.
- Executed the five-code-cell evaluation notebook and updated the existing
  walkthrough and one-page findings summary. The Word report is editable and
  renders to one A4 page; a matching PDF print export is retained. The
  suitability model, scores, weights and internal evaluation outputs were not changed.

## 2026-12-06 - Final audit and handover packaging

- Confirmed clean checkpoint `checkpoint-before-final-deliverables-2026-12-06`
  points to `bafe48f`, and audited actual six-stage files and saved results rather
  than relying only on historical checklists. Verified notebook execution counts,
  H3/model ID agreement, 4,605/3,732/374/22 headline results and EPC QA totals.
- Corrected the findings narrative to describe EPC as retrospective external
  evidence while retaining the lack of independently labelled site outcomes.
  Refreshed submission QA metadata; the baseline score and candidate CSVs compare
  unchanged with the checkpoint.
- Prepared `06_final_submission/results_package/` with the editable one-page Word
  report, standalone
  suitability HTML, 22-group CSV and short README. Candidate rows are ordered by
  group mean score; their attributes match canonical model-evaluation tables.
- Created the full technical ZIP (about 45 MB; 171 files) and results ZIP
  (about 0.38 MB; exactly four files) in the repository's parent directory. The
  full archive omits `.env`, `.git`, `.venv`, raw downloads, point-level UPRNs and
  the 120 MB source QA HTML; an exact-token scan passed. Both archive contents
  were inspected.
- Created `Rushcliffe_Technical_Explainer.md/.pdf` and
  `Rushcliffe_Interview_Speaking_Notes.md/.pdf` in the parent directory, outside
  Git and both archives. They are 7 and 3 A4 pages respectively.
- **Limitations:** The employer's separate original brief was not present for
  additional requirement comparison; site availability and future predictive
  accuracy are not established. No remote Git operation was performed.

## 2026-12-06 - Root dependency install file

- Reviewed the cleaned six-stage repository and compared Pylance's project import
  audit with the pinned dependencies in `pyproject.toml`.
- Added root-level `requirements.txt` with the core dependencies and optional EDA/
  notebook packages, and simplified the README setup to one install command.
- **Validation:** Pylance found no unresolved project imports; dependency versions
  in the new file match `pyproject.toml`.

## 2026-11-27 - Repository foundation

- **Task:** Establish a lightweight, professional repository foundation before the assessment brief is available.
- **Existing state:** The repository contained an initial commit and only a short README.
- **Actions:** Created project guidance, placeholder assessment documentation, task tracking, changelog, Python configuration and ignore rules.
- **Decision:** Python 3.11 was selected as an established, broadly supported runtime and is suitable for this repository's initial setup.
- **Dependency decision:** No third-party dependencies were added because the assessment requirements are unknown. GeoPandas, PyProj and pandas remain the preferred libraries for future spatial work, subject to the brief and dependency confirmation process.
- **Quality check:** Confirmed that no assessment-specific source code or analysis structure was added.
- **Validation:** Repository files and TOML syntax were checked, `git diff --check` passed, and no Python source or assessment-specific structure was found.
- **Git result:** Commit `4e135d3` was created and pushed to `origin/main`; local `main` matches the remote branch.
- **Outstanding issue:** The assessment brief, data and required outputs have not yet been supplied.

## 2026-12-06 - Rushcliffe boundary and simplified workflow

- Successfully acquired the official ONS December 2025 BFE Rushcliffe extract by
  exact code E07000176. Retained the unchanged response locally and in the repository;
  source URL, access date, native CRS and OGL attribution are recorded in README.
- The owner superseded the initial reporting/framework request with two simple
  sequential scripts. Removed this agent's unfinished helper modules and layer
  configuration. Earlier metadata snapshots remain outside the repository in
  `/tmp/rushcliffe-acquisition-snapshot`; no Word report or test suite was created.
- Kept the requested lowercase `02_sources/`, `04_model/` and `outputs/` folders.
- Dependencies were explicitly approved. Reduced the project declarations to
  GeoPandas, Shapely and Folium; supporting libraries are installed automatically.
  Python 3.11.18 was obtained in an isolated local environment because the system
  Python is 3.12.3. No system Python changes were made.
- A first read-back check detected that GeoPackage treats `FID` as its internal ID.
  The simplified boundary script explicitly renames this field `ons_fid`, preserving
  the ONS attribute. All other attributes and full-resolution coordinates are retained.
- Boundary script passed: one selected district, expected code/name, known source CRS,
  valid non-empty polygon, EPSG:27700, area 409,223,764.53 m², agreement with ONS
  Shape__Area and an identical GeoPackage read-back. All null counts were zero;
  the Welsh-name attribute is an expected empty string. No records were repaired or removed.
- Source coordinates already use EPSG:27700, so the CRS conversion is an identity
  operation. The broad 300–500 km² range is a gross-error check, not an independent
  estimate. This stage makes no claims about suitability for development.

## 2026-12-06 - Boundary QA script cleanup

- Renamed the boundary script to `01_study_area/rushcliffe/rushcliffe_boundary_qa.py`.
- Replaced the assertion-heavy checks and verbose field summary with explicit checks
  for required fields, the expected district, EPSG:27700, valid polygon geometry,
  agreement with the ONS area attribute and GeoPackage read-back.
- Kept the original GeoJSON unchanged and removed the redundant CRS conversion;
  the script now verifies that the source is already in British National Grid.
- **Validation:** Ran the renamed script successfully. It confirmed one valid district,
  EPSG:27700, area 409,223,764.53 m² and an unchanged saved GeoPackage.

## 2026-12-06 - Processed layers and standalone mapping QA

- Added `02_sources/processed_layers/` as the shared location for copies of QA-passed
  GeoPackages. The boundary QA script now verifies its copy; the grid script reads
  the current boundary output and verifies its copied grid.
- Removed Folium map generation from the grid-processing script and added
  `02_sources/mapping_qa/create_layers_map.py`. It discovers each GeoPackage and each
  named layer in the shared folder, converts display copies to EPSG:4326, and adds
  each as a separately toggleable map layer. Source files remain unchanged.
- **Validation:** Boundary QA passed; grid QA retained 6,848 cells and reported no
  uncovered area, outside area or overlaps. The mapper discovered both GeoPackages
  and generated `02_sources/mapping_qa/processed_layers_map.html` with two map layers.

## 2026-12-06 - Explicit input and output paths

- Replaced all uses of `__file__` in the boundary, grid and mapping scripts with
  explicit paths relative to the repository root. README now states that commands
  must be run from that root.
- Updated the mapper path to `02_sources/` to match the current workspace.
- **Validation:** Re-ran the boundary, grid and map scripts from the repository root;
  each completed using the documented explicit paths.

## 2026-12-06 - Geohash and H3 comparison grids

- Added the approved direct dependencies `polygon-geohasher==0.0.2` and `h3==4.5.1`.
  The installed H3 version supports `h3shape_to_cells_experimental` with
  `contain="overlap"`; `polygon_to_geohashes(..., inner=False)` also worked with
  the actual Rushcliffe boundary.
- Added one sequential script, `04_model/01_generate_grids.py`. It converts the
  validated boundary to EPSG:4326 for cell selection, preserves complete cells,
  measures their areas and geometric centres in EPSG:27700, and checks identifiers,
  geometry, intersections and district coverage.
- **Results:** Geohash precision 7 generated 29,665 unique cells with mean area
  14,113.63 m². H3 resolution 10 generated 31,183 unique cells with mean area
  13,388.37 m². Both grids have valid non-empty geometries, every cell intersects
  Rushcliffe, and the uncovered district area is 0.000000 m².
- Saved the four requested GeoJSON and CSV outputs. Updated the existing Folium map
  to include the Geohash and H3 GeoJSONs as separate toggles; the generated HTML
  includes three layers (boundary, Geohash and H3) and is approximately 35.5 MB.
- **Validation:** Ran the generator and map script from the repository root. Both
  completed successfully; all in-script assertions passed.

## 2026-12-06 - Separate Geohash and H3 scripts

- Kept only Geohash generation in `01_study_area/rushcliffe_grid/01_generate_grids.py`
  and moved H3 generation into `01_study_area/rushcliffe_hex/01_create_rushcliffe_hex.py`.
- Both scripts use the existing validated boundary, preserve full cells and native
  IDs, and write their own GeoJSON and CSV outputs. The shared Folium map continues
  to discover both outputs as independent layers.
- **Validation:** Geohash generated 29,665 cells (mean 14,113.63 m²); H3 generated
  31,183 cells (mean 13,388.37 m²). Both scripts passed all assertions, with every
  cell intersecting Rushcliffe and zero uncovered area. The comparison map regenerated.

## 2026-12-06 - Grid outputs beside their scripts

- Changed both index generators to save GeoJSON, CSV and GeoPackage outputs in
  their own `01_study_area/` folders. Each script reads back its local GeoPackage,
  copies it into `02_sources/processed_layers/`, and verifies that mapped copy.
- Updated the Folium mapper to use the processed GeoPackages only, avoiding a
  second copy of the grids from the earlier root-level GeoJSON outputs.
- **Validation:** Both scripts passed their cell, intersection and coverage checks;
  their local and shared GeoPackages passed read-back comparisons. The HTML map
  regenerated with the boundary, Geohash and H3 layers.

## 2026-12-06 - Alternate map tile provider

- Replaced the blocked OpenStreetMap tile endpoint with Esri World Street Map
  tiles and added the provider's required attribution. CARTO was not used because
  the installed Folium version warns that CARTO tiles require an API key.
- Confirmed H3 uses resolution 10 in the separate hex-grid script.

## 2026-12-06 - Full H3 API collection boundary

- Read the current saved grid: 4,605 valid, non-empty cells at resolution 9. This
  supersedes the older resolution-10 figures above; the grid was not regenerated.
- Added `02_api_call_boundary.py`, using Shapely's union through GeoPandas to
  dissolve full cells without clipping or simplification. Established the requested
  provider/dataset folders with empty placeholders; no other sources collected yet.
- **Validation:** The saved GeoJSON contains one valid EPSG:4326 polygon, area
  431,574,685.34 m², with 22,350,920.80 m² beyond the district. Its metric symmetric
  difference from the full cell union is 0.00000143 m². An initial exact topology
  read-back assertion detected GeoJSON decimal rounding; the coordinate comparison
  now allows 1e-12 degrees. No source geometries were repaired or changed.
- Bounds (west, south, east, north): -1.278689253, 52.787199144, -0.810444659,
  53.037829214. Existing H3 source files remain untouched.

## 2026-12-06 - API bounding box and Green Belt

- Added the requested short bounding-box script around the saved H3 extent. All
  4,605 full cells are covered; the grid is valid and unchanged. Planning Data
  rejected the 30,361-character full-polygon URL (HTTP 414); the rectangle search
  succeeded. Exact full-cell filtering is applied locally, without clipping cells.
- Added the user-approved `requests==2.34.2` dependency. Downloaded seven current
  Green Belt features, retained original responses/metadata and verified the API
  count (uncapped, one page). Six polygons intersect the dissolved cell extent;
  Ashfield entity 610084 is a bounding-box false positive and is explicitly excluded.
- **QA:** No missing/empty/invalid geometries, duplicate IDs or missing required
  attributes. All seven start/end dates are blank; entry dates are retained. Saved
  six polygons in EPSG:27700 with verified local and map GeoPackage read-backs.
  Resetting the filtered table's row index resolved a read-back comparison failure;
  no source attributes were removed. Map dates need text serialisation for Folium.
- **Aggregation:** 61.00 m² of source overlap counted only once. All 4,605 original
  H3 IDs have a CSV row; 2,033 cells have mapped Green Belt. Unique coverage totals
  167,260,813.42 m², with percentages between zero and 100. Summed per-cell coverage
  agrees with the study-area union intersection within 0.1 m².
- **Limitations:** Zero means no coverage in this annual-return snapshot, not proof
  of no designation. No scores, weights or suitability model were added.
- **Git:** Boundary task committed as `8dde840`; HTTPS push failed because local
  Git has no credentials. The connected GitHub plugin is authenticated; checking
  whether it can publish the verified work without changing repository visibility.

## 2026-12-06 - Flood Zone 2

- Used the EA's current combined Flood Zones OGC API with the saved bounding box
  and `flood_zone = 'FZ2'`. Retained all 1,405 source features over two pages; IDs
  are unique and the returned count matches the API total. The retired services
  were not used. This current FZ2 band excludes the separately classified FZ3.
- **QA:** No missing/empty geometries or missing core attributes; all records have
  river as their source. Found 45 invalid source geometries. Recorded source and
  projected validity reasons and per-feature area changes in `geometry_corrections.csv`.
  Explicit structure-based `make_valid` removed collapsed zero-area remnants and
  corrected tiny self-intersections: summed absolute area change 0.167923 m².
  Checks require polygon results, no empties, <1 m² change per feature and <5 m² total.
  No original response was edited. Excluded 692 bounding-box false positives, listed
  in `outside_study_area.csv`; retained 713 full polygons and verified GeoPackages.
- The first union/overlay attempt processed large distant polygon sections and
  was stopped. The final script clips only a temporary constraint copy to the grid
  bounds, unions overlaps, and separates disconnected polygon parts for the spatial
  index. Checked sources and H3 cells remain intact. This changes no within-cell area.
- **Aggregation:** 4,605 H3 rows, 1,764 cells with FZ2 coverage, 15,838,334.29 m²
  total; maximum 96.991542%. Coverage totals reconcile independently within 0.1 m².
  The shared HTML regenerated with five layers; initial view uses study-area bounds.
- Large flood responses (about 42 MB) and checked GeoPackages remain local and
  are excluded from Git. Scripts, provenance, correction/exclusion audits and H3
  measurements are versioned. Collector guards check actual raw pages so a fresh
  checkout containing only provenance can still collect the data.
- **Limitations:** Present-day rivers/sea hazard ignoring defences; not an individual
  property flood assessment. Other flood sources and climate change are not included.

## 2026-12-06 - Flood Zone 3

- Collected 1,212 FZ3 polygons from the current EA service in two pages, with a
  complete count and unique IDs. All are river-source features. No missing/empty
  geometries or missing core attributes. Explicitly audited 26 invalid source
  geometries; structure-based corrections changed total absolute area by 0.017592 m²,
  within the same strict checks used for FZ2. Original responses are retained locally.
- Retained 667 full polygons intersecting the H3 extent; 545 bounding-box false
  positives are listed separately. Local/map GeoPackage read-backs passed.
- **Aggregation:** All 4,605 H3 cells have a row; 1,744 have FZ3 coverage, totalling
  65,030,598.00 m². Percentages range from zero to 100 and total coverage reconciles
  within 0.1 m². The shared map regenerated with six layers.
- A diagnostic found 75.743 m² of pairwise overlap between the two checked source
  bands (including off-study-area sections). They are separately classified bands,
  but boundaries are not perfectly disjoint; do not simply sum their areas to make
  a combined flood extent without taking a union. No combined score is calculated.

## 2026-12-06 - Conservation areas

- Planning Data returned 109 current features in two pages; count and unique-ID
  checks passed. Retained 38 polygons intersecting the H3 extent; excluded 71
  bounding-box false positives with IDs/names recorded. No missing/empty/invalid
  geometries or missing required attributes; 45 start dates and all end dates blank.
- **Source assessment:** Retained source quality labels: 33 `authoritative`, five
  `some`, recorded by entity in `source_quality.csv`. One exact duplicate geometry
  exists under different entity IDs, and other polygons overlap. All original
  attributes/features remain traceable; aggregation dissolves these overlaps once.
  The less certain labels mean this is mapped coverage, not a verified exhaustive
  list of current legal designations.
- Mixed blank/date strings were parsed differently across API pages by the file
  reader. QA now constructs directly from the original GeoJSON features, preserving
  source date strings. Read-back compares matching column order because GeoPackage
  moves geometry to the last column; geometry and source values are unchanged.
- **Validation:** Local/map GeoPackage checks passed. All 4,605 H3 rows present,
  357 with mapped coverage, 11,720,504.20 m² total, zero–100% coverage. Dissolve
  removes 486,487.19 m² of repeated source area across the retained full polygons.
  Summed cell coverage reconciles within 0.1 m²; shared map contains seven layers.
- **Publishing:** The authenticated GitHub plugin rejected repository writes with
  HTTP 403 `Resource not accessible by integration`. Command-line HTTPS Git also
  lacks credentials. Local commits are retained; publishing requires GitHub write access.

## 2026-12-06 - ONS Output Areas and Census 2021

- The older ONS BFC V8 item/service returned permission/token errors. Used the
  current ONSGeography-owned public `2021_OA_Boundary` service, layer 0 (full-resolution
  BFC). Its portal is Alpha and metadata recommends the older portal until March
  2027; this limitation and the actual replacement item/service are retained in provenance.
- Collected all 2,335 bounding-box matches in three pages, checked against the
  service's count query and unique object IDs. Retained 488 full Output Areas;
  1,847 false positives are recorded. No missing/empty/invalid geometry, duplicate
  codes or missing area attributes. Calculated areas agree with source attributes
  within 1 m². The OA union covers the full H3 extent with no measured gap and
  negligible numerical overlap. GeoPackage promotes Polygon rows to MultiPolygon;
  QA verifies topological equality and unchanged attributes rather than wrapper type.
- Saved 8,017 OA/H3 intersections with full-OA area denominators and overlap
  fractions. Every one of the 4,605 full H3 cells has 100% OA coverage to six decimals;
  summed overlap area reconciles with grid area within 1 m².
- Queried official ONS Census 2021 API TS001 (usual residents by residence type)
  and TS003 (household composition), edition 2021/version 1, for all 488 OAs in
  batches of 50. All 20 responses are retained; no blocked/suppressed areas or
  incomplete batches. QA checked 976 TS001 and 7,320 TS003 category observations,
  unique area/category combinations and non-negative, non-missing values. TS003's
  `-8` does-not-apply category totals zero and is excluded from household totals.
- **Aggregation:** Simple area-weighted allocation assumes uniform population and
  households inside each OA, retaining fractional estimates. All 4,605 H3 rows
  have estimates: total allocated population 127,522.98 and households 53,633.12.
  Border OAs contribute only their overlapping share. Population density uses full
  cell area in km². Checked statistical GeoPackages passed read-back after matching
  column order; no geometries or source values were changed.
- **Limitations:** Figures refer to 21 March 2021 and include statistical disclosure
  control. Uniform density is especially weak for rural OAs; estimates are not
  observed H3 or UPRN counts and are not current population. No UPRN weighting is
  used because the OS input has not been supplied. Large OA geometry stays local;
  scripts, source metadata, lookups, source statistics and H3 CSVs are versioned.

## 2026-12-06 - OpenStreetMap roads and pending transport sources

- The first road POST returned HTTP 406. A GET with a meaningful project
  User-Agent succeeded: 47,576 ways returned in one bounding-box query, with no
  Overpass error remark. Original response, tags, query, access time, source
  timestamp and ODbL attribution are retained. Large road geometry stays local.
- **QA:** No missing/empty/invalid geometries or duplicate IDs. Reported 25,997
  missing road names without filling/removing them. Motorway/trunk classes were
  not queried; excluded 4,202 explicitly private/no-access or motor-vehicle-restricted
  ways across the full response. 33,845 ways do not intersect the exact H3 extent.
  Exclusions overlap; the retained total is 12,122 ways. Every excluded ID and both
  reasons are recorded. Unknown access tags (42,419) are not proof of public access.
- Read-back checks detected that GeoJSON decoded nested tag JSON as dictionaries;
  QA now serialises these explicitly as JSON text for GeoPackage. No tag values
  are dropped. Both checked copies passed round-trip checks.
- **Aggregation:** All 4,605 H3 rows present; total unique within-cell road length
  1,174,740.83 m, independently reconciled within 0.1 m. Straight-line distances
  from full-cell centres range 0.01–1,418.96 m. Flagged 347 cells where an uncollected
  outside road could be closer. Counts/lengths are mapped-road measures, not routes,
  verified site access, road capacity or development scores.
- Station requests failed: main Overpass endpoint HTTP 502; old Kumi/current
  Private.coffee mirror returned HTML database runtime errors despite HTTP 200.
  Retained the error in `railway_stations/raw/failed_response.txt`. Amenity query
  (schools, doctors, hospitals, supermarkets) also returned HTTP 502. No source
  data, checked layer or H3 CSV is claimed for either dataset. Their three scripts
  parse successfully but need real-data validation after a successful response.
  Collectors reject non-JSON/runtime-error responses instead of treating them as zero.
- Shared map generated with ten checked layers. Full-detail output was 127.7 MB;
  clipping only flood display copies to API bounds and simplifying by 1 m reduced
  it to about 110.4 MB. This is explicitly labelled on the map; checked sources and
  all measurements retain full detail. The map starts with boundary/H3 visible;
  other layers can be enabled individually. HTML structure/layer controls checked;
  browser rendering has not been tested.

## 2026-12-06 - Manual Open UPRN and optional Open Roads

- OS documentation confirms Open UPRN is a free full-GB supply with no AOI order.
  Did not build a national downloader or claim a download. Added a chunked local CSV
  loader, point QA and H3 lookup/count script, plus exact download/file instructions.
  Existing libraries suffice. Syntax checks passed; running the loader correctly
  stopped with a clear missing-file error. No UPRN source, lookup, counts or checked
  map layer exists yet; the full workflow remains unvalidated without the real input.
- Open UPRN uses British National Grid X/Y coordinates, not its ETRS89 latitude/
  longitude fields. Exact shared-edge point assignments use the first native H3 ID
  and record ties. UPRNs are addressable locations, not occupied dwellings/households.
- Investigated OS Open Roads. It could provide independent network comparison but
  duplicates current length/proximity measures and does not establish site access.
  Recorded the decision not to collect a second road dataset at this stage.

## 2026-12-06 - Final source-stage verification

- All 36 Python scripts parse and project TOML is valid. All seven completed
  `h3_features.csv` files have exactly the original 4,605 unique native H3 IDs in
  the same order, with no missing values and non-negative numeric measurements.
  H3 IDs remain resolution 9. SHA-256 checks confirm the original H3 CSV, GeoJSON
  and GeoPackage are byte-for-byte unchanged.
- Regenerated the shared HTML and verified all ten named layer controls and the
  flood-display explanation. Browser interaction remains untested. No H3 CSV exists
  for unavailable stations, amenities or UPRN; none is reported as collected.
- `git diff --check` passed. Completed stages and the documented pending workflows
  are committed locally. Push remains blocked by missing Git HTTPS credentials and
  the connected integration's HTTP 403 write denial; no successful push is claimed.

## 2026-12-06 - Independent H3 proximity calculations

- Inspected the saved resolution-9 grid (4,605 cells), the four constraint area
  fields, seven source aggregation CSVs and road data. No further planning
  constraints exist. UPRN counts, station counts and amenity counts are still
  absent; no source data was acquired or fabricated for this task.
- Added three sequential standalone scripts in root `03_proximity_calculations/`,
  using existing GeoPandas/Shapely/H3/pandas and standard-library queues/heaps.
  No dependencies, helper modules, model, scores or exploration were added.
- **Spatial proximity:** Multi-source BFS from positive area coverage, plus known
  outside-grid source intersections within the API box. Search paths use ordinary
  H3 neighbours without a district/grid barrier. Retained canonical original seed
  membership from source CSVs. Outside seeds: Green Belt 1,513, FZ2 367, FZ3 497,
  conservation areas 520. All original cells reached; maximum distances respectively
  28, 8, 8 and 13 steps. Planning context uses all geometry-checked collected pages;
  flood context uses full corrected polygons, avoiding invalid original raw features.
- An initial check detected invalidity after projecting detailed corrected flood
  geometry to WGS 84. The final method keeps source polygons in their validated
  native CRS and projects only simple temporary H3 cells. No repairs or source
  geometry changes were made. Positive polygon-interior intersection excludes
  boundary-only touches, matching positive area coverage.
- **UPRN proximity:** Separate BFS measures for >=1 and >20, with the threshold
  defined at the start. Supports extra counted external H3 IDs. Both actual columns
  are null because the count CSV is unavailable; no assumption of zero population.
- **Road approximation:** Reused all eligible collected roads, including those
  previously excluded only for being outside the saved grid. Same class/access-tag
  rules as road QA; missing/invalid geometry and duplicate IDs are rejected. Native
  road presence agrees exactly with the 2,140 positive-coverage original cells.
  The finite graph has 9,604 cells (4,999 temporary external neighbours), 5,183
  road cells and 7,968 undirected shared-edge links. Geometry must meet a common
  edge; occupied-cell adjacency alone is only an explicitly labelled fallback if
  geometry is unavailable. Graph adjacency and symmetry assertions pass.
- A multi-source BFS records every equally nearest road attachment. Multi-source
  Dijkstra propagates destination costs over unit road edges because final off-road
  exit costs can differ. Origin access cost is added; destination presence overrides
  to zero. All original road-access distances exist. Five actual destination
  distance columns are null because counts are unavailable, not unreachable zeros.
- **Limits:** All proximity is to known mapped data. More distant uncollected
  features and road connections outside the API box are unknown. Flood context
  excludes wholly external raw polygons removed by earlier QA filtering. Road
  connectivity within a cell, grade separation, one-way travel and legal/site access
  remain unresolved; this is H3 accessibility, not accurate routing. UPRN concentration
  is not an official urban classification. ONS variables are excluded.
- **QA:** All scripts ran. All three CSVs preserve every original ID, ordering and
  uniqueness; new columns end in `_steps` and contain only non-negative whole
  steps or nulls. Zero membership matches positive original coverage exactly.
  Original H3 files and all seven source aggregation CSVs match committed Git
  object hashes. Temporary, clearly synthetic fixtures verified exact ordinary H3
  distances, external seeds, paths across sparse original cells, thresholds 1/20/21,
  rejection of duplicate/missing IDs and negative counts, initial+road+final cost,
  destination zero, weighted exits, tied entrances and disconnected adjacent roads.
  Fixtures were removed and did not replace repository inputs or real outputs.

## 2026-12-06 - Proximity output location

- Moved the three proximity CSVs into `03_proximity_calculations/` beside their scripts.
  Updated script destinations and README. Verified byte-for-byte preservation of
  the CSVs and valid Python syntax; no analytical calculations were rerun.

## 2026-12-06 - Final preparation, stage 1: OSM source diagnosis and repair

- Initial diagnosis (`02_sources/outputs/qa/historical/initial_collection_diagnosis.csv`)
  confirmed no successful station/amenity collection, checked files or H3 counts.
  Existing destination columns were entirely null (4,605 rows); new categories had
  no fields. The cause was missing source data, not a demonstrated routing failure.
  UPRN counts remain absent; no new UPRN measurements are invented.
- Added user-approved OSMnx 2.1.2 for standard node/way/relation geometry handling.
  The first attempted 2.2.0 installation correctly refused Python 3.11; used the
  compatible version without changing Python or other existing pinned packages.
- Collected amenity OSM XML in one enclosing-area query derived from the dissolved
  API boundary: 1,475 point/polygon/multipolygon features. Complete XML and collected
  attributes are retained locally; checked files retain useful tags and full geometry.
  OSMnx constructs real polygons rather than the old bounding-box centre substitutes.
- Station XML requests returned HTTP 502. A genuine successful diagnostic JSON
  response had already been retained, so reused that exact response (19 station/halt
  nodes). Five tourism nodes were excluded by recorded tag rules. Retained 14 regular
  passenger station nodes, including all five expected Rushcliffe names and nine
  external context stations. This node-only fallback can miss area-only stations.
- Geometry/null/empty/ID checks passed. Deduplication requires a shared specific
  category, matching non-empty name/stable identifier, and geometry within 25 m in
  EPSG:27700; prefers footprints over nodes. Seven removals (five school and two park
  representations) are recorded in `duplicate_facilities.csv`, with merged category
  flags. Unnamed features are retained. No uncertain identity is merged by location alone.
- Retained 1,468 amenity facilities: 292 schools, 106 doctors, 15 hospitals,
  51 clinics, 171 healthcare facilities in the combined non-additive union, 122
  pharmacies, 111 supermarkets, 461 convenience stores and 311 parks. Broad healthcare
  intentionally overlaps its subcategories; it is never added to them as a total.
- Facility counts use one representative point of the study-area part (or collection
  box part for external features). Whole-geometry boolean presence identifies all
  touched cells without counting a large facility several times. Saved all 4,605
  original H3 rows plus a separate 9,604-cell context table for each dataset; assignments
  reconcile with retained facilities. Source and map GeoPackages pass read-back QA.
- Collection remains volunteered mapping, not confirmed capacity or an exhaustive
  register. Duplicate matching is conservative and cannot resolve every representation.

## 2026-12-06 - Final preparation, stage 2: proximity rerun

- Reran all three existing scripts. Spatial constraints remain unchanged, with every
  original ID retained and all known-presence cells at zero. UPRN columns remain
  null because counts are absent. No demographic proximity is calculated.
- Road accessibility now uses the full station/amenity context tables and their
  whole-geometry presence flags, not only representative-point counts inside the
  original grid. Added ordinary unrestricted BFS distances for each destination
  category as a comparison; initial and final road-access costs remain included.
- All nine station/amenity ordinary proximity fields have 4,605 valid values.
  Approximate road accessibility has 4,353 valid / 252 null values for stations,
  schools, doctors, hospitals, healthcare, pharmacies and supermarkets; convenience
  has 4,362 / 243 and parks 4,385 / 220. All have measured destinations: remaining
  nulls are disconnected nearest-road attachments in this approximation, not missing
  collections. No values were filled with zero to conceal these gaps.
- The existing graph has 96 road components and 50 isolated road cells. Saved
  component sizes, cell membership and affected original origins for diagnosis.
  Closest-road attachment can prevent reaching a different component; omitted
  trunk/motorway roads and collection bounds may also overstate isolation. These
  are graph limitations, not a real-world routing or access assessment.
- Added H3 steps to the collection-context edge and per-destination boolean flags
  where outside data could shorten measured distances. Null routes retain null
  flags rather than being labelled safe from edge effects.
- **QA:** All original IDs/order preserved, zero ordinary proximity matches actual
  point/footprint presence, no negative/fractional steps, and every measured road
  distance is at least its ordinary H3 counterpart. Valid/null and min/median/max
  results are saved in `03_proximity_calculations/outputs/qa/proximity_summary.csv`.
- Source stages and proximity are committed locally. Required HTTPS pushes still
  fail because command-line Git has no credentials; no successful push is claimed.

## 2026-12-06 - Final preparation, stage 3: TS007A ages

- The ONS API used for TS001 returned 404 for TS007A; a Nomis mnemonic API lookup
  did not return a dataset definition. Used the official Nomis bulk download
  instead: a straightforward 5.7 MB archive, retained locally with SHA-256 and URL.
  Selected the OA member (188,880 national rows), retaining all 488 matching OAs.
  Year/geography, duplicate/missing identifiers and numeric nonnegative whole counts passed.
- Preserved all 18 original five-year bands (0–4 to 80–84, plus 85+) and their
  published total. The age-band sum equals the TS007A total for every selected OA.
  TS001 totals differ in 392 OAs, with signed differences −8 to +7; five exceed
  the initial 5-person/2% review threshold. Reviewed those IDs and the matching
  source year. Both tables are published independently with disclosure control;
  the difference is consistent with that documented limitation, not proof of a
  specific per-OA mechanism. Reported all differences without altering either table.
  Removed the unjustified requirement that independent tables satisfy that hard
  equality tolerance; retained the audit/review flags and within-table checks.
- Reused existing OA/H3 fractions with full OA denominators. Saved 48 age variables
  for all 4,605 cells: estimated total, every original band count/percentage, six
  mutually exclusive requested summaries (including 20–34) and coverage. The 15–19
  original band and summary share one field. Percentages divide estimated counts
  by the TS007A estimated total, not TS001 or averaged OA percentages.
- **QA:** No missing real-data totals or percentages; nonnegative estimates and
  0–100% checks passed. Temporary fixtures independently checked counts-first ratios,
  mutually exclusive summaries, zero-population null percentages and incomplete-
  coverage null estimates. Checked geographic files/read-backs passed and were
  copied into the existing inspection workflow.
- These are 21 March 2021 area-weighted contextual estimates, with uniform density
  assumed inside each OA. They are not observed H3 or UPRN ages and are not a
  housing-need or suitability measure. No demographic proximity was introduced.

## 2026-12-06 - Final preparation, stage 4: combined H3 dataset

- Added `04_model/01_combine_data.py`, starting with the native H3 IDs and saved full
  cell areas. Thirteen one-to-one left joins matched all 4,605 IDs each: ten available
  source H3 datasets and three proximity CSVs. The original grid order is preserved;
  no row multiplication, duplicate IDs, suffix collisions or geometry columns.
- Saved `04_model/outputs/h3_modelling_dataset.csv`: 4,605 rows, 131 columns. Preserved
  all available measurements/counts/estimates and proximity. Boolean flags are
  encoded 0/1 for an ordinary numeric pandas CSV, with nulls retained. No UPRN
  count field was created because its source file is absent.
- **QA:** Numeric feature types, finite nonnegative values, integral counts/steps,
  coverage and age percentages within 0–100 allowing only 1e-8 numerical rounding,
  CSV read-back and complete ID preservation passed. Dictionary, join matches and
  valid/null counts for every field accompany the output. A final independent check
  initially read while the CSV writer was still running; after waiting for completion,
  the complete file passed. Read-back validation normalises pandas' null types only;
  no data is imputed or changed.
- Missingness is explicit: 13,664 entries across 20 fields—9,210 unavailable UPRN
  proximity values, 2,227 unreachable graph routes and 2,227 associated unassessed
  boundary flags. Every other field, including all age fields, is complete. The
  distinctions between observed source zeros, missing inputs and graph reachability
  are retained and documented, rather than globally filling nulls.
- Verified all original H3 files plus pre-existing constraint/ONS source CSVs against
  their recorded SHA-256 hashes: unchanged. All changed/new Python scripts parse.
  The regenerated shared map contains 13 layers, including corrected OSM features
  and age geography; HTML structure checked, browser interaction untested.
- Stopped at data preparation: no EDA, feature selection, PCA, scores, weights or
  suitability modelling. All stages are committed locally; required HTTPS pushes
  remain blocked by missing GitHub credentials, without overwriting remote history.

## 2026-12-06 - Complete official Open UPRN collection and counts

- Null UPRN proximity traced to the absent national file; the previous collector
  required manual input. Used the documented OS Downloads API for the full GB CSV
  (no key needed), not an unsupported spatial query. Downloaded October 2026 supply,
  619,869,247 bytes; published MD5 `3a03b33581161dfd619fc3f8fe52d4ec` matched.
- Read all 41,712,217 rows directly from the ZIP in 500,000-row chunks. Coordinates
  were nonmissing and finite nationally. Selected 449,967 bbox candidates; these
  passed unique/nonmissing valid UPRN and valid EPSG:27700 point checks. No global
  national-identifier duplicate check is claimed. No new libraries were needed.
- Exact dissolved-footprint filtering retained 88,198 points, with 442,547 separately
  retained across the API box for external context. Reused native H3 polygons and
  generated temporary outside context only. Distinct lookup assignments reconcile
  exactly to both outputs; no shared-edge ties occurred. All 4,605 native IDs were
  preserved once; counts are integral, nonnegative and complete.
- Verified full source coverage permits 1,927 genuine empty cells. There are 2,678
  nonempty cells and 641 with strictly more than configurable 20 UPRNs. Added both
  boolean flags; these represent addressable locations, not households or homes.
  Context edge cells remain partly collected. Point-level files/lookups and national
  archive stay locally retained and Git-ignored; H3 summaries/provenance are versioned.

## 2026-12-06 - Complete UPRN proximity, audit missingness and combine

- Ordinary multi-source BFS now uses the verified native and context UPRN counts.
  Added any-UPRN and strictly >20 targets to the existing road graph search, with
  initial access and final exit costs. Ordinary UPRN fields remain solely in script
  02; road fields and boundary uncertainty flags remain in script 03. No routing
  framework or statistical-variable proximity was introduced.
- Four UPRN measures (valid/null/min/median/max): ordinary any 4605/0/0/0/3;
  ordinary >20 4605/0/0/2/9; road any 4605/0/0/0/4; road >20 4385/220/0/2/16.
  Exact seed/zero checks passed for both categories and both methods; threshold
  routes cannot be shorter than any-UPRN routes, and road cannot beat ordinary.
- Independently checked every available destination's route nulls against component
  membership. All are explained by no qualifying destination attached to any of
  the origin's nearest road components; retained these nulls, not invented links.
  Added this assertion to the existing script and a plain-language audit reason.
  The graph remains 5,183 road cells, 7,968 links, 96 components. Station/amenity
  destination sources are populated, all ordinary distances are complete, and
  existing road-route null totals are unchanged.
- All three proximity outputs preserve the original 4,605 IDs exactly once, with
  integral nonnegative steps. All four planning/flood zero sets match positive
  source coverage. Existing source measurements and native H3 files passed
  SHA-256 comparison unchanged. Sorted the component-cell audit for stable output.
- Fourteen one-to-one joins regenerate 4,605 rows and 140 fields, including counts,
  flags, all four UPRN proximities, stations/amenities and complete age estimates.
  Saved/printed null counts and percentages for every field; step summaries also
  include null percentages. Remaining 4,894 missing entries are 2,447 explained
  road routes plus their 2,447 boundary flags, across 20 fields. No unexplained
  missingness remains to block EDA; no values were imputed or source fields altered.
- UPRN collection committed locally as `4133dbc`; required push failed because
  HTTPS Git has no username/credentials. Remote history was not overwritten.

## 2026-12-06 - Catch up and optimise the interactive interview maps

- Reviewed current instructions, logs, tracked files and local outputs afresh. New
  local commit `78bc94b` supplied an executed EDA notebook, weighted suitability
  notebook, saved scores/ranks, sensitivity scenarios and 22 candidate summaries.
  Documentation still described a pre-EDA state; updated the current overview
  without replacing the historical records. No analytical notebooks were rerun.
- Diagnosed map size from the existing map-generation cells: explorer merged all
  source attributes into every feature despite only using a subset on hover;
  suitability merged the complete results table. Long coordinate precision and
  unused grid/analytical properties added avoidable bytes. The original maps were
  26,298,749 and 28,387,580 bytes, respectively.
- Added one independent `06_final_submission/maps/create_maps.py`, using existing GeoPandas,
  Folium and pandas. Explorer embeds H3 ID plus exactly six values once, with one
  dropdown-restyled geometry layer: Green Belt %, Flood Zone 3 %, ordinary >20-UPRN
  steps, nearest-road steps, supermarket road-cell steps and age 20–34 %. Selection
  follows the EDA's redundancy findings, avoids the paired flood/service signals,
  and spans policy, hazard, settlement, access and demographic context. A small
  six-field rank-association check found maximum absolute association about 0.47;
  no EDA/model execution or change to factor selection/weights was involved.
- Suitability uses only 11 properties including ID, score/rank, saved eligibility
  flags, candidate ID, reasons and two explanatory coverage values. Reconstructed
  candidate DISPLAY outlines from saved group membership and existing polygons;
  did not regroup, score or rank cells. All 22 groups and 374 candidate cells match
  saved summaries; 3,732 eligible and 873 excluded cells remain unchanged.
- Both maps retain all 4,605 existing H3 features. Coordinate rounding affects only
  display copies, at six decimal places; maximum H3 displacement checked at 0.065 m.
  Attribute read-back from prepared feature objects matches the saved CSVs for
  every field/row, including nulls. Colour tails alone are capped where labelled;
  tooltip values are retained. Missing routes remain distinct from zero.
- Replaced both generated maps: explorer about 2.34 MB (91% smaller), suitability
  about 3.10 MB (89% smaller). Moved creation out of notebook map cells and removed
  their old outputs/full-HTML read-back checks. The notebook prints the separate
  script command and paths, with only existence/size checks when maps are present.
  Analytical cells, EDA notebook, all CSVs and spatial inputs passed unchanged
  comparisons. Notebook schema and edited Python syntax checks passed.
- Removed only obsolete ignored `02_sources/processed_layers_map.html`
  (19,014,164 bytes), superseded by the current source inspection map. Preserved
  `02_sources/outputs/data_layers.html` (119,904,347 bytes): useful detailed source QA, still
  large and outside this demonstration-map optimisation. No analytical file removed.
- **Browser QA:** Used Chrome headless to open each new `file://` map, without a
  Python content server or rendering inside VS Code. Exercised all six dropdown
  options, verified tooltips, the 252 grey unreachable supermarket cells and real
  zeros, one visible H3 layer, score gradient, exclusions and 22 candidate groups.
  Saved-score samples agree exactly; no page JavaScript exceptions. Inspected
  screenshots and moved the boundary outline above cell fills. Final checks passed;
  compact audits are in `06_final_submission/outputs/map_summary.json` and `browser_qa.json`.
- Internet is still required for CDN assets/Esri tiles; these are local standalone
  HTML files, not fully offline bundles. Large HTML stays Git-ignored and is
  reproducible from the saved inputs. No new mapping dependencies were needed.
  Recorded the previously approved Matplotlib/ipykernel/nbclient versions as an
  optional EDA extra, matching the installed, successfully checked environment.
- Completed changes committed locally. Required `git push` failed again with
  `could not read Username for https://github.com`; HTTPS credentials are absent.
  No successful push or remote overwrite is claimed.

## 2026-12-06 - Final evaluation, stage 1: sensitivity correction and internal validation

- Corrected the scenario top-decile selection: select scores at/above each eligible
  90th-percentile threshold, rather than large numerical ranks (the bottom decile).
  Kept all original factors, weights, scaling, 50% FZ3 screen and boundary rules.
  Compared the same eligible H3 IDs, retained threshold ties, checked a tied example
  and exported retention (shared/baseline), Jaccard (shared/union) and rank Spearman.
- Executed all 15 code cells of the existing model notebook. Baseline: 374/374 shared,
  100% retention, Jaccard 1, Spearman 1. Transport/services: 341 shared, 91.1765%,
  Jaccard 0.837838, Spearman 0.958600. Environment: 343 shared, 91.7112%, Jaccard
  0.846914, Spearman 0.949365. All select 374 of the same 3,732 eligible cells; no
  real-data threshold ties. Saved the corrected `sensitivity_analysis.csv`.
- Integrity checks passed: all 4,605 native IDs, complete bounded factors, weights
  sum one, score arithmetic/ranking direction, eligibility/excluded scores, inclusive
  candidate selection, 22 connected H3 groups and zero candidate area outside the
  native district geometry. Source/grid/proximity files were hash-checked unchanged.
  Baseline scores, all saved ranks and candidate CSVs compare unchanged to the
  previous outputs within 1e-12; Git confirms no changes to either baseline CSV.
- Added a final evaluation section and concise CSVs/charts in the established output
  folder. Eligible score mean 0.675379, median 0.669646, SD 0.131357, range
  0.309417–0.995031; top threshold 0.856494. Largest top-vs-other weighted gaps are
  settlement (+0.093329), service (+0.067528) and road access (+0.054498). These are
  descriptive contributions under chosen weights, not causal importance.
- Candidate plausibility: 366/374 contain UPRNs, 329/374 (87.97%) exceed 20; median
  135.5 versus 1 in other eligible cells. Group 22 (Radcliffe station centroid cell)
  has 28 cells, score 0.952170 and 4,953 UPRNs; group 14 near Bingham station has
  58 cells, score 0.945476 and 8,125 UPRNs. Station references are geographic anchors,
  not routes/settlement boundaries. All 22 groups retain explicit unknown parcel
  availability. Accessibility of established development must not be presented as
  proof of available land; brownfield/infill potential is not established either.
- Two static charts inspected as readable. Notebook schema/execution passed, with
  no errors or embedded interactive maps. No external ground truth, predictive
  accuracy claims, new data/dependencies or changes to planning assumptions.
- Latest request ends mid-Stage 4; requested its remainder and the original brief
  before claiming full submission compliance. Evaluation proceeds independently.

## 2026-12-06 - Final evaluation, stage 2: one-page findings

- Created `06_final_submission/01_findings_summary.md` and a matching 42 KB
  one-page A4 PDF. Used existing Matplotlib and a short renderer reading the Markdown;
  no extra packages, screenshots or HTML maps. Assertions check rendered text bounds.
- Cross-checked counts, score statistics, threshold, corrected sensitivity, group
  22/14 locations/UPRNs/designations and the 329/374 existing-development proxy
  against Stage 1 CSVs. Distinguished accessibility from unknown parcel availability,
  weights from empirically validated preferences and internal from external validation.
- `pdfinfo` confirms one 595.274 × 841.889 point A4 page. Rendered and inspected the
  page; text is readable and all five sections/closing limitations remain inside
  margins. PDF text extraction includes the final paragraph and source/date footer.
- The original assessment brief and remaining Stage 4 text are still requested.
  The summary uses the supplied objective and verified results; a specific personal
  Rushcliffe-selection rationale is not invented. Full original-brief compliance
  remains unverified pending that material. Stage 1 commit `bed95fd` is local; its
  required HTTPS push failed with missing username/credentials.

## 2026-12-06 - Final evaluation, stage 3: interview walkthrough

- Added `06_final_submission/interview_walkthrough/01_interview_walkthrough.ipynb`: ten short
  sections, eleven code cells and a speaking note per section. Suggested timings
  total 600 seconds; actual spoken delivery still requires the user's rehearsal.
  Reads existing outputs and uses lightweight descriptive/score checks only; no
  APIs, H3 generation, candidate grouping or model fitting. Original implementation
  paths are supplied at the relevant points. Interactive maps are paths only.
- Covers the study area, five source providers, real ID/geometry/CRS/coverage QA,
  coverage versus H3 steps, EDA distributions/redundancy, seven factors/weights,
  headline results, corrected sensitivity/contributions, existing development and
  unassessed land availability. Includes a small saved static study-area map.
- Executed all eleven cells in order without errors: 16.82 seconds; maximum resident
  memory reported by the system timing tool 218,888 KB (about 214 MiB). Notebook is
  about 412 KB and contains four static PNG displays, no map iframes. Ten section
  headings, speaking notes, complete execution counts and 600-second outline
  passed checks; static figures were reviewed for readability.
- User supplied the remainder of Stage 4: Python implementation, suitability map,
  candidate summary and one-page findings, plus a linked submission README. The
  separate original employer brief was not supplied/found; final checks will state
  that scope rather than invent additional requirements or a selection rationale.
- Findings stage committed as `10cdc13`; required push still fails because HTTPS
  Git has no username/credentials. No large HTML has been staged.

## 2026-12-06 - Final evaluation, stage 4: submission entry point and QA

- Added short `06_final_submission/README.md` with direct links to the one-page
  PDF/Markdown, model, corrected evaluation, candidate summary, small maps and
  walkthrough. No raw data or source-QA HTML copied. Described local ignored map
  handover/rebuild instructions and internet-dependent basemap assets.
- Verified every entry-point link, one-page A4 metadata and all numerical summary
  headlines from extracted PDF text. Both notebooks have complete execution counts
  and no error/interactive-map outputs. The walkthrough's timings total 600 seconds.
- Reopened the two EXISTING map files in Chrome via file URLs. Six explorer choices,
  4,605 features, missing-versus-zero colours, scores, exclusions, 374 candidate
  cells and 22 groups passed browser checks with no JavaScript exceptions. Baseline
  score/rank/candidate CSVs are bit-for-bit unchanged, so maps were not regenerated.
  They remain 2,338,831 and 3,098,792 bytes. Prepared values were already checked
  for all rows; browser score samples continue to match the saved CSV exactly.
- Final `submission_qa.json` records file/link/PDF/notebook/browser results, corrected
  sensitivity and scope. All protected existing source/grid/proximity/baseline CSV
  hashes remain unchanged; no tracked HTML or >100 MiB blobs in pending commits.
- The four items in the supplied full Stage 4 checklist are present. Review of the
  separate original employer assessment brief is BLOCKED because that document
  was not supplied/found; no claim of full original-brief compliance is made.
  A personal Rushcliffe-selection rationale was not invented. Spoken timing is a
  suggested outline and still needs the user's rehearsal. External validation and
  parcel-level availability remain absent, explicitly explained in the findings.
- Completed earlier stages are local commits `bed95fd`, `10cdc13`, `2410d76`;
  required pushes failed with missing HTTPS username/credentials. Final handover
  is ready locally; publishing still requires authenticated Git/VS Code.

## 2026-12-06 - Six-stage cleanup: inspection and protection

- Clean working tree at `fae19ab`; created local tag `checkpoint-before-six-stage-cleanup`
  before reorganisation. Recorded SHA-256/size for 240 existing files, including
  ignored raw archives, checked data and local HTML; manifest retained in `/tmp`.
- Baseline: 4,605 original IDs, 140 combined fields, 3,732 eligible cells, 374 top
  cells, 22 groups; corrected retention 100/91.1765/91.7112% and Jaccard
  1/0.837838/0.846914. Protected scores, candidates, every scenario rank and all
  original source/spatial files for subsequent regression comparison.
- Verified round-trip CSV parsing exactly reproduces stored baseline ranks for the
  independent evaluator. Plan: model exports baseline scores/groups and weights;
  evaluation reads these and writes diagnostics/scenario ranks separately. No
  new factor, assumption, source collection or grid generation is authorised here.
