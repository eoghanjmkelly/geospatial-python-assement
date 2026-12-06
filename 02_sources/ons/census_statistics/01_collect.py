"""Collect Census 2021 population and household categories for the checked Output Areas.

Inputs: checked Output Area IDs and official Census 2021 category endpoints.
Outputs: retained raw population/household responses and collection metadata.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

import geopandas as gpd
import requests


# 1. Load the shared inputs; run Python scripts from the repository root.
folder = Path("02_sources/ons/census_statistics/raw")
assert not list(folder.glob("TS*_batch_*.json")), "Retain/rename existing responses before recollecting."
folder.mkdir(parents=True, exist_ok=True)
areas = gpd.read_file("02_sources/ons/output_areas/output_areas_checked.gpkg")
assert areas.CODE.notna().all() and areas.CODE.is_unique
codes = sorted(areas.CODE.tolist())
pages = []
# 2. Read or collect source records while preserving the retained snapshot.
for dataset in ["TS001", "TS003"]:
    base_url = f"https://api.beta.ons.gov.uk/v1/datasets/{dataset}/editions/2021/versions/1"
    metadata = requests.get(base_url + "/metadata", timeout=60)
    metadata.raise_for_status()
    (folder / f"{dataset}_metadata.json").write_bytes(metadata.content)
    # Fifty areas per call keeps requests/responses small; never query individual H3 cells.
    for start in range(0, len(codes), 50):
        batch = codes[start:start + 50]
        response = requests.get(base_url + "/json", params={"area-type": "oa," + ",".join(batch)}, timeout=90)
        response.raise_for_status()
        filename = f"{dataset}_batch_{start:04d}.json"
        (folder / filename).write_bytes(response.content)
        page = response.json()
        assert page["blocked_areas"] == 0, "Suppressed/blocked areas require review, not zero filling."
        assert page["areas_returned"] == len(batch) and page["total_areas"] == len(batch)
        assert page["dimensions"][0]["dimension_name"] == "oa"
        assert {item["id"] for item in page["dimensions"][0]["options"]} == set(batch)
        pages.append({"dataset": dataset, "file": filename, "url": response.url, "areas": len(batch)})
        print(f"{dataset}: {start + len(batch)}/{len(codes)} Output Areas.", flush=True)
provenance = {
    "accessed_utc": datetime.now(timezone.utc).isoformat(), "pages": pages,
    "oa_count": len(codes), "complete_response": True, "reference_date": "2021-03-21",
    "source": "Office for National Statistics Census 2021 API: TS001 and TS003, edition 2021, version 1",
    "licence": "https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/",
    "limitation": "Published Output Area counts with disclosure control; not UPRN-level observations or current population.",
}
# 3. Save results and retain the existing read-back/consistency checks.
(folder / "collection.json").write_text(json.dumps(provenance, indent=2) + "\n")
print(f"Retained original responses for two tables and {len(codes)} Output Areas.")
