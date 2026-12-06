"""Check the EPC collection, UPRN matching, and full H3 count table."""

from pathlib import Path

import pandas as pd


# Set paths to the raw search export, derived records, lookup, and model IDs.
epc_folder = Path("05_model_evaluation/source/epc/outputs")
raw_file = epc_folder / "raw/epc_search_2022_2025.csv"
processed_folder = epc_folder / "processed"
lookup_file = Path("02_sources/ordnance_survey/open_uprn/h3_uprn_lookup.csv")
model_file = Path("04_model/outputs/h3_modelling_dataset.csv")

# Read identifiers as strings so UPRNs and H3 IDs are not numerically altered.
raw = pd.read_csv(raw_file, dtype={"uprn": "string", "certificate_number": "string"})
certificates = pd.read_csv(
    processed_folder / "epc_new_dwelling_certificates.csv",
    dtype={"uprn": "string", "certificate_number": "string"},
)
distinct_dwellings = pd.read_csv(
    processed_folder / "epc_distinct_dwellings_uprn.csv", dtype={"uprn": "string"}
)
matched_dwellings = pd.read_csv(
    processed_folder / "epc_matched_dwellings_h3.csv",
    dtype={"uprn": "string", "h3_id": "string"},
)
unresolved_certificates = pd.read_csv(
    processed_folder / "epc_certificates_without_valid_uprn.csv",
    dtype={"uprn": "string"},
)
unmatched_dwellings = pd.read_csv(
    processed_folder / "epc_distinct_dwellings_unmatched.csv",
    dtype={"uprn": "string", "h3_id": "string"},
)
h3_counts = pd.read_csv(epc_folder / "epc_new_dwellings_h3.csv", dtype={"h3_id": "string"})
lookup = pd.read_csv(lookup_file, dtype={"UPRN": "string", "h3_id": "string"})
model_h3 = pd.read_csv(model_file, usecols=["h3_id"], dtype={"h3_id": "string"})

# Check source IDs, certificate IDs, dates, and new-dwelling classification.
duplicate_certificate_rows = int(raw["certificate_number"].duplicated().sum())
repeated_certificate_mask = raw["certificate_number"].duplicated(keep=False)
repeated_certificates = raw.loc[repeated_certificate_mask]
conflicting_duplicate_ids = int(
    repeated_certificates.groupby("certificate_number").nunique(dropna=False)
    .gt(1)
    .any(axis=1)
    .sum()
)
assert conflicting_duplicate_ids == 0, "Repeated EPC certificate IDs have conflicting fields."
unique_raw = raw.drop_duplicates("certificate_number", keep="first")

raw_dates = pd.to_datetime(raw["registration_date"], errors="coerce", utc=True)
missing_dates = int(raw_dates.isna().sum())
outside_period = int(
    (
        ~pd.to_datetime(unique_raw["registration_date"], errors="coerce", utc=True)
        .between("2022-01-01", "2025-12-31", inclusive="both")
    ).sum()
    - int(pd.to_datetime(unique_raw["registration_date"], errors="coerce").isna().sum())
)
missing_uprn = int(raw["uprn"].isna().sum())
invalid_uprn = int((raw["uprn"].notna() & ~raw["uprn"].str.fullmatch(r"\d+", na=False)).sum())
schema_type = unique_raw["schema_type"].astype("string")
is_sap = schema_type.str.startswith("SAP-Schema-", na=False)
is_rdsap = schema_type.str.startswith("RdSAP-Schema-", na=False)
unknown_schema_count = int((~(is_sap | is_rdsap)).sum())
assert unknown_schema_count == 0, "Unrecognised assessment schema; review classification."
unique_dates = pd.to_datetime(unique_raw["registration_date"], errors="coerce", utc=True)
valid_period = unique_dates.between("2022-01-01", "2025-12-31", inclusive="both")
qualifying_records = int((is_sap & valid_period).sum())
existing_property_records = int((is_rdsap & valid_period).sum())
records_outside_period = int((~valid_period).sum())
assert qualifying_records == len(certificates)

# Check UPRN deduplication and the existing OS lookup join.
valid_uprn_records = certificates["uprn"].str.fullmatch(r"\d+", na=False)
valid_certificate_count = int(valid_uprn_records.sum())
distinct_uprn_count = int(certificates.loc[valid_uprn_records, "uprn"].nunique())
duplicate_property_certificates = valid_certificate_count - distinct_uprn_count
properties_with_multiple_certificates = int(
    certificates.loc[valid_uprn_records].groupby("uprn").size().gt(1).sum()
)
assert distinct_uprn_count == len(distinct_dwellings)
assert distinct_dwellings["uprn"].is_unique
assert len(lookup) == lookup["UPRN"].nunique()
assert len(matched_dwellings) == matched_dwellings["uprn"].nunique()
assert len(unmatched_dwellings) == unmatched_dwellings["uprn"].nunique()
matched_uprn_count = int(matched_dwellings["uprn"].nunique())
unmatched_uprn_count = int(unmatched_dwellings["uprn"].nunique())
assigned_h3_count = int(matched_dwellings["h3_id"].nunique())
match_rate_pct = 100 * matched_uprn_count / distinct_uprn_count if distinct_uprn_count else float("nan")
assert matched_uprn_count + unmatched_uprn_count == distinct_uprn_count
assert set(matched_dwellings["h3_id"]).issubset(set(model_h3["h3_id"]))

