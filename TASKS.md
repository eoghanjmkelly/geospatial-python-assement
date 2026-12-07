# Task checklist

## Current request: final audit and handover deliverables

- [x] Audit the six-stage workflow and reconcile model, sensitivity, map and EPC results.
- [x] Correct the one-page findings wording, provide editable Word, and refresh submission QA metadata.
- [x] Create and verify the standalone results package and submission archives.
- [x] Prepare personal technical explainer and ten-minute speaking notes outside the repository.
- [x] Confirm secrets and ignored source records are excluded from handover archives.

## Current request: six-stage organisation and interview readability

- [x] Read current code/docs; protect 240 files and numerical outputs; create `checkpoint-before-six-stage-cleanup` at `fae19ab`.
- [x] Move files into the six numbered stages and update all active paths/ignore rules.
- [x] Separate an independent 7–10-cell evaluation notebook; keep model creation focused on baseline scoring/grouping.
- [x] Review every Python script/notebook, clarify inputs/outputs, units and meaningful stages; remove safe clutter.
- [x] Execute model, evaluation, EDA and walkthrough; compare numerical outputs and unchanged original grid/data.
- [x] Rewrite the nine-section README with Mermaid and update final submission links.
- [x] Verify final maps, accessible deliverables, Git size safety and documented retained files; commit and attempt push.

## Remaining handover items

- [ ] Push completed local commits using authenticated Git/VS Code (HTTPS credentials unavailable here).
- [ ] Cross-check the separate employer brief if supplied; previous submission-scope caveat remains.
- [ ] Rehearse the ten-minute walkthrough.
- [x] Complete optional EPC external validation using the locally configured MHCLG API token; preserve it in ignored `.env`.

## Current request: EPC external validation

- [x] Verify model, H3-to-UPRN lookup, evaluation notebook, walkthrough and summary files.
- [x] Check official EPC access requirements and the published new-dwelling definition.
- [x] Retrieve, classify, deduplicate and match Rushcliffe EPC records; run source QA.
- [x] Execute the evaluation notebook and create summary, chart, findings and presentation updates.

<details>
<summary>Earlier task checklists — historical scope and progress</summary>

## Earlier request: final evaluation, findings and interview walkthrough

- [x] Read latest documentation, current model and output schemas; identify the sensitivity selection bug.
- [x] Correct top-decile comparisons and verify integrity, scores, contributions and candidate plausibility.
- [x] Execute all 15 04_model/evaluation code cells and export verified tables and charts; commit this stage.
- [x] Write and inspect the one-page A4 findings Markdown/PDF from verified results; commit this stage.
- [x] Create and execute the ten-section interview walkthrough with short speaking notes; commit this stage.
- [x] Verify the four supplied Stage 4 deliverables, entry-point links, A4 PDF and existing maps without regeneration.
- [ ] Cross-check the separate original employer brief: blocked because it was not supplied/found.
- [x] Validate final outputs, record limitations, inspect commits and attempt required pushes.

## Earlier request: optimise interactive maps from saved outputs

- [x] Review latest logs, executed notebooks, output schemas and existing map sizes.
- [x] Move mapping into one simple script and select six EDA-informed explorer variables.
- [x] Replace the two oversized maps using selected attributes and display-only coordinate rounding.
- [x] Remove obsolete generated HTML only; keep source QA maps and analytical files.
- [x] Check features, displayed values, exclusions, candidates, file sizes and browser behaviour.
- [x] Update documentation, verify unchanged analytical outputs, commit and attempt push.
- [ ] Publish map optimisation commit: blocked by missing HTTPS Git credentials.

## Earlier request: complete UPRN and prepare the EDA notebook

- [x] Inspect current UPRN scripts, missing inputs, proximity and combined data.
- [x] Obtain official Open UPRN, verify/filter points and produce distinct counts, flags and lookup.
- [x] Add ordinary/road UPRN targets using the existing three proximity scripts.
- [x] Audit all proximity fields and regenerate the final combined dataset with null percentages.
- [x] Resolve major unexplained missingness; subsequent local work supplied the executed EDA notebook.
- [x] Record validation and commit UPRN/data stages; pushes attempted but missing credentials.

