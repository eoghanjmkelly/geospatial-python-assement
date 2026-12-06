# Rushcliffe geospatial assessment

The assessment will identify and rank areas potentially suitable for future housing
development in Rushcliffe, Nottinghamshire (district code **E07000176**). The
boundary, the original 250 m square grid, and Geohash and H3 comparison grids are
prepared. There is no suitability model, development recommendation or final report.

## Simple project structure

- `Study_Area/rushcliffe/`: the original ONS file, one boundary script and its cleaned GeoPackage.
- `Study_Area/rushcliffe_grid/`: the Geohash generator and its GeoJSON, CSV and GeoPackage outputs.
- `Study_Area/rushcliffe_hex/`: the H3 generator and its GeoJSON, CSV and GeoPackage outputs.
- `sources/processed_layers/`: copies of final GeoPackages that have passed QA.
- `outputs/mapping_qa/`: the Folium map script and its generated HTML map.
- `model/`: no suitability model has been created yet.

Checks sit alongside processing in each script. There are no helper modules,
classes, separate tests or processing configuration files.

## Setup and processing commands

Use Python 3.11. GeoPandas, Shapely, Folium, `polygon-geohasher` and `h3` are the
direct dependencies. Supporting libraries are installed automatically. The
versions below were used for validation and are recorded in `pyproject.toml`.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install geopandas==1.2.1 shapely==2.2.0 folium==0.20.0 polygon-geohasher==0.0.2 h3==4.5.1
python Study_Area/rushcliffe/rushcliffe_boundary_qa.py
python Study_Area/rushcliffe_grid/01_generate_grids.py
python Study_Area/rushcliffe_hex/01_create_rushcliffe_hex.py
python outputs/mapping_qa/create_layers_map.py
```

Run commands from the repository root and in this order. Each grid script creates
un-clipped cells and writes its GeoJSON, centre/area CSV and local GeoPackage beside
the script. It also checks a GeoPackage copy into `sources/processed_layers/` for
the map. The map script reads those copies and saves an interactive map to
`outputs/mapping_qa/processed_layers_map.html`; each dataset is a separate,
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

The Geohash grid uses precision 7 and the H3 grid uses resolution 10. Both retain
whole cells that overlap Rushcliffe; neither is clipped to the district. In the
validated run, Geohash produced 29,665 cells averaging 14,113.63 m², while H3
produced 31,183 cells averaging 13,388.37 m². Both sets were valid, uniquely
identified, intersected the district and covered it with no measured gap.

## Licence and interpretation

[ONS licensing terms](https://www.ons.gov.uk/methodology/geography/licences)
state that digital boundaries are supplied under the Open Government Licence v3.0.
The catalogue itself has an empty licence field, so the ONS item and licensing
page were checked directly.

Source: Office for National Statistics licensed under the Open Government Licence v.3.0.
Contains OS data © Crown copyright and database right 2025.

This is a December 2025 administrative boundary, not a map of developable land.
No planning, flood, transport or other suitability data has been collected.
Reporting and further analysis require separate instructions.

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
