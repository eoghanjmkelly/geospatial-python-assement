# Rushcliffe geospatial assessment

The assessment will identify and rank areas potentially suitable for future housing
development in Rushcliffe, Nottinghamshire (district code **E07000176**).
Only the boundary and a 250 m square grid are currently authorised. There is no
suitability model, development recommendation or final report yet.

## Simple project structure

- `sources/rushcliffe/`: the original ONS file, one boundary script and its cleaned GeoPackage.
- `model/`: the separate grid script and its GeoPackage; no suitability model yet.
- `outputs/`: a generated Folium HTML map for visual inspection.

Checks sit alongside processing in each script. There are no helper modules,
classes, separate tests or processing configuration files.

## Setup and boundary command

Use Python 3.11. These are the only direct dependencies; GeoPandas and Folium
install their supporting libraries automatically. The versions below were used
for validation and are also recorded in `pyproject.toml`.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install geopandas==1.2.1 shapely==2.2.0 folium==0.20.0
python sources/rushcliffe/01_boundary.py
```

Run commands from the repository root. Do not use Python's `-O` option: it disables
the assertions used for quality assurance. Rerunning a script regenerates its own
processed files; the original source file is kept unchanged.

## Boundary source and provenance

The original file is a Rushcliffe-only extract from the official ONS
[Local Authority Districts (December 2025) Boundaries UK BFE](https://ckan.publishing.service.gov.uk/dataset/local-authority-districts-december-2025-boundaries-uk-bfe).
BFE means full resolution, including the extent of the realm. The
[ONS item](https://www.arcgis.com/home/item.html?id=4ae93fdfb0624230aca0b83c92d6c2e6)
identifies this product and links to its licence terms.

- Acquired successfully on **6 December 2026** using the exact code `E07000176`.
- Native CRS (coordinate reference system): **EPSG:27700**, British National Grid.
  Its coordinates use metres; calculated areas therefore use square metres.
- The local original is `sources/rushcliffe/original_boundary.geojson`.
  It contains the single district returned by the ONS query, with all source attributes.
- The GeoJSON response explicitly declares EPSG:27700; it is a source file for
  GeoPandas, rather than a latitude/longitude web-map interchange file.
- The processed file is `sources/rushcliffe/rushcliffe_boundary.gpkg`.
  It retains the full-resolution geometry and source attributes. `FID` is renamed
  `ons_fid` because GeoPackage reserves FID as its internal row identifier.
- Converting to EPSG:27700 leaves the original coordinates unchanged because the
  source already uses that CRS. No geometry repairs or simplification are applied.

If the original file needs replacing, open this [direct ONS query](https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Local_Authority_Districts_DEC_2025_Boundaries_UK_BFE/FeatureServer/0/query?where=LAD25CD%3D%27E07000176%27&f=geojson&outFields=%2A&outSR=27700&returnGeometry=true&resultRecordCount=2)
and save the response as `sources/rushcliffe/original_boundary.geojson`.
Inspect a changed download before replacing the retained original. If that service
is unavailable, use the catalogue's ONS portal link to download the 2025 BFE
GeoJSON, save it at the same path and rerun the boundary script. It selects the
code from either a district-only extract or the complete dataset. Do not substitute
another year or resolution without recording the change.

The boundary checks passed: **one valid, non-empty polygon**, EPSG:27700,
**409,223,764.53 m² (409.224 km²)**, agreement with the ONS area attribute and
an unchanged GeoPackage read-back. No null field values were found. The empty
Welsh-name field (`LAD25NMW`) is expected for this English district.
The broad 300–500 km² check detects major errors; it is not an independent area estimate.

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
