# Rushcliffe geospatial housing assessment

## 1. Project overview

This MHCLG technical-assessment case study compares potential housing-development
areas in Rushcliffe, Nottinghamshire (`E07000176`). Rushcliffe is the selected English district; its settlements and surrounding
land provide variation in access and mapped constraints for a focused local
comparison.

Start with [06_final_submission/README.md](06_final_submission/README.md) and the
[editable one-page findings](06_final_submission/01_findings_summary.docx) or its
[PDF print copy](06_final_submission/01_findings_summary.pdf). The outputs are
strategic screening areas, not confirmed available development sites.

## 2. Methodology

1. **Study area:** retain the checked district and existing resolution-9 H3 grid.
   Full cells average about 9.4 hectares; collection includes their boundary overhang.
2. **Sources:** collect provider snapshots, check geometry/IDs/CRS and aggregate
   unique coverage, counts and area-estimated Census statistics to those same cells.
3. **Proximity:** calculate ordinary H3 neighbour steps and approximate road-cell
   accessibility, retaining available external context and unreachable-route nulls.
4. **Model:** explore completeness/distributions/redundancy, then build the original
   seven-factor weighted multi-criteria screening and group top-scoring neighbours.
5. **Evaluation:** check model integrity, score/contribution patterns, weight
  sensitivity, candidate geography and retrospective EPC development records.
6. **Presentation:** provide findings, candidate tables, small maps and a ten-minute
   walkthrough using saved outputs rather than repeating API collection.

## 3. Workflow diagram

```mermaid
flowchart TD
    A["01 — Study Area<br/>Rushcliffe and existing H3 grid"]
    B["02 — Sources<br/>Collection, QA and aggregation"]
    C["03 — Proximity<br/>Spatial, UPRN and road cells"]
    D["04 — Model<br/>EDA, scaling, weights and ranking"]
    E["05 — Evaluation<br/>Integrity, contributions and sensitivity"]
    F["06 — Final Submission<br/>Findings, maps, candidates and walkthrough"]
    A --> B
    B --> C
    B --> D
    C --> D
    D --> E
    E --> F
```

## 4. Repository structure

```text
01_study_area/
  rushcliffe/                 Official source, boundary QA and checked district
  rushcliffe_hex/             Existing H3 files; generation utilities
  rushcliffe_grid/            Retained optional Geohash comparison
  outputs/                    Shared API footprint and bounding box
02_sources/
  planning_data/ environment_agency/ openstreetmap/ ordnance_survey/ ons/
  processed_layers/           Verified copies used by the source-inspection map
  outputs/                    Source QA evidence and large local inspection HTML
03_proximity_calculations/
  01_spatial_proximity.py  02_uprn_proximity.py  03_road_network_proximity.py
  outputs/                    Three independent CSVs and graph/proximity QA
04_model/
  01_combine_data.py
  exploratory_data_analysis/  Executed EDA notebook
  suitability_modelling/     Baseline model notebook and local outputs/
  outputs/                    Combined H3 data, dictionary and join/null audits
05_model_evaluation/
  01_model_evaluation.ipynb
  source/epc/                 EPC collection, UPRN/H3 indexing and QA scripts
  02_external_validation.ipynb  Prepared-data comparison with existing model scores
  outputs/                    Internal and external evaluation tables/charts
06_final_submission/
  01_findings_summary.md/docx/pdf  README.md  create_findings_pdf.py
  results_package/            Standalone PDF, map, candidate CSV and README
  interview_walkthrough/     Executed notebook, speaking notes and static map
  maps/                      Two small HTML maps and create_maps.py
  candidate_results/         Small candidate handover tables
  outputs/                    Final map/submission QA records
```

Each stage has its own `outputs/`. Provider/dataset folders retain their original
raw, checked and aggregated data together. Original large snapshots stay local;
they were moved, not deleted or duplicated. Processed-layer copies remain because
the source-QA mapper uses them. Scenario ranks now belong to evaluation; baseline
scores/ranks and group summaries remain under modelling.

