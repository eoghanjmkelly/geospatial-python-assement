"""Collect amenities from OpenStreetMap using one Overpass bounding-box query."""

import json
from datetime import datetime, timezone
from pathlib import Path

import geopandas as gpd
import requests
from shapely.geometry import Point


folder = Path("sources/openstreetmap/amenities")
raw_folder = folder / "raw"
assert not (raw_folder / "response.json").exists(), "Retain/rename the existing raw response before recollecting."
raw_folder.mkdir(parents=True, exist_ok=True)
bbox = gpd.read_file("Study_Area/rushcliffe_hex/api_call_bbox.geojson")
assert bbox.crs.to_epsg() == 4326 and len(bbox) == 1
west, south, east, north = bbox.total_bounds
# Overpass bbox order is south, west, north, east, unlike GeoPandas total_bounds.
bounds = f"({south},{west},{north},{east})"
query = '[out:json][timeout:90];' + f'(nwr["amenity"~"^(school|doctors|hospital)$"]{bounds};nwr["shop"="supermarket"]{bounds};);' + 'out center;'
url = "https://overpass-api.de/api/interpreter"
headers = {"User-Agent": "RushcliffeGeospatialAssessment/0.1 (+https://github.com/eoghanjmkelly/geospatial-python-assement)"}
response = requests.get(url, params={"data": query}, headers=headers, timeout=120)
response.raise_for_status()
if "json" not in response.headers.get("Content-Type", "").lower():
    (raw_folder / "failed_response.txt").write_bytes(response.content)
    raise ValueError("Overpass returned a non-JSON error response; see raw/failed_response.txt.")
payload = response.json()
(raw_folder / "response.json").write_bytes(response.content)
assert not payload.get("remark"), f"Overpass reported incomplete/error response: {payload.get('remark')}"
assert payload["elements"], "No features returned: investigate before treating this as zero coverage."
records = []
for element in payload["elements"]:
    tags = element.get("tags", {})
    position = element if element["type"] == "node" else element["center"]
    geometry = Point(position["lon"], position["lat"])
    records.append({
        "osm_id": f"{element['type']}/{element['id']}", "osm_type": element["type"],
        "name": tags.get("name"), "highway": tags.get("highway"),
        "access": tags.get("access"), "motor_vehicle": tags.get("motor_vehicle"),
        "amenity": tags.get("amenity"), "shop": tags.get("shop"),
        "railway": tags.get("railway"), "tags_json": json.dumps(tags, ensure_ascii=False),
        "geometry": geometry,
    })
data = gpd.GeoDataFrame(records, crs=4326)
assert data.osm_id.is_unique
# Full original tags remain in tags_json and in the untouched API response.
data.to_file(folder / "collected.geojson", driver="GeoJSON", index=False)
provenance = {
    "accessed_utc": datetime.now(timezone.utc).isoformat(), "endpoint": url, "query": query,
    "osm_timestamp": payload.get("osm3s", {}).get("timestamp_osm_base"),
    "returned_count": len(data), "complete_response": True,
    "licence": "https://opendatacommons.org/licenses/odbl/1-0/",
    "attribution": "© OpenStreetMap contributors, https://www.openstreetmap.org/copyright",
    "method": "Schools, doctors, hospitals and supermarkets. Non-node objects use the API bounding-box centre, not an entrance; counts are OSM objects, not deduplicated establishments.",
    "limitation": "Volunteered mapping can be incomplete; nearest-feature distances are limited to the collected study-area data.",
}
(raw_folder / "collection.json").write_text(json.dumps(provenance, indent=2) + "\n")
print(f"Collected {len(data):,} amenities objects in one request; original response retained.")
