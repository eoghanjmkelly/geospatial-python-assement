"""Download the official full-GB Open UPRN CSV and stream-select our bounding box.

Inputs: official GB CSV download metadata and the saved API bounds.
Outputs: retained archive, local EPSG:27700 point candidates and complete-read evidence.
"""

import hashlib
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import requests


# 1. Load the shared inputs; run Python scripts from the repository root.
folder = Path("02_sources/ordnance_survey/open_uprn")
raw = folder / "raw"
raw.mkdir(parents=True, exist_ok=True)
api = "https://api.os.uk/downloads/v1/products/OpenUPRN"
# Open-data downloads need no API key. This discovers a bulk file, not a spatial API.
# 2. Read or collect source records while preserving the retained snapshot.
if not (raw / "download.json").exists():
    response = requests.get(api, timeout=(30, 90))
    response.raise_for_status()
    (raw / "product.json").write_text(json.dumps(response.json(), indent=2) + "\n")
    response = requests.get(api + "/downloads", timeout=(30, 90))
    response.raise_for_status()
    download = next(item for item in response.json() if item["format"] == "CSV" and item["area"] == "GB")
    (raw / "download.json").write_text(json.dumps(download, indent=2) + "\n")
download = json.loads((raw / "download.json").read_text())
product = json.loads((raw / "product.json").read_text())
assert download["area"] == "GB" and download["format"] == "CSV"
archive = raw / download["fileName"]
if not archive.exists():
    partial = archive.with_suffix(".part")
    assert not partial.exists(), f"Incomplete download retained at {partial}; inspect before retrying."
    with requests.get(download["url"], stream=True, timeout=(30, 90)) as response:
        response.raise_for_status()
        with partial.open("wb") as output:
            for block in response.iter_content(8 * 1024 * 1024):
                output.write(block)
    assert partial.stat().st_size == download["size"]
    partial.rename(archive)
checksum = hashlib.md5()
with archive.open("rb") as source:
    for block in iter(lambda: source.read(8 * 1024 * 1024), b""):
        checksum.update(block)
assert archive.stat().st_size == download["size"] and checksum.hexdigest() == download["md5"]

# Read compressed chunks directly: no multi-gigabyte extracted national CSV is needed.
bbox = gpd.read_file("01_study_area/outputs/api_call_bbox.geojson").to_crs(27700)
west, south, east, north = bbox.total_bounds
selected_chunks = []
total_read = 0
with zipfile.ZipFile(archive) as supply:
    csv_names = [name for name in supply.namelist() if name.lower().endswith(".csv")]
    assert len(csv_names) == 1
    with supply.open(csv_names[0]) as source:
        for chunk in pd.read_csv(source, dtype={"UPRN": "string"}, chunksize=500_000):
            assert {"UPRN", "X_COORDINATE", "Y_COORDINATE"}.issubset(chunk.columns)
            assert chunk[["UPRN", "X_COORDINATE", "Y_COORDINATE"]].notna().all().all()
            assert np.isfinite(chunk[["X_COORDINATE", "Y_COORDINATE"]]).all().all()
            # QA applies the exact boundary; margin accommodates curved reprojected bbox edges.
            selected = chunk.X_COORDINATE.between(west - 10, east + 10) & chunk.Y_COORDINATE.between(south - 10, north + 10)
            selected_chunks.append(chunk.loc[selected].copy())
            total_read += len(chunk)
            if total_read % 5_000_000 == 0:
                print(f"Read {total_read:,} national records", flush=True)
data = pd.concat(selected_chunks, ignore_index=True)
assert len(data) > 0 and data.UPRN.is_unique, "Duplicate UPRNs in the selected collection area."
points = gpd.GeoDataFrame(data, geometry=gpd.points_from_xy(data.X_COORDINATE, data.Y_COORDINATE), crs=27700)
# 3. Save results and retain the existing read-back/consistency checks.
points.to_file(folder / "uprn_collected.gpkg", layer="open_uprn", driver="GPKG", index=False)
provenance = {
    "loaded_utc": datetime.now(timezone.utc).isoformat(), "source_file": str(archive),
    "source_page": "https://www.ordnancesurvey.co.uk/products/os-open-uprn",
    "download_url": download["url"], "edition": product["version"],
    "archive_bytes": archive.stat().st_size, "md5": checksum.hexdigest(),
    "complete_gb_supply_read": True, "national_records_read": total_read,
    "bbox_candidate_records": len(points), "missing_coordinates": 0, "selected_duplicate_uprns": 0,
    "method": "Official full-GB CSV ZIP; checksum verified; all chunks read; local EPSG:27700 bbox selection",
    "licence": "Open Government Licence v3.0; contains OS data © Crown copyright and database right.",
}
(folder / "collection.json").write_text(json.dumps(provenance, indent=2) + "\n")
print(f"Read {total_read:,} source records; selected {len(points):,} candidates. Archive retained locally.")
