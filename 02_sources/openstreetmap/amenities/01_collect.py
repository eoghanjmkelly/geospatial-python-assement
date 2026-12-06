"""Collect amenities once for the full study-area bounds; let OSMnx build real geometries.

Inputs: shared study-area search geometry and the documented provider endpoint/snapshot.
Outputs: retained source responses, collected features and provenance in this dataset
folder.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

import geopandas as gpd
import osmnx as ox
import requests


# 1. Load the shared inputs; run Python scripts from the repository root.
folder = Path("02_sources/openstreetmap/amenities")
raw = folder / "raw"
raw.mkdir(parents=True, exist_ok=True)
boundary = gpd.read_file("01_study_area/outputs/api_call_boundary.geojson").to_crs(4326)
assert len(boundary) == 1 and boundary.is_valid.all()
# Include the enclosing context so facilities just outside Rushcliffe remain available.
# The full detailed polygon exceeded GET URL limits in earlier collection attempts.
west, south, east, north = boundary.total_bounds
bounds = f"({south},{west},{north},{east})"
tags = {"amenity": ["school", "doctors", "hospital", "clinic", "pharmacy"],
        "healthcare": ["hospital", "clinic", "doctor", "centre"],
        "shop": ["supermarket", "convenience"], "leisure": "park"}
selectors = ['nwr["amenity"~"^(school|doctors|hospital|clinic|pharmacy)$"]',
             'nwr["healthcare"~"^(hospital|clinic|doctor|centre)$"]',
             'nwr["shop"~"^(supermarket|convenience)$"]', 'nwr["leisure"="park"]']
# XML includes member nodes/ways, allowing OSMnx to reconstruct polygons and relations.
query = '[out:xml][timeout:90];(' + ''.join(selector + bounds + ';' for selector in selectors) + ');out body;>;out skel qt;'
endpoint = "https://overpass-api.de/api/interpreter"
source = raw / "features.osm"
# 2. Read or collect source records while preserving the retained snapshot.
if not source.exists():
    response = requests.get(endpoint, params={"data": query}, timeout=120,
                            headers={"User-Agent": "RushcliffeGeospatialAssessment/0.1 (+https://github.com/eoghanjmkelly/geospatial-python-assement)"})
    response.raise_for_status()
    assert '<remark>' not in response.text, "Overpass runtime error; no successful collection claimed."
    source.write_bytes(response.content)
features = ox.features_from_xml(source, polygon=boundary.geometry.iloc[0].envelope, tags=tags)
assert len(features) > 0 and features.index.is_unique
features = features.reset_index(names=["osm_type", "osm_numeric_id"])
features["osm_id"] = features.osm_type + "/" + features.osm_numeric_id.astype(str)
# Keep source attributes; encode list/dict attributes as JSON for portable file storage.
for column in features.select_dtypes(include="object").columns:
    features[column] = features[column].map(lambda value: json.dumps(value) if isinstance(value, (list, dict)) else value)
# 3. Save results and retain the existing read-back/consistency checks.
features.to_file(folder / "collected.geojson", driver="GeoJSON", index=False)
provenance = {
    "processed_utc": datetime.now(timezone.utc).isoformat(), "endpoint": endpoint,
    "query": query, "source_file": str(source), "osmnx_version": ox.__version__,
    "returned_count": len(features), "complete_response": True,
    "geometry_types": features.geom_type.value_counts().to_dict(),
    "collection_extent": "Envelope of the full dissolved H3 API boundary, including external context",
    "licence": "https://opendatacommons.org/licenses/odbl/1-0/",
    "attribution": "© OpenStreetMap contributors, https://www.openstreetmap.org/copyright",
    "method": "Original XML retained; OSMnx converts node/way/relation geometry; no per-hexagon requests.",
}
(raw / "collection.json").write_text(json.dumps(provenance, indent=2) + "\n")
print(f"Collected {len(features):,} amenities features: {features.geom_type.value_counts().to_dict()}")