## Earlier request: final data preparation before EDA

- [x] Diagnose missing station/amenity outputs from the latest local files.
- [x] Complete OSM collection, geometry/facility QA, H3 counts and inspection-map layers.
- [x] Rerun and audit ordinary and road-based proximity, retaining genuine nulls.
- [x] Collect and validate TS007A age bands and allocate counts/percentages to H3.
- [x] Left-join available inputs into `04_model/outputs/h3_modelling_dataset.csv`; record integrity and missingness.
- [x] Update concise documentation, inspect, commit each stage and attempt required pushes.
- [ ] Publish completed local commits: HTTPS Git still lacks credentials.

Historical stopping point: later local work supplied executed EDA and illustrative suitability modelling; see the current map task above.

## Earlier request: independent H3 proximity calculations

- [x] Inspect native H3 IDs, constraint coverage fields, road geometry and missing inputs.
- [x] Add multi-source H3 constraint proximity, using available geometry beyond the district.
- [x] Add the two UPRN thresholds, preserving nulls when counts are unavailable.
- [x] Add approximate road-cell accessibility with initial/final H3 steps and explicit connectivity limits.
- [x] Run the three scripts and verify IDs, zero/null meanings and graph distances.
- [x] Document calculations, limitations and QA; inspect and commit locally.
- [ ] Push completed proximity task (the existing GitHub authentication/write-access problem remains unresolved).

## Earlier request: API bounds and source collection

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
- [x] Regenerate the shared map as `02_sources/outputs/data_layers.html` (ten checked layers).
- [x] Finish final checks and local commits for available outputs and documented pending workflows.
- [ ] Push local commits: blocked by missing HTTPS credentials and GitHub integration write permission (403).

Continue dataset by dataset under the updated request; keep suitability modelling deferred.

## Earlier request: boundary and 250 m grid only

- [x] Replace the unfinished scaffolding with simple sequential scripts.
- [x] Retain the original official ONS 2025 Rushcliffe boundary.
- [x] Validate and save the cleaned boundary using one script.
- [x] Reduce direct dependencies to GeoPandas, Shapely and Folium.
- [ ] Inspect, commit and push the boundary task.
- [x] Generate and validate the 250 m grid using one separate script.
- [x] Generate a separate Folium QA map from the processed GeoPackages.
- [ ] Inspect, commit and push the grid and map task.

## Earlier request: processed layers and separate mapping QA

- [x] Copy the validated boundary into `02_sources/processed_layers/`.
- [x] Update grid processing to use the current boundary and copy the validated grid into `02_sources/processed_layers/`.
- [x] Move map creation into a separate, commented Folium script that discovers and displays each processed GeoPackage layer independently.
- [x] Update project instructions and records, then validate the boundary, grid and map workflow.

## Earlier request: Geohash and H3 grid alternatives

- [x] Add the approved `polygon-geohasher` and `h3` dependencies.
- [x] Generate full Geohash and H3 cells, QA them, and save the four requested outputs.
- [x] Add both GeoJSON grids as toggleable layers in the existing HTML map.
- [x] Run the script, verify counts/areas/outputs, and record the results.

## Earlier request: separate Geohash and H3 scripts

- [x] Keep Geohash generation in `01_study_area/rushcliffe_grid/` only.
- [x] Add H3 generation in `01_study_area/rushcliffe_hex/` only.
- [x] Update run instructions and verify both scripts and map layers.

## Earlier request: local grid outputs and mapped GeoPackages

- [x] Save each grid's GeoJSON, CSV and GeoPackage beside its generator script.
- [x] Verify and copy each GeoPackage into `02_sources/processed_layers/`.
- [x] Map the processed GeoPackage copies and verify the updated HTML map.

## Deferred until instructed

- Remaining source datasets after the Green Belt example, and suitability modelling.
- Word, PowerPoint and final assessment reporting.

## Earlier completed work

- [x] Establish and push the repository instructions and documentation foundation.

</details>
