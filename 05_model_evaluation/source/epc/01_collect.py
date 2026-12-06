"""Collect minimal Rushcliffe domestic EPC search records for 2022–2025."""

import os
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv


# Run from the repository root and reuse the saved search if it already exists.
raw_folder = Path("05_model_evaluation/source/epc/outputs/raw")
raw_file = raw_folder / "epc_search_2022_2025.csv"
raw_folder.mkdir(parents=True, exist_ok=True)

if raw_file.is_file():
    epc_records = pd.read_csv(raw_file, dtype={"uprn": "string"})
    print(f"Reused {len(epc_records):,} saved EPC search records.")
else:
    # Load the bearer token from the ignored local .env without displaying it.
    load_dotenv(Path(".env"), override=False)
    api_token = os.getenv("EPC_API_TOKEN")
    if not api_token:
        raise RuntimeError("EPC_API_TOKEN is missing from the repository-root .env file.")

    # Search only domestic EPC certificates lodged for Rushcliffe in 2022–2025.
    search_url = "https://api.get-energy-performance-data.communities.gov.uk/api/domestic/search"
    request_headers = {
        "Authorization": f"Bearer {api_token}",
        "Accept": "application/json",
    }
    search_parameters = {
        "council[]": "Rushcliffe",
        "date_start": "2022-01-01",
        "date_end": "2025-12-31",
        "page_size": 5000,
    }

    # Read each API page once and follow the returned page count.
    api_records = []
    current_page = 1
    while True:
        parameters = {**search_parameters, "current_page": current_page}
        response = requests.get(
            search_url, params=parameters, headers=request_headers, timeout=60
        )
        if response.status_code in (401, 403):
            raise RuntimeError("EPC API authentication failed; check the local token.")
        if response.status_code == 429:
            raise RuntimeError("EPC API rate limit reached; stop and retry later.")
        response.raise_for_status()

        page_data = response.json()
        page_records = page_data.get("data")
        pagination = page_data.get("pagination", {})
        if not isinstance(page_records, list):
            raise ValueError("The EPC API response did not contain a record list.")
        if current_page == 1:
            expected_records = pagination["totalRecords"]
            total_pages = pagination["totalPages"]
        api_records.extend(page_records)
        if current_page >= total_pages:
            break
        current_page += 1

    # Keep certificate, date, UPRN and assessment fields; discard property addresses.
    epc_records = pd.DataFrame(
        {
            "certificate_number": str(record.get("certificateNumber") or ""),
            "registration_date": record.get("registrationDate"),
            "uprn": (
                pd.NA
                if record.get("uprn") in (None, "")
                else str(record["uprn"]).strip()
            ),
            "schema_type": record.get("schemaType"),
            "council": record.get("council"),
            "assessment_type": record.get("assessmentType"),
            "report_type": record.get("reportType"),
            "transaction_type": record.get("transactionType"),
        }
        for record in api_records
    )
    assert len(api_records) == expected_records
    assert epc_records["council"].eq("Rushcliffe").all()
    assert not {"addressLine1", "addressLine2", "postcode"}.intersection(epc_records.columns)
    epc_records.to_csv(raw_file, index=False)
    print(f"Fetched {len(epc_records):,} domestic EPC records over {total_pages} pages.")

# Summarise the retained source without printing UPRNs, certificates, or addresses.
print(f"Saved source file: {raw_file}")
print("Assessment schemas:", sorted(epc_records["schema_type"].dropna().unique()))
print(
    "Date range:",
    epc_records["registration_date"].min(),
    "to",
    epc_records["registration_date"].max(),
)
