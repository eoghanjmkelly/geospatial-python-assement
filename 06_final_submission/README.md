# Rushcliffe assessment: presentation entry point

Start with the one-page findings, then use the ten-minute walkthrough. Candidate
areas are strategic screening results, not confirmed available development land.

| Material | File |
| --- | --- |
| Findings | [Editable one-page Word document](01_findings_summary.docx) · [PDF print copy](01_findings_summary.pdf) · [Markdown source](01_findings_summary.md) |
| Interview | [Executed walkthrough with speaking notes](interview_walkthrough/01_interview_walkthrough.ipynb) |
| Final suitability map | [Open the small HTML map in a browser](maps/02_housing_suitability.html) |
| Six-variable context | [Open the variable explorer](maps/01_h3_variables.html) |
| Candidate handover | [22-group summary](candidate_results/candidate_areas.csv) · [plausibility checks](candidate_results/candidate_validation.csv) |
| Model implementation | [Baseline scoring/grouping notebook](../04_model/suitability_modelling/01_suitability_model.ipynb) |
| Independent evaluation | [Eight-cell notebook](../05_model_evaluation/01_model_evaluation.ipynb) · [metrics](../05_model_evaluation/outputs/model_evaluation.csv) · [sensitivity](../05_model_evaluation/outputs/sensitivity_analysis.csv) |
| External evaluation | [Five-cell EPC comparison](../05_model_evaluation/02_external_validation.ipynb) · [summary](../05_model_evaluation/outputs/external_validation/external_validation_summary.csv) · [chart](../05_model_evaluation/outputs/external_validation/external_validation_chart.png) |
| Standalone results | [Results package README](results_package/README.txt) · editable Word report, map and ranked candidate CSV are included in this folder. |

The model retains 4,605 IDs, 3,732 eligible cells and 374 top cells in 22 groups.
Alternative weightings retain 91.2%/91.7% of baseline top cells. Of 374 top cells,
329 exceed 20 UPRNs; addressable locations are not households and availability is
unassessed. Recent SAP-classified EPC records occurred in 29.9% of top-decile
eligible cells versus 2.9% of others; this retrospective association is not a
future-prediction claim and is strongly aligned with current UPRN density. Read
the findings for constraints, uncertainty and next steps.

Use the existing Python 3.11 environment and approved packages described in the
[root README](../README.md). The walkthrough reads saved results and small static
plots; it does not call APIs, regenerate H3 or regroup candidates. Speaking notes
are planned for ten minutes and should be rehearsed.

Keep the repository layout for relative links. The two small final HTML files are
trackable submission materials; Leaflet assets/Esri tiles need internet but no
Python server. Do not include or open the large source-inspection HTML in VS Code.
Rebuild final maps/candidate tables with `python 06_final_submission/maps/create_maps.py`
and the PDF with `python 06_final_submission/create_findings_pdf.py` from the root.

For a no-Python handover, `results_package/` contains the editable one-page Word report, suitability
HTML and a 22-row grouped candidate table. The map uses Esri tiles and Leaflet
assets from the internet; it is not an offline map.

Current final checks are in `outputs/submission_qa.json`. The separate employer
brief was not available for independent requirements review; all items in the
supplied deliverable checklist are present. No personal Rushcliffe-selection
rationale or independent predictive accuracy is invented.
