# Development log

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
- Kept the requested lowercase `sources/`, `model/` and `outputs/` folders.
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