# Check every original H3 ID appears once and counts reconcile to matched UPRNs.
assert model_h3["h3_id"].is_unique
assert h3_counts["h3_id"].is_unique
assert h3_counts["h3_id"].tolist() == model_h3["h3_id"].tolist()
assert not h3_counts.isna().any().any()
assert h3_counts["new_dwelling_count"].ge(0).all()
assert h3_counts["has_new_dwelling"].equals(h3_counts["new_dwelling_count"].gt(0))
assert int(h3_counts["new_dwelling_count"].sum()) == matched_uprn_count
cells_with_records = int(h3_counts["has_new_dwelling"].sum())
cells_without_records = int((~h3_counts["has_new_dwelling"]).sum())
assert cells_with_records + cells_without_records == len(model_h3)

# Save a compact QA table only after the consistency checks have passed.
qa_rows = [
    ("raw_epc_records", len(raw), "Domestic search records for Rushcliffe, lodgement dates 2022–2025."),
    ("exact_duplicate_certificate_rows_removed", duplicate_certificate_rows, "Exact repeated API rows; conflicting certificate records fail QA."),
    ("conflicting_duplicate_certificate_ids", conflicting_duplicate_ids, "Must be zero before exact duplicate rows are removed."),
    ("unique_certificate_records", len(unique_raw), "Raw rows after exact repeated certificate rows are removed."),
    ("missing_dates", missing_dates, "Registration dates that could not be parsed."),
    ("records_outside_period", outside_period, "Should be zero after the API date filter."),
    ("sap_rdsap_classification_excluded_records", existing_property_records, "RdSAP assessments are existing-property EPCs, not new-dwelling records."),
    ("records_outside_period_after_certificate_dedup", records_outside_period, "Excluded because registration date is outside the requested period or unparseable."),
    ("missing_uprn_records", missing_uprn, "SAP and RdSAP records with no published UPRN."),
    ("invalid_uprn_records", invalid_uprn, "Non-empty UPRNs that are not digit strings."),
    ("unknown_schema_records", unknown_schema_count, "Records outside the checked SAP/RdSAP schema families."),
    ("qualifying_sap_certificates", qualifying_records, "SAP-schema certificates in the requested period; includes conversions/change of use."),
    ("qualifying_certificates_with_valid_uprn", valid_certificate_count, "SAP certificates with a digit-only UPRN before property deduplication."),
    ("duplicate_property_certificates_removed", duplicate_property_certificates, "Extra SAP certificates removed by retaining one earliest record per valid UPRN."),
    ("properties_with_multiple_sap_certificates", properties_with_multiple_certificates, "Distinct valid UPRNs with more than one SAP certificate in the period."),
    ("qualifying_distinct_uprns", distinct_uprn_count, "Distinct SAP-classified UPRNs after certificate deduplication."),
    ("matched_distinct_uprns", matched_uprn_count, "Distinct qualifying UPRNs joined to the existing OS lookup."),
    ("distinct_h3_cells_assigned", assigned_h3_count, "H3 cells containing at least one matched distinct UPRN."),
    ("uprn_lookup_match_rate_pct", match_rate_pct, "Matched distinct UPRNs divided by qualifying distinct UPRNs with valid UPRNs."),
    ("unmatched_distinct_uprns", unmatched_uprn_count, "Valid UPRNs absent from the existing lookup."),
    ("certificates_without_valid_uprn", len(unresolved_certificates), "Could not be assigned to an H3 cell; not interpreted as zero development."),
    ("h3_ids_in_output", len(h3_counts), "Must equal the 4,605 original model IDs exactly once."),
    ("h3_cells_with_matched_records", cells_with_records, "At least one distinct matched SAP UPRN."),
    ("h3_cells_without_matched_records", cells_without_records, "No linked record in this EPC extract; not proof of no development."),
    ("matched_dwelling_count_sum", int(h3_counts["new_dwelling_count"].sum()), "Must reconcile with distinct matched UPRNs."),
    ("records_with_transaction_type", int(raw["transaction_type"].notna().sum()), "The domestic search summary does not provide TRANSACTION_TYPE; classification uses the verified SAP/RdSAP schema type."),
    ("records_with_report_type", int(raw["report_type"].notna().sum()), "The domestic search summary provides schema_type, not the full-certificate REPORT_TYPE field."),
]
qa_summary = pd.DataFrame(qa_rows, columns=["metric", "value", "notes"])
qa_file = epc_folder / "epc_qa_summary.csv"
qa_summary.to_csv(qa_file, index=False)

print(f"Raw EPC records: {len(raw):,}; SAP-qualified certificates: {qualifying_records:,}")
print(
    f"Distinct valid SAP UPRNs: {distinct_uprn_count:,}; matched: "
    f"{matched_uprn_count:,} ({match_rate_pct:.1f}%); unmatched: {unmatched_uprn_count:,}."
)
print(
    f"H3 cells with matched records: {cells_with_records:,}; without matched records: "
    f"{cells_without_records:,}; total IDs: {len(h3_counts):,}."
)
print(
    f"SAP records with no usable UPRN: {len(unresolved_certificates):,}; "
    f"transaction type returned by search: {int(raw['transaction_type'].notna().sum()):,}."
)
print(f"QA checks passed. Summary saved to {qa_file}")
