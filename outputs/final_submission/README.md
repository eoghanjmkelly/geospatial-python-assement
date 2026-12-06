# Rushcliffe housing suitability assessment

Read the one-page findings first, then use the interview notebook for the ten-minute
technical discussion. These are strategic screening results, not confirmed available
development sites.

| Entry point | File |
| --- | --- |
| One-page findings | [A4 PDF](01_findings_summary.pdf) · [editable Markdown](01_findings_summary.md) |
| Interview walkthrough | [Ten-section executed notebook](../../model/interview_walkthrough/01_interview_walkthrough.ipynb), including speaking notes |
| Full model and evaluation code | [Suitability notebook](../../model/suitability_modelling/01_suitability_model.ipynb) |
| Evaluation results | [Integrity/metrics](../../model/suitability_modelling/outputs/model_evaluation.csv) · [corrected sensitivity](../../model/suitability_modelling/outputs/sensitivity_analysis.csv) |
| Candidate summary | [22-group table](../../model/suitability_modelling/outputs/candidate_areas.csv) · [plausibility checks](../../model/suitability_modelling/outputs/candidate_validation.csv) |
| Suitability map | [Open HTML in a browser](../maps/02_housing_suitability.html) |
| Six-variable explorer | [Open HTML in a browser](../maps/01_h3_variables.html) |
| Supporting charts | [Score distribution](../../model/suitability_modelling/outputs/score_distribution.png) · [factor contributions](../../model/suitability_modelling/outputs/factor_contributions.png) |

All 4,605 IDs are retained; 3,732 cells are eligible and 374 top-decile cells form
22 groups. Corrected alternatives retain 91.2%/91.7% of baseline top cells; baseline
self-retention/Jaccard are 100%/1. Baseline scores, ranks, candidates and planning
assumptions are unchanged, so the existing maps were checked without regeneration.

Of 374 top cells, 329 exceed 20 UPRNs. Addressable locations are not households;
these results often describe accessible existing development. Parcel availability,
ownership and infrastructure capacity remain unknown. No independent development
outcomes were available for external validation.

Use the existing Python 3.11 environment and approved EDA packages in the
[root README](../../README.md). The walkthrough reads saved outputs and small
static plots: no APIs, grid regeneration or candidate regrouping. All eleven cells
executed in about 17 seconds, using about 214 MiB maximum resident memory. Suggested
speaking times total ten minutes; rehearse rather than reading every table.

Keep this folder in the repository layout for the relative links. The two small
HTML maps remain local/Git-ignored: include them when handing over a local folder,
or regenerate missing copies with `python outputs/maps/create_maps.py`. Internet
is needed for Leaflet assets and Esri tiles; no Python server is needed. Do not
include the 120 MB source-QA map or embed interactive HTML in notebook outputs.
To rebuild the PDF after editing Markdown, run
`python outputs/final_submission/create_findings_pdf.py`.

The four deliverables in the supplied Stage 4 checklist are present and file/link
checks are in `submission_qa.json`. The separate original employer brief was not
available, so review of additional requirements there remains pending. The summary
describes Rushcliffe as the selected case study without inventing a personal
selection rationale.
