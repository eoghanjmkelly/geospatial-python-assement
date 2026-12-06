"""Collect current conservation area polygons from the official Planning Data API.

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
folder = Path("02_sources/planning_data/conservation_areas/raw")
# Preserve original responses; rename an existing raw folder before refreshing.
assert not list(folder.glob("page_*.geojson")), "Retain/rename existing raw responses before recollecting."
bbox = gpd.read_file("01_study_area/outputs/api_call_bbox.geojson")
assert len(bbox) == 1 and bbox.crs.to_epsg() == 4326
assert bbox.geometry.is_valid.all() and not bbox.geometry.is_empty.any()
folder.mkdir(parents=True, exist_ok=True)
metadata = requests.get("https://www.planning.data.gov.uk/dataset/conservation-area.json", timeout=60)
metadata.raise_for_status()
(folder / "dataset.json").write_bytes(metadata.content)

# The API accepts WKT. The short rectangle avoids the full polygon's HTTP 414 error.
parameters = {
    "dataset": "conservation-area", "period": "current", "geometry": bbox.geometry.iloc[0].wkt,
    "geometry_relation": "intersects", "limit": 100, "offset": 0,
}
pages = []
entity_ids = []
# 2. Read or collect source records while preserving the retained snapshot.
while True:
    response = requests.get("https://www.planning.data.gov.uk/entity.geojson",
                            params=parameters, timeout=90)
    response.raise_for_status()
    page_file = folder / f"page_{parameters['offset']:05d}.geojson"
    page_file.write_bytes(response.content)
    page = response.json()
    assert page["type"] == "FeatureCollection"
    assert not page.get("count_is_capped", False), "API result is capped and incomplete."
    if not pages:
        expected_count = page["count"]
    assert page["count"] == expected_count, "API count changed during pagination."
    entity_ids.extend(feature["properties"]["entity"] for feature in page["features"])
    assert len(entity_ids) == len(set(entity_ids)), "Duplicate entities across pages."
    pages.append({"file": page_file.name, "url": response.url, "count": len(page["features"])})
    print(f"Offset {parameters['offset']}: {len(page['features'])} features saved.")
    if len(entity_ids) >= expected_count:
        break
    assert page["features"], "Empty page before the reported total."
    parameters["offset"] += parameters["limit"]

assert len(entity_ids) == expected_count and expected_count > 0
provenance = {
    "accessed_utc": datetime.now(timezone.utc).isoformat(),
    "dataset_page": "https://www.planning.data.gov.uk/dataset/conservation-area",
    "bbox": "01_study_area/outputs/api_call_bbox.geojson",
    "returned_count": expected_count, "pagination_complete": True, "pages": pages,
    "licence": metadata.json()["licence-text"], "attribution": metadata.json()["attribution-text"],
    "limitation": "Coverage varies by authority; no mapped coverage is not proof of no designation.",
}
# 3. Save results and retain the existing read-back/consistency checks.
(folder / "collection.json").write_text(json.dumps(provenance, indent=2) + "\n")
print(f"Complete API response: {expected_count} original features retained in {folder}.")
