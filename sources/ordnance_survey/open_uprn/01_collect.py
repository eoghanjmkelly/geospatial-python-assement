"""Load the official, manually downloaded OS Open UPRN CSV and select the API bounds."""

import json
from datetime import datetime, timezone
from pathlib import Path

import geopandas as gpd
import pandas as pd


folder = Path("sources/ordnance_survey/open_uprn")
source = folder / "raw/os_open_uprn.csv"
if not source.exists():
    raise FileNotFoundError(
        "Download the full OS Open UPRN CSV from https://osdatahub.os.uk/downloads/open/OpenUPRN, "
        f"extract it and save it as {source}. No UPRN data has been loaded."
    )
# Use the documented British National Grid coordinates, rather than treating ETRS89 as WGS 84.
bbox = gpd.read_file("Study_Area/rushcliffe_hex/api_call_bbox.geojson").to_crs(27700)
west, south, east, north = bbox.total_bounds
selected_chunks = []
total_read = 0
for chunk in pd.read_csv(source, dtype={"UPRN": "string"}, chunksize=500_000):
    assert {"UPRN", "X_COORDINATE", "Y_COORDINATE"}.issubset(chunk.columns)
    assert chunk[["UPRN", "X_COORDINATE", "Y_COORDINATE"]].notna().all().all()
    # A small margin allows for curved reprojected bbox edges; QA uses the exact H3 boundary.
    selected = chunk.X_COORDINATE.between(west - 10, east + 10) & chunk.Y_COORDINATE.between(south - 10, north + 10)
    selected_chunks.append(chunk.loc[selected].copy())
    total_read += len(chunk)
data = pd.concat(selected_chunks, ignore_index=True)
assert len(data) > 0 and data.UPRN.is_unique
points = gpd.GeoDataFrame(data, geometry=gpd.points_from_xy(data.X_COORDINATE, data.Y_COORDINATE), crs=27700)
points.to_file(folder / "uprn_collected.gpkg", layer="open_uprn", driver="GPKG", index=False)
provenance = {
    "loaded_utc": datetime.now(timezone.utc).isoformat(), "source_file": str(source),
    "source_page": "https://osdatahub.os.uk/downloads/open/OpenUPRN",
    "method": "Manual full-GB CSV download; chunked local bounding-box selection",
    "national_records_read": total_read, "bbox_records": len(points),
    "edition": "Record the download's edition in raw/download_notes.txt; not inferred from file dates.",
    "licence": "Open Government Licence v3.0; contains OS data © Crown copyright and database right.",
}
(folder / "collection.json").write_text(json.dumps(provenance, indent=2) + "\n")
print(f"Read {total_read:,} source records; selected {len(points):,} points. Original CSV retained.")
