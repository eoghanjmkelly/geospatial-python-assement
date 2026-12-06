"""Check real facility geometries, retain external context and audit duplicate
representations.

Inputs: this dataset's retained source records and the saved study-area footprint.
Outputs: checked GeoPackage, explicit QA/exclusion evidence and verified source-map
copy.
"""

import json
from pathlib import Path
from shutil import copy2

import geopandas as gpd
import pandas as pd


# 1. Load the shared inputs; run Python scripts from the repository root.
folder = Path("02_sources/openstreetmap/amenities")
provenance = json.loads((folder / "raw/collection.json").read_text())
# 2. Check records before accepting geometry or interpreting missing values.
assert provenance["complete_response"]
data = gpd.read_file(folder / "collected.geojson")
assert len(data) == provenance["returned_count"] and data.crs.to_epsg() == 4326
print(f"Collected {len(data)}; missing {data.geometry.isna().sum()}; empty {data.geometry.is_empty.sum()}; "
      f"invalid {(~data.is_valid).sum()}; duplicate IDs {data.osm_id.duplicated().sum()}")
assert data.geometry.notna().all() and not data.geometry.is_empty.any() and data.is_valid.all()
assert data.osm_id.notna().all() and data.osm_id.is_unique
# Work in metres for the explicit 25 m duplicate-representation check.
data = data.to_crs(27700)
assert data.is_valid.all()
tags = data.reindex(columns=["name", "amenity", "healthcare", "shop", "leisure", "railway", "station", "usage", "train", "wikidata", "ref:crs"]).fillna("")
flags = ["school", "doctors", "hospital", "clinic", "healthcare", "pharmacy", "supermarket", "convenience", "park"]
data["is_school"] = tags.amenity.eq("school")
data["is_doctors"] = tags.amenity.eq("doctors") | tags.healthcare.eq("doctor")
data["is_hospital"] = tags.amenity.eq("hospital") | tags.healthcare.eq("hospital")
data["is_clinic"] = tags.amenity.eq("clinic") | tags.healthcare.isin(["clinic", "centre"])
data["is_healthcare"] = data[["is_doctors", "is_hospital", "is_clinic"]].any(axis=1)
data["is_pharmacy"] = tags.amenity.eq("pharmacy")
data["is_supermarket"] = tags.shop.eq("supermarket")
data["is_convenience"] = tags.shop.eq("convenience")
data["is_park"] = tags.leisure.eq("park")

flag_columns = ["is_" + category for category in flags]
collected_counts = data[flag_columns].sum()
usable = data.geom_type.isin(["Point", "Polygon", "MultiPolygon"]) & data[flag_columns].any(axis=1)
excluded = data.loc[~usable, ["osm_id"]].copy()
excluded["reason"] = "unsupported geometry or ineligible facility/passenger-station tags"
# 3. Save results and retain the existing read-back/consistency checks.
excluded.to_csv(folder / "excluded_records.csv", index=False)
data = data.loc[usable].copy()
assert len(data) > 0
identity = tags.loc[data.index].copy()
identity["name_key"] = identity["name"].str.casefold().str.replace(r"\W+", " ", regex=True).str.strip()
print(f"Eligible {len(data)}; unnamed {identity.name_key.eq('').sum()} (retained).")

# Same object is queried once. For separate OSM representations, prefer a footprint over a node.
# Merge only a shared specific category + same name/stable identifier + within 25 m.
priority = data.assign(point_priority=data.geom_type.eq("Point").astype(int),
                       type_priority=data.osm_type.map({"relation": 0, "way": 1, "node": 2}))
order = priority.sort_values(["point_priority", "type_priority", "osm_id"]).index.tolist()
rank = {index: position for position, index in enumerate(order)}
near = gpd.sjoin(data[["geometry"]], data[["geometry"]], predicate="dwithin", distance=25)
neighbours = near.groupby(level=0).index_right.agg(list).to_dict()
removed = set()
audit = []
specific_flags = [column for column in flag_columns if column != "is_healthcare"]
for index in order:
    if index in removed:
        continue
    for other in neighbours[index]:
        if rank[other] <= rank[index] or other in removed:
            continue
        same_name = bool(identity.loc[index, "name_key"]) and identity.loc[index, "name_key"] == identity.loc[other, "name_key"]
        same_identifier = any(bool(identity.loc[index, field]) and identity.loc[index, field] == identity.loc[other, field]
                              for field in ["wikidata", "ref:crs"])
        shared_category = (data.loc[index, specific_flags] & data.loc[other, specific_flags]).any()
        if (same_name or same_identifier) and shared_category:
            data.loc[index, flag_columns] = data.loc[index, flag_columns] | data.loc[other, flag_columns]
            removed.add(other)
            audit.append({"removed_osm_id": data.loc[other, "osm_id"], "retained_osm_id": data.loc[index, "osm_id"],
                          "reason": "same name/identifier, shared category and geometry within 25 m"})
pd.DataFrame(audit, columns=["removed_osm_id", "retained_osm_id", "reason"]).to_csv(folder / "duplicate_facilities.csv", index=False)
checked = data.drop(index=list(removed)).reset_index(drop=True)
boundary = gpd.read_file("01_study_area/outputs/api_call_boundary.geojson").to_crs(27700)
checked["intersects_study_area"] = checked.intersects(boundary.geometry.iloc[0])
# Retain useful source tags and the full geometry; complete original attributes remain in raw data.
useful = ["osm_id", "osm_type", "osm_numeric_id", "name", "amenity", "healthcare", "shop", "leisure",
          "railway", "station", "usage", "train", "operator", "wikidata", "ref:crs"]
checked = checked[[column for column in useful if column in checked] + flag_columns + ["intersects_study_area", "geometry"]]
# Keep the full collection context; do not discard Nottingham/other nearby destinations.
assert checked.geometry.notna().all() and checked.is_valid.all() and checked.osm_id.is_unique
for column in checked.select_dtypes(include="object").columns:
    checked[column] = checked[column].map(lambda value: json.dumps(value) if isinstance(value, (list, dict)) else value)
output = folder / "amenities_checked.gpkg"
checked.to_file(output, layer="amenities", driver="GPKG", index=False)
saved = gpd.read_file(output)
pd.testing.assert_frame_equal(saved.drop(columns="geometry"), checked.drop(columns="geometry"), check_dtype=False)
assert saved.crs == checked.crs and saved.geometry.geom_equals(checked.geometry).all()
map_copy = Path("02_sources/processed_layers/openstreetmap_amenities.gpkg")
copy2(output, map_copy)
assert gpd.read_file(map_copy).equals(saved)
summary = pd.DataFrame([{"category": category, "collected": int(tags.railway.isin(["station", "halt"]).sum()) if category == "railway_station" else int(collected_counts["is_" + category]),
                         "qa_facilities": int(checked["is_" + category].sum()),
                         "intersecting_study_area": int((checked["is_" + category] & checked.intersects_study_area).sum())} for category in flags])
summary.to_csv(folder / "feature_summary.csv", index=False)
print(summary.to_string(index=False))
print(f"Audited {len(removed)} duplicate representations; saved {len(checked)} real point/area features.")
