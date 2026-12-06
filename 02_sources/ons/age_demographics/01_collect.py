"""Load the official Nomis TS007A bulk CSV for the existing checked Output Areas.

Inputs: checked Output Area IDs and the official national TS007A archive.
Outputs: matching 2021 age counts, retained archive and source/checksum metadata.
"""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZipFile

import geopandas as gpd
import pandas as pd
import requests


# 1. Load the shared inputs; run Python scripts from the repository root.
folder = Path("02_sources/ons/age_demographics")
raw = folder / "raw"
raw.mkdir(parents=True, exist_ok=True)
source = raw / "census2021-ts007a.zip"
url = "https://www.nomisweb.co.uk/output/census/2021/census2021-ts007a.zip"
# This table was not exposed by the ONS API used for TS001. Its official 5.7 MB
# bulk archive is a simpler alternative to building another API integration.
# 2. Read or collect source records while preserving the retained snapshot.
if not source.exists():
    response = requests.get(url, timeout=120)
    response.raise_for_status()
    source.write_bytes(response.content)
areas = gpd.read_file("02_sources/ons/output_areas/output_areas_checked.gpkg")
assert areas.CODE.notna().all() and areas.CODE.is_unique
with ZipFile(source) as archive:
    members = [name for name in archive.namelist() if name.endswith("-oa.csv")]
    assert len(members) == 1, "Expected the original Output Area CSV, not another geography."
    with archive.open(members[0]) as csv_file:
        national = pd.read_csv(csv_file, dtype={"geography code": str})
assert national["geography code"].notna().all() and national["geography code"].is_unique
selected = national.loc[national["geography code"].isin(areas.CODE)].copy()
assert set(selected["geography code"]) == set(areas.CODE)
assert selected.date.eq(2021).all()
# 3. Save results and retain the existing read-back/consistency checks.
selected.to_csv(folder / "oa_age_collected.csv", index=False)
provenance = {
    "processed_utc": datetime.now(timezone.utc).isoformat(), "dataset": "TS007A",
    "dataset_page": "https://www.nomisweb.co.uk/datasets/c2021ts007a",
    "download_page": "https://www.nomisweb.co.uk/sources/census_2021_bulk",
    "source_url": url, "archive_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "member": members[0], "national_oa_rows": len(national), "selected_oa_rows": len(selected),
    "reference_date": "2021-03-21", "geography": "Census 2021 Output Areas",
    "licence": "Open Government Licence v3.0; Office for National Statistics, via Nomis",
    "limitation": "Published aggregate counts with disclosure control; no individual or UPRN age observations.",
}
(raw / "collection.json").write_text(json.dumps(provenance, indent=2) + "\n")
print(f"Official TS007A: {len(national):,} national OA rows; selected all {len(selected)} required 2021 OAs.")
