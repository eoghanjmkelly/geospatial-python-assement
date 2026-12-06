"""Classify new-dwelling EPCs and join their UPRNs to existing H3 cells."""

from pathlib import Path

import pandas as pd


# Read the cached EPC search data without converting UPRNs to numbers.
raw_file = Path("05_model_evaluation/source/epc/outputs/raw/epc_search_2022_2025.csv")
epc = pd.read_csv(raw_file, dtype={"uprn": "string", "certificate_number": "string"})

# Remove repeated API rows only when every field for that certificate is identical.
if epc["certificate_number"].isna().any() or epc["certificate_number"].eq("").any():
    raise ValueError("An EPC record is missing its certificate number.")
duplicate_certificate_rows = epc["certificate_number"].duplicated(keep=False)
if duplicate_certificate_rows.any():
    repeated = epc.loc[duplicate_certificate_rows]
    conflicting_groups = repeated.groupby("certificate_number").nunique(dropna=False)
    if conflicting_groups.gt(1).any(axis=1).any():
        raise ValueError("Repeated certificate numbers have conflicting data; inspect the raw file.")
    duplicate_row_count = int(epc["certificate_number"].duplicated().sum())
    epc = epc.drop_duplicates("certificate_number", keep="first")
    print(f"Removed {duplicate_row_count} exact duplicate API certificate row(s).")

# The official search schema identifies SAP and RdSAP assessment methods.
schema_type = epc["schema_type"].astype("string")
is_sap = schema_type.str.startswith("SAP-Schema-", na=False)
is_rdsap = schema_type.str.startswith("RdSAP-Schema-", na=False)
unknown_schema = ~(is_sap | is_rdsap)
if unknown_schema.any():
    examples = sorted(schema_type[unknown_schema].dropna().unique())[:5]
    raise ValueError(f"Unrecognised domestic EPC schema types: {examples}")

# The MHCLG statistics classify SAP as new dwellings, including conversions and change of use.
epc["registration_date"] = pd.to_datetime(
    epc["registration_date"], errors="coerce", utc=True
).dt.tz_localize(None)
within_period = epc["registration_date"].between("2022-01-01", "2025-12-31")
new_dwelling_certificates = epc.loc[is_sap & within_period].copy()

# Keep valid UPRNs as strings and retain certificates without a usable UPRN for QA.
uprn_is_valid = new_dwelling_certificates["uprn"].str.fullmatch(r"\d+", na=False)
valid_certificates = new_dwelling_certificates.loc[uprn_is_valid].copy()
unresolved_certificates = new_dwelling_certificates.loc[~uprn_is_valid].copy()

# Count one dwelling per UPRN, keeping its earliest SAP certificate in the period.
unique_dwellings = valid_certificates.sort_values(
    ["registration_date", "certificate_number"]
).drop_duplicates("uprn", keep="first")

# Reuse the existing OS lookup and preserve its original H3 identifiers.
lookup_file = Path("02_sources/ordnance_survey/open_uprn/h3_uprn_lookup.csv")
uprn_lookup = pd.read_csv(lookup_file, dtype={"UPRN": "string", "h3_id": "string"})
if uprn_lookup["UPRN"].duplicated().any():
    raise ValueError("The existing OS UPRN-to-H3 lookup contains duplicate UPRNs.")
matched_dwellings = unique_dwellings.merge(
    uprn_lookup,
    left_on="uprn",
    right_on="UPRN",
    how="left",
    validate="one_to_one",
)
matched_dwellings = matched_dwellings.drop(columns="UPRN")
unmatched_dwellings = matched_dwellings.loc[matched_dwellings["h3_id"].isna()].copy()
matched_dwellings = matched_dwellings.loc[matched_dwellings["h3_id"].notna()].copy()

# Keep certificate-level results only in the Git-ignored processed folder.
processed_folder = Path("05_model_evaluation/source/epc/outputs/processed")
processed_folder.mkdir(parents=True, exist_ok=True)
new_dwelling_certificates.to_csv(
    processed_folder / "epc_new_dwelling_certificates.csv", index=False
)
unique_dwellings.to_csv(processed_folder / "epc_distinct_dwellings_uprn.csv", index=False)
matched_dwellings.to_csv(processed_folder / "epc_matched_dwellings_h3.csv", index=False)
unresolved_certificates.to_csv(
    processed_folder / "epc_certificates_without_valid_uprn.csv", index=False
)
unmatched_dwellings.to_csv(
    processed_folder / "epc_distinct_dwellings_unmatched.csv", index=False
)

# Use every existing model H3 ID so cells with no matched record remain represented.
model_file = Path("04_model/outputs/h3_modelling_dataset.csv")
original_h3_ids = pd.read_csv(model_file, usecols=["h3_id"], dtype={"h3_id": "string"})
assert original_h3_ids["h3_id"].is_unique
matched_counts = matched_dwellings.groupby("h3_id")["uprn"].nunique()
new_dwellings_h3 = original_h3_ids.merge(
    matched_counts.rename("new_dwelling_count"),
    left_on="h3_id",
    right_index=True,
    how="left",
    validate="one_to_one",
)
new_dwellings_h3["new_dwelling_count"] = (
    new_dwellings_h3["new_dwelling_count"].fillna(0).astype("int64")
)
new_dwellings_h3["has_new_dwelling"] = new_dwellings_h3["new_dwelling_count"].gt(0)

# The zero means no matched SAP EPC in this covered search, not proof of no development.
h3_output = Path("05_model_evaluation/source/epc/outputs/epc_new_dwellings_h3.csv")
new_dwellings_h3.to_csv(h3_output, index=False)

print(f"SAP new-dwelling EPC records: {len(new_dwelling_certificates):,}")
print(f"Distinct SAP UPRNs after deduplication: {len(unique_dwellings):,}")
print(f"Matched to existing H3 lookup: {len(matched_dwellings):,}")
print(f"Valid UPRNs without a lookup match: {len(unmatched_dwellings):,}")
print(f"Records without a valid UPRN: {len(unresolved_certificates):,}")
print(f"Saved {len(new_dwellings_h3):,} original H3 IDs to {h3_output}")
