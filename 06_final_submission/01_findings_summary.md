# Identifying Potential Housing Development Areas in Rushcliffe

## Spatial Suitability Assessment | MHCLG Technical Exercise | December 2026

## Objective

Compare locations within Rushcliffe for further housing-site investigation using one consistent grid. This is strategic screening, not a prediction of where homes will be built or evidence that land is available.

## Principal findings and recommendations

Of 4,605 resolution-9 H3 cells (about 9.4 hectares each), 3,732 pass the model's eligibility rules. The 374 highest-scoring cells form 22 adjacent groups. Group 22 near Radcliffe has 28 cells (262 hectares; mean score 0.952); group 14 near Bingham has 58 cells (543 hectares; 0.945). Investigate these areas at parcel level alongside flood risk, planning designations and infrastructure capacity; neither group is a confirmed development site.

In a retrospective EPC comparison, matched SAP-classified certificates occurred in 29.9% of top-decile eligible cells versus 2.9% of other eligible cells (10.26× occurrence uplift). All 4,119 distinct SAP UPRNs with valid values matched the existing OS lookup; 29 certificates had no usable UPRN. The EPC category includes conversions and changes of use.

## Six-stage method

01 Study area: validate the ONS Rushcliffe boundary and reuse the resolution-9 H3 grid, retaining complete cells.

02 Sources: collect planning, flood, OSM, ONS and OS data; check provenance, identifiers, geometry and coverage.

03 Spatial processing: aggregate unique coverage, counts and Census estimates to H3; calculate ordinary H3 steps and approximate road-cell access.

04 EDA and model: inspect distributions/redundancy, then apply seven interpretable normalized factors with explicit weights and screening rules.

05 Evaluation: verify scores, ranks and groups; test alternative weights and compare recent EPC occurrence geographically.

06 Interpretation: rank and group priority cells for further review, not as available development sites.

## Evaluation and limitations

Alternative weights retain 91.2% and 91.7% of baseline top cells (rank correlations 0.959 and 0.949). The EPC comparison is retrospective, not predictive: current UPRN density may overlap the EPC period, and occurrence rises from 0% in zero-UPRN cells to 30.5% in cells with over 20 UPRNs. SAP EPCs include conversions; EPC UPRNs can be missing or misassigned. H3 cells hide within-cell variation, 470 partial boundary cells are unranked, road access is approximate, and weights/screens are exercise assumptions. Parcel availability, ownership and infrastructure capacity remain unassessed. Scores are relative screening indices, not probabilities.
