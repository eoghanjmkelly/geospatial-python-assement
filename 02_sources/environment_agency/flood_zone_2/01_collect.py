"""Collect Flood Zone 2 from the current Environment Agency Flood Zones service.

Inputs: shared study-area search geometry and the documented provider endpoint/snapshot.
Outputs: retained source responses, collected features and provenance in this dataset
folder.
"""

import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin

import geopandas as gpd
import requests


# 1. Load the shared inputs; run Python scripts from the repository root.
folder = Path("02_sources/environment_agency/flood_zone_2/raw")
assert not list(folder.glob("page_*.geojson")), "Retain/rename existing raw responses before recollecting."
bbox = gpd.read_file("01_study_area/outputs/api_call_bbox.geojson")
assert bbox.crs.to_epsg() == 4326 and len(bbox) == 1
folder.mkdir(parents=True, exist_ok=True)
catalogue_url = "https://environment.data.gov.uk/dataset/04532375-a198-476e-985e-0579a0a11b47"
catalogue = requests.get(catalogue_url, timeout=60)
catalogue.raise_for_status()
(folder / "catalogue.html").write_bytes(catalogue.content)
url = ("https://environment.data.gov.uk/spatialdata/flood-map-for-planning-flood-zones/"
       "ogc/features/v1/collections/Flood_Zones_2_3_Rivers_and_Sea/items")
parameters = {"f": "json", "bbox": ",".join(str(value) for value in bbox.total_bounds),
              "limit": 1000, "filter-lang": "cql-text", "filter": "flood_zone = 'FZ2'"}
pages = []
identifiers = []
# 2. Read or collect source records while preserving the retained snapshot.
while url:
    response = requests.get(url, params=parameters, timeout=90)
    response.raise_for_status()
    page_file = folder / f"page_{len(pages):03d}.geojson"
    page_file.write_bytes(response.content)
    page = response.json()
    if not pages:
        expected_count = page["numberMatched"]
    assert page["numberMatched"] == expected_count
    assert all(feature["properties"]["flood_zone"] == "FZ2" for feature in page["features"])
    identifiers.extend(feature["id"] for feature in page["features"])
    assert len(identifiers) == len(set(identifiers)), "Duplicate flood feature IDs across pages."
    pages.append({"file": page_file.name, "url": response.url, "count": len(page["features"])})
    print(f"Page {len(pages)}: {len(page['features'])} features.", flush=True)
    next_links = [link["href"] for link in page.get("links", []) if link["rel"] == "next"]
    url = urljoin(response.url, next_links[0]) if next_links else None
    parameters = None  # The supplied next-page URL already contains all query parameters.
assert len(identifiers) == expected_count and expected_count > 0
provenance = {
    "accessed_utc": datetime.now(timezone.utc).isoformat(), "dataset_page": catalogue_url,
    "returned_count": expected_count, "pagination_complete": True, "pages": pages,
    "licence": "https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/",
    "attribution": "© Environment Agency copyright and/or database right 2025. All rights reserved.",
    "definition": "FZ2 band in the current combined service, excluding the separately classified FZ3 polygons.",
    "limitation": "Present-day rivers/sea hazard ignoring defences; not a property-level flood assessment.",
}
# 3. Save results and retain the existing read-back/consistency checks.
(folder / "collection.json").write_text(json.dumps(provenance, indent=2) + "\n")
print(f"Complete Flood Zone 2 response: {expected_count} original features retained.")
