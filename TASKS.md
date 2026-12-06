# Task checklist

## Current request: final evaluation, findings and interview walkthrough

- [x] Read latest documentation, current model and output schemas; identify the sensitivity selection bug.
- [x] Correct top-decile comparisons and verify integrity, scores, contributions and candidate plausibility.
- [x] Execute all 15 model/evaluation code cells and export verified tables and charts; commit this stage.
- [x] Write and inspect the one-page A4 findings Markdown/PDF from verified results; commit this stage.
- [x] Create and execute the ten-section interview walkthrough with short speaking notes; commit this stage.
- [x] Verify the four supplied Stage 4 deliverables, entry-point links, A4 PDF and existing maps without regeneration.
- [ ] Cross-check the separate original employer brief: blocked because it was not supplied/found.
- [x] Validate final outputs, record limitations, inspect commits and attempt required pushes.

## Current request: optimise interactive maps from saved outputs

- [x] Review latest logs, executed notebooks, output schemas and existing map sizes.
- [x] Move mapping into one simple script and select six EDA-informed explorer variables.
- [x] Replace the two oversized maps using selected attributes and display-only coordinate rounding.
- [x] Remove obsolete generated HTML only; keep source QA maps and analytical files.
- [x] Check features, displayed values, exclusions, candidates, file sizes and browser behaviour.
- [x] Update documentation, verify unchanged analytical outputs, commit and attempt push.
- [ ] Publish map optimisation commit: blocked by missing HTTPS Git credentials.

## Current request: complete UPRN and prepare the EDA notebook

- [x] Inspect current UPRN scripts, missing inputs, proximity and combined data.
- [x] Obtain official Open UPRN, verify/filter points and produce distinct counts, flags and lookup.
- [x] Add ordinary/road UPRN targets using the existing three proximity scripts.
- [x] Audit all proximity fields and regenerate the final combined dataset with null percentages.
- [x] Resolve major unexplained missingness; subsequent local work supplied the executed EDA notebook.
- [x] Record validation and commit UPRN/data stages; pushes attempted but missing credentials.

## Current request: final data preparation before EDA

- [x] Diagnose missing station/amenity outputs from the latest local files.
- [x] Complete OSM collection, geometry/facility QA, H3 counts and inspection-map layers.
- [x] Rerun and audit ordinary and road-based proximity, retaining genuine nulls.
- [x] Collect and validate TS007A age bands and allocate counts/percentages to H3.
- [x] Left-join available inputs into `model/outputs/h3_modelling_dataset.csv`; record integrity and missingness.
- [x] Update concise documentation, inspect, commit each stage and attempt required pushes.
- [ ] Publish completed local commits: HTTPS Git still lacks credentials.

Historical stopping point: later local work supplied executed EDA and illustrative suitability modelling; see the current map task above.

## Current request: independent H3 proximity calculations

- [x] Inspect native H3 IDs, constraint coverage fields, road geometry and missing inputs.
- [x] Add multi-source H3 constraint proximity, using available geometry beyond the district.
- [x] Add the two UPRN thresholds, preserving nulls when counts are unavailable.
- [x] Add approximate road-cell accessibility with initial/final H3 steps and explicit connectivity limits.
- [x] Run the three scripts and verify IDs, zero/null meanings and graph distances.
- [x] Document calculations, limitations and QA; inspect and commit locally.
- [ ] Push completed proximity task (the existing GitHub authentication/write-access problem remains unresolved).

## Current request: API bounds and source collection

- [x] Identify the existing H3 grid and shared map generator.
- [x] Dissolve and validate the full H3 extent without regenerating the grid.
- [x] Establish the requested provider/dataset folders.
- [x] Save and validate a simple API bounding box around the existing H3 grid.
- [x] Collect Green Belt data and retain source responses and provenance.
- [x] Check Green Belt geometry, identifiers, attributes and study-area intersections.
- [x] Aggregate unique Green Belt coverage to every existing H3 cell.
- [x] Complete Flood Zones and conservation areas where accessible.
- [x] Complete accessible OpenStreetMap road collection, QA and aggregation.
- [ ] Complete station and amenity QA/aggregation after successful API responses (gateway/database errors).
- [x] Complete ONS Output Area and Census collection, QA and area-weighted H3 estimates.
- [x] Investigate Open UPRN and prepare its manual-input workflow and instructions.
- [x] Validate Open UPRN lookup/counts after the full national CSV is supplied.
- [x] Assess Open Roads: defer this duplicate source; document its potential validation use.
- [x] Regenerate the shared map as `outputs/data_layers.html` (ten checked layers).
- [x] Finish final checks and local commits for available outputs and documented pending workflows.
- [ ] Push local commits: blocked by missing HTTPS credentials and GitHub integration write permission (403).

Continue dataset by dataset under the updated request; keep suitability modelling deferred.

## Current request: boundary and 250 m grid only

- [x] Replace the unfinished scaffolding with simple sequential scripts.
- [x] Retain the original official ONS 2025 Rushcliffe boundary.
- [x] Validate and save the cleaned boundary using one script.
- [x] Reduce direct dependencies to GeoPandas, Shapely and Folium.
- [ ] Inspect, commit and push the boundary task.
- [x] Generate and validate the 250 m grid using one separate script.
- [x] Generate a separate Folium QA map from the processed GeoPackages.
- [ ] Inspect, commit and push the grid and map task.

## Current request: processed layers and separate mapping QA

- [x] Copy the validated boundary into `sources/processed_layers/`.
- [x] Update grid processing to use the current boundary and copy the validated grid into `sources/processed_layers/`.
- [x] Move map creation into a separate, commented Folium script that discovers and displays each processed GeoPackage layer independently.
- [x] Update project instructions and records, then validate the boundary, grid and map workflow.

## Current request: Geohash and H3 grid alternatives

- [x] Add the approved `polygon-geohasher` and `h3` dependencies.
- [x] Generate full Geohash and H3 cells, QA them, and save the four requested outputs.
- [x] Add both GeoJSON grids as toggleable layers in the existing HTML map.
- [x] Run the script, verify counts/areas/outputs, and record the results.

## Current request: separate Geohash and H3 scripts

- [x] Keep Geohash generation in `Study_Area/rushcliffe_grid/` only.
- [x] Add H3 generation in `Study_Area/rushcliffe_hex/` only.
- [x] Update run instructions and verify both scripts and map layers.

## Current request: local grid outputs and mapped GeoPackages

- [x] Save each grid's GeoJSON, CSV and GeoPackage beside its generator script.
- [x] Verify and copy each GeoPackage into `sources/processed_layers/`.
- [x] Map the processed GeoPackage copies and verify the updated HTML map.

## Deferred until instructed

- Remaining source datasets after the Green Belt example, and suitability modelling.
- Word, PowerPoint and final assessment reporting.

## Earlier completed work

- [x] Establish and push the repository instructions and documentation foundation.