The portable full-submission ZIP is a curated review copy: it excludes `.env`,
Git/virtual-environment files, raw downloads and API-response folders, the
point-level OS UPRN files, and the 120 MB source-inspection HTML. It retains the
code, notebooks, aggregated modelling data, checked map layers and final results.
Rebuilding source collections may require internet access and any provider
credentials; credentials are never included.

## 5. Data sources

| Provider | Datasets | Purpose |
| --- | --- | --- |
| Planning Data | Green Belt; conservation areas | Planning-sensitive full-cell coverage |
| Environment Agency | Flood Zones 2 and 3 | Mapped present-day river/sea exposure |
| OpenStreetMap | Eligible roads; stations; schools, shops, healthcare and parks | Counts, feature presence and access context |
| Ordnance Survey | Open UPRN, October 2026 GB supply | Distinct addressable-location counts and settlement proxy |
| ONS | District/Output Area boundaries; 2021 population, households and TS007A ages | Study geography and area-estimated demographic context |

Source URLs, licences, editions and QA records are retained within `02_sources/`.
Area/length checks use EPSG:27700 metres or square metres; H3/web coordinates use
EPSG:4326. Overlapping designations are counted once. UPRNs are not households,
and Census estimates are not observations at individual H3 cells or UPRNs.

## 6. Modelling approach

See the [EDA notebook](04_model/exploratory_data_analysis/01_exploratory_data_analysis.ipynb),
[model notebook](04_model/suitability_modelling/01_suitability_model.ipynb) and
[independent evaluation](05_model_evaluation/01_model_evaluation.ipynb).

| Factor | Weight |
| --- | ---: |
| Proximity to a cell with more than 20 UPRNs | 20% |
| Access to an eligible road-containing cell | 15% |
| Combined school, supermarket and healthcare access | 20% |
| Railway-station access | 10% |
| Lower Flood Zone 3 coverage | 20% |
| Lower Green Belt coverage | 10% |
| Lower conservation-area coverage | 5% |

Distance factors use ordinary H3 steps, scaled as `1 - steps / full-grid 95th
percentile`, clipped to 0–1. Service access averages three separately scaled
measures; coverage factors use `1 - percentage / 100`. Weights are explicit
illustrative preferences, not fitted coefficients. EDA motivated one flood factor
and one service composite to limit repeated weighting of correlated signals.

Only wholly contained cells with complete factors and less than 50% Flood Zone 3
coverage are eligible. Green Belt/conservation are soft factors. Higher weighted
scores receive smaller ranks. The inclusive eligible-score 90th percentile selects
top cells, retaining ties; immediate H3 neighbours define candidate groups. These
original assumptions are unchanged. Approximate road-destination routes retain
220–252 nulls and are contextual rather than imputed into the score.

## 7. Results and evaluation

The combined table retains **4,605 cells and 140 fields**. **3,732** cells are
eligible; **374** top-decile cells form **22** connected groups, with no candidate
geometry outside Rushcliffe. Eligible scores range 0.309–0.995; the top threshold
is 0.856494. Baseline scores, ranks, eligibility and group membership are unchanged.

| Weight scenario | Shared top cells | Retention | Jaccard | Rank Spearman |
| --- | ---: | ---: | ---: | ---: |
| Baseline | 374 | 100% | 1.000 | 1.000 |
| Transport/services | 341 | 91.2% | 0.838 | 0.959 |
| Environment | 343 | 91.7% | 0.847 | 0.949 |

Retention divides shared cells by baseline top cells; Jaccard divides by their
union. Comparisons use the same eligible H3 IDs. Settlement, service and road
access show the largest weighted top-versus-other contribution gaps; these are
descriptive associations. **329 of 374 top cells (88%) exceed 20 UPRNs**: the model
often describes accessible existing development, not demonstrated available land.

