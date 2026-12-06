"""Collect station/halt nodes for the complete study-area context in one OSM request.

Inputs: shared study-area search geometry and the documented provider endpoint/snapshot.
Outputs: retained source responses, collected features and provenance in this dataset
folder.
"""

import json
from datetime import datetime, timezone
from math import ceil, floor
from pathlib import Path

import geopandas as gpd
import requests
from shapely.geometry import Point


# 1. Load the shared inputs; run Python scripts from the repository root.
folder = Path("02_sources/openstreetmap/railway_stations")
raw = folder / "raw"
raw.mkdir(parents=True, exist_ok=True)
boundary = gpd.read_file("01_study_area/outputs/api_call_boundary.geojson").to_crs(4326)
assert len(boundary) == 1 and boundary.is_valid.all()
west, south, east, north = boundary.total_bounds
# Round the enclosing box outwards, retaining every full study cell and nearby stations.
bounds = f"({floor(south*1e6)/1e6:.6f},{floor(west*1e6)/1e6:.6f},{ceil(north*1e6)/1e6:.6f},{ceil(east*1e6)/1e6:.6f})"
query = '[out:json][timeout:30];node["railway"~"^(station|halt)$"]' + bounds + ';out tags center;'
endpoint = "https://overpass-api.de/api/interpreter"
source = raw / "response.json"
# The node query succeeded after whole station-XML requests returned HTTP 502.
# Station area outlines are not counted as additional stations.
# 2. Read or collect source records while preserving the retained snapshot.
if not source.exists():
    response = requests.get(endpoint, params={"data": query}, timeout=90,
                            headers={"User-Agent": "RushcliffeGeospatialAssessment/0.1 (+https://github.com/eoghanjmkelly/geospatial-python-assement)"})
    response.raise_for_status()
    payload = response.json()
    assert not payload.get("remark") and payload["elements"]
    source.write_bytes(response.content)
payload = json.loads(source.read_text())
assert not payload.get("remark") and payload["elements"]
records = []
for element in payload["elements"]:
    records.append({**element.get("tags", {}), "osm_id": f"node/{element['id']}",
                    "osm_type": "node", "osm_numeric_id": element["id"],
                    "geometry": Point(element["lon"], element["lat"])})
features = gpd.GeoDataFrame(records, crs=4326)
assert features.osm_id.is_unique
# 3. Save results and retain the existing read-back/consistency checks.
features.to_file(folder / "collected.geojson", driver="GeoJSON", index=False)
provenance = {
    "processed_utc": datetime.now(timezone.utc).isoformat(), "endpoint": endpoint, "query": query,
    "source_file": str(source), "returned_count": len(features), "complete_response": True,
    "osm_timestamp": payload.get("osm3s", {}).get("timestamp_osm_base"),
    "licence": "https://opendatacommons.org/licenses/odbl/1-0/", "attribution": "© OpenStreetMap contributors",
    "method": "Station/halt nodes only; actual node coordinates; full enclosing collection box retained.",
    "limitation": "Area-only station representations can be missed. XML node/way/relation requests failed with HTTP 502.",
}
(raw / "collection.json").write_text(json.dumps(provenance, indent=2) + "\n")
print(f"Collected {len(features)} station/halt nodes with original tags and coordinates.")
