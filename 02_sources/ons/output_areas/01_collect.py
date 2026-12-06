"""Collect full-resolution 2021 Output Area boundaries from the public ONS service.

Inputs: shared study-area search geometry and the documented provider endpoint/snapshot.
Outputs: retained source responses, collected features and provenance in this dataset
folder.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

import geopandas as gpd
import requests


# 1. Load the shared inputs; run Python scripts from the repository root.
folder = Path("02_sources/ons/output_areas/raw")
assert not list(folder.glob("page_*.geojson")), "Retain/rename existing responses before recollecting."
folder.mkdir(parents=True, exist_ok=True)
bbox = gpd.read_file("01_study_area/outputs/api_call_bbox.geojson")
assert bbox.crs.to_epsg() == 4326 and len(bbox) == 1
layer_url = ("https://services-eu1.arcgis.com/6BsumkdKnml1ntNV/arcgis/rest/services/"
             "2021_OA_Boundary/FeatureServer/0")
metadata = requests.get(layer_url, params={"f": "json"}, timeout=60)
metadata.raise_for_status()
assert "error" not in metadata.json()
assert metadata.json()["name"].startswith("BFC_"), "Expected the full-resolution coastline-clipped layer."
(folder / "layer.json").write_bytes(metadata.content)
item_url = "https://www.arcgis.com/sharing/rest/content/items/2a9066801de24e919fa4071792d2f8cc"
item = requests.get(item_url, params={"f": "json"}, timeout=60)
item.raise_for_status()
(folder / "item.json").write_bytes(item.content)
parameters = {
    "where": "1=1", "geometry": ",".join(str(value) for value in bbox.total_bounds),
    "geometryType": "esriGeometryEnvelope", "inSR": 4326,
    "spatialRel": "esriSpatialRelIntersects", "outFields": "*", "outSR": 27700,
    "orderByFields": "OBJECTID", "resultOffset": 0, "resultRecordCount": 1000,
    "returnGeometry": "true", "f": "geojson",
}
# Request the expected count separately so a truncated response cannot look complete.
count_parameters = {key: value for key, value in parameters.items() if key in
                    ["where", "geometry", "geometryType", "inSR", "spatialRel"]}
count_response = requests.get(layer_url + "/query", params={**count_parameters, "f": "json", "returnCountOnly": "true"}, timeout=60)
count_response.raise_for_status()
expected_count = count_response.json()["count"]
pages = []
identifiers = []
# 2. Read or collect source records while preserving the retained snapshot.
while len(identifiers) < expected_count:
    response = requests.get(layer_url + "/query", params=parameters, timeout=90)
    response.raise_for_status()
    page = response.json()
    assert "error" not in page and page["features"]
    path = folder / f"page_{len(pages):03d}.geojson"
    path.write_bytes(response.content)
    identifiers.extend(feature["properties"]["OBJECTID"] for feature in page["features"])
    assert len(identifiers) == len(set(identifiers))
    pages.append({"file": path.name, "url": response.url, "count": len(page["features"])})
    parameters["resultOffset"] += len(page["features"])
    print(f"Output Area page {len(pages)}: {len(page['features'])} features.", flush=True)
assert len(identifiers) == expected_count and expected_count > 0
provenance = {
    "accessed_utc": datetime.now(timezone.utc).isoformat(), "layer_url": layer_url,
    "item_url": item_url, "returned_count": expected_count, "pagination_complete": True,
    "pages": pages, "licence": "https://www.ons.gov.uk/methodology/geography/licences",
    "attribution": "Office for National Statistics; contains Ordnance Survey data; Open Government Licence v3.0.",
    "limitation": "Current public portal is Alpha. Older BFC V8 service required a token; full-resolution BFC is used here.",
}
# 3. Save results and retain the existing read-back/consistency checks.
(folder / "collection.json").write_text(json.dumps(provenance, indent=2) + "\n")
print(f"Collected all {expected_count} expected Output Areas.")