The [evaluation outputs](05_model_evaluation/outputs/model_evaluation.csv) and
[candidate checks](05_model_evaluation/outputs/candidate_validation.csv) document
internal validation. Retrospective EPC validation found matched SAP-schema EPCs in
29.9% of top-decile cells versus 2.9% of other eligible cells (10.26× occurrence
uplift). This is not predictive validation: the SAP category includes conversions
and changes of use, EPC UPRNs may be missing or misassigned, and current UPRN
density may overlap the EPC period. See the [external-validation notebook](05_model_evaluation/02_external_validation.ipynb)
and [findings](05_model_evaluation/outputs/external_validation/external_validation_findings.md).

## 8. How to run the project

Run Python scripts from the repository root. Notebooks locate the root using the
saved combined dataset. Use Python 3.11 and the pinned versions in `pyproject.toml`:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

**To view or present:** open `06_final_submission/README.md`, the editable Word
findings summary and the saved interview notebook. The PDF is retained as a print
copy. Open the small HTML maps in a regular browser;
Leaflet assets and Esri tiles need internet, but no Python server is required.
The two final maps can be included in Git/submission; the 120 MB source-QA map is
explicitly ignored and should stay outside the presentation.

**To rerun from prepared data:** run `python 04_model/01_combine_data.py`, then the
EDA, model and evaluation notebooks in that order. Model creation has seven code
cells; independent evaluation has eight. Finally:

```bash
python 06_final_submission/maps/create_maps.py
python 06_final_submission/create_findings_pdf.py
```

Map generation refreshes the two small candidate handover tables. The PDF renderer
reads the editable findings Markdown; update its narrative after any future
analytical change. The current findings and outputs were checked together.

**To rerun the optional EPC comparison:** from the repository root, run
`01_collect.py`, `02_index_h3.py` and `03_quality_assurance.py` in
`05_model_evaluation/source/epc/`, then execute
`05_model_evaluation/02_external_validation.ipynb`. The collector reuses its
Git-ignored raw CSV if present and reads `EPC_API_TOKEN` from the ignored `.env`
only when a fresh collection is needed. The API search summary supplies
`schema_type`, not `TRANSACTION_TYPE` or full `REPORT_TYPE`; SAP/RdSAP schema
families therefore follow MHCLG's assessment-method definition.

**To rebuild source preparation only when needed:** retain/review the official
study-area inputs; use the existing H3 grid rather than regenerating it. The two
API-boundary utilities are in `01_study_area/rushcliffe_hex/`. In each provider's
dataset folder run `01_collect.py` → `02_quality_check.py` → `03_aggregate_h3.py`.
ONS Output Areas must precede Census statistics, then age demographics. Collectors
reuse retained snapshots or require an explicit refresh; some download national
archives. Run the three numbered proximity scripts, then the prepared-data order
above. None of those external requests is required to open the saved analysis.

## 9. Limitations

Full H3 cells mask parcel-scale variation; partial boundary cells remain unranked.
Feature snapshots and finite collection context may miss nearer external features.
Road-cell graphs approximate connectivity, not real journeys, access rights or
travel time. OSM completeness varies. Census values assume uniform density inside
Output Areas and describe 2021; sources have different dates/geographic precision.

The 50% flood screen, scaling and weights are exercise assumptions. High UPRN
counts neither establish occupancy nor rule out brownfield/infill opportunities.
Parcel availability, ownership, planning evidence and infrastructure capacity need
further investigation, followed by independent site-outcome validation.

History, decisions and remaining checks: [LOG.md](LOG.md),
[CHANGELOG.md](CHANGELOG.md), [TASKS.md](TASKS.md).

## Development timeline

- **6 December 2026:** Added a root-level `requirements.txt` containing the
  pinned runtime and notebook dependencies listed in `pyproject.toml`.
- **6 December 2026:** Added the EPC source-processing workflow, executed its
  H3 comparison notebook and integrated the checked result into presentation files.
- **7 December 2026:** Added an editable one-page Word findings document and
  made it the primary report in the standalone results package; retained the PDF
  as a print copy.
- **6 December 2026:** Added a standalone results package folder and audited
  full-repository ZIP; large raw sources and credentials are excluded.
