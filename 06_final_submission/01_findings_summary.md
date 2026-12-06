# Rushcliffe: housing suitability screening

## 1. Objective

Compare potential housing-development areas within Rushcliffe, the selected Nottinghamshire case study. Existing settlements and surrounding land are assessed using the same 4,605 H3 hexagons, averaging about 9.4 hectares each. The output supports strategic comparison; it does not establish site availability.

## 2. Data and methods

Combined Planning Data designations, Environment Agency Flood Zones, OpenStreetMap roads/stations/services, OS Open UPRN addressable locations and ONS 2021 population/age estimates. Geometry, coordinate systems, identifiers and spatial coverage were checked before aggregating counts, coverage and proximity to the existing grid. Demographics remain contextual.

Seven transparent factors form a weighted 0–1 score: settlement proximity (>20 UPRNs) 20%, road access 15%, services 20%, rail 10%, Flood Zone 3 20%, Green Belt 10% and conservation areas 5%. Distances use ordinary H3 neighbour steps, scaled using 95th-percentile caps; school/shop/healthcare access is one combined factor. Separate road-cell accessibility is approximate and retains unreachable routes. Weights are illustrative choices. Partial boundary cells and cells with at least 50% Flood Zone 3 coverage are screened out; designation coverage otherwise reduces scores.

## 3. Main findings

Of 4,605 cells, 3,732 are eligible. The highest-scoring 374 cells form 22 connected candidate groups; the top-decile threshold is 0.856. Leading mean-score groups include group 22 around Radcliffe station: 28 cells, score 0.952, 4,953 UPRNs; and group 14 near Bingham station: 58 cells, score 0.945, 8,125 UPRNs. Station references locate group centroids, not development parcels. Mean Green Belt coverage is 15.7% and 8.7% respectively, so high scores do not imply unconstrained land.

## 4. Model evaluation

ID, weight, eligibility, ranking and connectivity checks pass; no candidate geometry extends outside Rushcliffe. Eligible scores range 0.309–0.995 (mean 0.675, median 0.670, standard deviation 0.131). Settlement, service and road access show the largest weighted contribution differences between top and other eligible cells; these are descriptive associations.

Corrected sensitivity retains 91.2% of baseline top cells under transport/services weights and 91.7% under environmental weights. Jaccard similarities (shared cells / union) are 0.838/0.847; rank correlations 0.959/0.949. Baseline self-comparison retains 100%, with Jaccard 1.0.

Of these, 329/374 top cells (88.0%) contain more than 20 UPRNs; median count is 135.5 versus 1 in other eligible cells. This suggests the model favours accessible existing development. UPRNs are addressable locations, not households; brownfield/infill opportunities remain untested. High strategic accessibility is not evidence of available development land.

## 5. Limitations and next steps

Hexagons mask within-cell variation and boundary-edge land is unranked. Source completeness, approximate access, differing dates and area-estimated Census data add geographic uncertainty. Parcel availability, ownership and infrastructure capacity are absent. Review leading areas against parcels, brownfield/infill opportunities, local planning evidence and capacity. No independent development outcomes were available: this is internal validation, with no predictive-accuracy claim.
Retrospective SAP EPC occurrence was 29.9% in top-decile cells versus 2.9% in other eligible cells (10.26×), but this association may reflect current UPRN density and is not predictive validation.
