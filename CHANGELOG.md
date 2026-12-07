# Changelog

## 2026-12-07

- Added an editable one-page Word findings document and replaced the standalone
  results package's PDF with the DOCX; retained the PDF print export in the project.

## 2026-12-06

- Audited the six-stage submission, refreshed the one-page findings/QA manifest,
  and prepared full/results archives plus the separate interview-preparation documents.
- Added the Stage 05 EPC source workflow, H3/UPRN QA and executed retrospective
  comparison outputs; integrated verified findings into the walkthrough and
  one-page summary without changing the model.
- Added a root-level `requirements.txt` with pinned runtime and notebook dependencies.
- Organised the repository into six numbered stages with local outputs, updated
  paths/ignore rules and trackable small final maps; original data is retained.
- Separated the eight-cell independent evaluation from seven-cell model creation,
  moving scenario ranks while preserving every original numerical result.
- Reviewed 45 Python scripts/four notebooks, clarified inputs/outputs and units,
  removed redundant placeholders, and rewrote the interview README with Mermaid.

- Added the final submission entry point and verified PDF/notebook/link/map QA audit;
  original employer-brief review remains pending because that document is unavailable.

- Added and executed the ten-section interview walkthrough with speaking notes and
  small static figures, using saved results and no embedded interactive maps.

- Added a verified one-page A4 findings summary, Markdown source and simple PDF renderer.

- Corrected reversed sensitivity top-decile selection; added executed model integrity,
  score/contribution charts and candidate plausibility evaluation without changing baseline scores.

- Added a separate, validated map script: six-variable explorer reduced from
  26.30 to 2.34 MB; suitability map from 28.39 to 3.10 MB, retaining saved results.
- Removed map construction/full-HTML read-back from the modelling notebook and
  deleted an obsolete generated QA HTML, preserving analytical files and source QA.
- Recorded approved optional EDA/Jupyter packages and current executed model outputs.

- Completed all four UPRN proximity measures, explained graph-unreachable routes,
  and rebuilt the 140-field combined dataset with per-field null percentages.

- Completed official Open UPRN download, coordinate/identifier QA, distinct native
  and context counts, threshold flags and locally retained validation lookups.

- Added the validated 4,605-row combined preparation dataset, field dictionary,
  join audit and per-column missingness summary. No EDA or suitability model added.
- Added official TS007A age counts, reconciliation audits and area-weighted H3
  age estimates/percentages, including the six requested summary age groups.
- Populated station/amenity H3 accessibility, added unrestricted comparison steps,
  collection-edge flags and disconnected-component/unreachable-origin audits.
- Completed the missing amenity and passenger-station sources, with real footprints,
  audited facility deduplication, external context, unique counts and cell presence.
- Added three independent H3 proximity scripts and CSV outputs, retaining the
  original grid and source measurements. Included external context, simple graph
  checks and explicit null outputs for unavailable UPRN and destination inputs.
- Added validated OpenStreetMap road lengths/distances, explicit access/edge
  limitations and pending station/amenity workflows after API failures.
- Added the manual Open UPRN loading/lookup workflow, awaiting the national CSV,
  and documented the decision to avoid a duplicate Open Roads dataset.
- Kept flood display changes separate from full-detail checked data and measurements.
- Added verified 2021 Output Area/H3 overlap fractions and Census population,
  household and density estimates with explicit area-allocation limitations.
- Added conservation-area collection, source-quality records and unique H3 area coverage.
- Added validated Flood Zone 3 H3 coverage, with source topology and exclusion audits.
- Added current Flood Zone 2 collection, audited geometry corrections and verified
  H3 area measurements. Large flood source snapshots and GeoPackages stay local.
- Added the API bounding box and Green Belt collection, QA and full-cell area
  aggregation; added approved Requests and updated the shared inspection map path.
- Added the dissolved full-cell API search boundary and provider/dataset folders,
  preserving the existing resolution-9 H3 grid. Corrected current grid figures in README.
- Added the Geohash precision-7 and H3 resolution-10 comparison grids, with GeoJSON
  geometries, CSV centre/area tables and in-script spatial quality checks.
- Split the index generation into separate Geohash and H3 scripts under
  `01_study_area/rushcliffe_grid/` and `01_study_area/rushcliffe_hex/`.
- Saved each grid's GeoJSON, CSV and GeoPackage beside its script, with a verified
  GeoPackage copy in `02_sources/processed_layers/` for the HTML map.
- Switched the HTML map basemap to Esri World Street Map tiles with attribution.
- Added `polygon-geohasher` and `h3` dependencies and included both grids as
  toggleable layers in the Folium QA map.
- Added a shared `02_sources/processed_layers/` folder and standalone Folium QA mapper
  that discovers GeoPackage layers and displays them as separate toggleable layers.
- Separated map generation from grid processing and updated the grid input to use
  the current validated Rushcliffe boundary.
- Replaced script-relative path discovery with explicit repository-root-relative
  paths and placed the mapper in `02_sources/`.
- Renamed the Rushcliffe boundary preparation script to `rushcliffe_boundary_qa.py`
  and simplified its source, geometry, area and output checks.
- Added the original official 2025 Rushcliffe boundary, one sequential preparation
  script and a validated GeoPackage in `02_sources/rushcliffe/`.
- Documented the source, licence, basic environment setup and inline quality checks.
- Replaced unfinished acquisition/reporting scaffolding with the simplified workflow
  requested by the owner; no separate test framework or Word report is used.

## 2026-11-27

- Added an accessible repository overview and placeholders for future assessment sections.
- Added [AGENTS.md](AGENTS.md) as the repository-wide operating instructions.
- Added GitHub Copilot instructions that reference the shared agent rules.
- Added initial task tracking and development logging files.
- Added Python 3.11 configuration and a minimal project configuration.
- Added exclusions for local Python environments, caches, credentials and temporary files.

