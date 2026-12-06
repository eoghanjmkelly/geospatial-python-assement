# Task checklist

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

- Further data acquisition and suitability modelling.
- Word, PowerPoint and final assessment reporting.

## Earlier completed work

- [x] Establish and push the repository instructions and documentation foundation.
