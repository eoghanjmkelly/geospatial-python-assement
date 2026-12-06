"""Approximate road accessibility in H3 steps, including access and destination legs."""

from collections import deque
from heapq import heapify, heappop, heappush
from pathlib import Path

import geopandas as gpd
import h3
import pandas as pd
from shapely import intersection, length
from shapely.geometry import LineString, Polygon


grid = gpd.read_file("Study_Area/rushcliffe_hex/rushcliffe_h3.gpkg")
assert grid.h3_id.notna().all() and grid.h3_id.is_unique
assert all(h3.is_valid_cell(cell) and h3.get_resolution(cell) == 9 for cell in grid.h3_id)
original_ids = set(grid.h3_id)
result = grid[["h3_id"]].copy()

# Temporary neighbours cover the existing API box, so roads can leave/re-enter Rushcliffe.
# Reuse every original polygon; only outside context cells need temporary geometry.
bbox = gpd.read_file("Study_Area/rushcliffe_hex/api_call_bbox.geojson").to_crs(4326)
assert len(bbox) == 1 and bbox.geometry.is_valid.all()
context_ids = set(h3.h3shape_to_cells_experimental(h3.geo_to_h3shape(bbox.geometry.iloc[0]), res=9, contain="overlap")) | original_ids
outside_ids = sorted(context_ids - original_ids)
outside = gpd.GeoDataFrame({"h3_id": outside_ids}, geometry=[
    Polygon([(longitude, latitude) for latitude, longitude in h3.cell_to_boundary(cell)])
    for cell in outside_ids
], crs=4326)
context = pd.concat([grid[["h3_id", "geometry"]].to_crs(4326), outside], ignore_index=True)
neighbours = {cell: (set(h3.grid_disk(cell, 1)) & context_ids) - {cell} for cell in context_ids}

# The collected snapshot retains roads excluded only for being outside the old study extent.
# Apply the existing eligibility rules again, checking geometry before using these context roads.
road_folder = Path("sources/openstreetmap/roads")
road_file = road_folder / "collected.geojson"
if not road_file.exists():
    road_file = road_folder / "roads_checked.gpkg"
road_cells = set()
road_graph = {}
if road_file.exists():
    roads = gpd.read_file(road_file)
    assert roads.osm_id.notna().all() and roads.osm_id.is_unique
    assert roads.geometry.notna().all() and roads.geometry.is_valid.all() and not roads.geometry.is_empty.any()
    assert roads.geom_type.isin(["LineString", "MultiLineString"]).all()
    eligible = roads.highway.isin(["primary", "secondary", "tertiary", "unclassified", "residential",
                                  "living_street", "service", "primary_link", "secondary_link", "tertiary_link"])
    restricted = roads.access.isin(["no", "private"]) | roads.motor_vehicle.isin(["no", "private"])
    roads = roads.loc[eligible & ~restricted].to_crs(27700)
    assert roads.geometry.is_valid.all()
    matches = gpd.sjoin(context.to_crs(27700), roads[["geometry"]], predicate="intersects")
    # Positive line intersection identifies road presence; lengths never become proximity weights.
    fragments = intersection(matches.geometry.to_numpy(), roads.geometry.loc[matches.index_right].to_numpy())
    road_cells = set(matches.loc[length(fragments) > 0, "h3_id"])
    road_graph = {cell: set() for cell in road_cells}
    pairs = [(cell, other) for cell in sorted(road_cells) for other in neighbours[cell] & road_cells if cell < other]
    borders = gpd.GeoDataFrame({"first": [pair[0] for pair in pairs], "second": [pair[1] for pair in pairs]}, geometry=[
        LineString([(longitude, latitude) for latitude, longitude in
                    h3.directed_edge_to_boundary(h3.cells_to_directed_edge(cell, other))])
        for cell, other in pairs
    ], crs=4326).to_crs(27700)
    crossed = gpd.sjoin(borders, roads[["geometry"]], predicate="intersects")
    # Occupancy alone is insufficient: a mapped road must meet the common cell edge.
    for first, second in crossed[["first", "second"]].drop_duplicates().itertuples(index=False, name=None):
        road_graph[first].add(second)
        road_graph[second].add(first)
else:
    print("Road geometry unavailable: using occupied-cell adjacency only if coverage exists.")

road_csv = road_folder / "h3_features.csv"
if road_csv.exists():
    coverage = pd.read_csv(road_csv, dtype={"h3_id": str})
    assert coverage.h3_id.notna().all() and coverage.h3_id.is_unique
    assert original_ids.issubset(set(coverage.h3_id))
    assert all(h3.is_valid_cell(cell) and h3.get_resolution(cell) == 9 for cell in coverage.h3_id)
    assert coverage.road_length_m.notna().all() and coverage.road_length_m.ge(0).all()
    recorded_roads = set(coverage.loc[coverage.road_length_m.gt(0), "h3_id"])
    if road_file.exists():
        assert road_cells & original_ids == recorded_roads & original_ids, "Road geometry disagrees with original coverage."
    else:
        road_cells = recorded_roads & context_ids
        road_graph = {cell: neighbours[cell] & road_cells for cell in road_cells}

assert all(other in neighbours[cell] and cell in road_graph[other]
           for cell, connected in road_graph.items() for other in connected)

# One multi-source BFS attaches each cell to ALL equally nearest road cells.
# Keeping ties avoids an arbitrary choice of a disconnected road component.
access_steps = dict.fromkeys(road_cells, 0)
entrances = {cell: {cell} for cell in road_cells}
queue = deque(sorted(road_cells))
while queue:
    cell = queue.popleft()
    for other in neighbours[cell]:
        candidate = access_steps[cell] + 1
        if other not in access_steps:
            access_steps[other] = candidate
            entrances[other] = entrances[cell].copy()
            queue.append(other)
        elif access_steps[other] == candidate:
            entrances[other].update(entrances[cell])
result["road_access_steps"] = result.h3_id.map(access_steps).astype("Int64")
assert set(result.loc[result.road_access_steps.eq(0), "h3_id"]) == road_cells & original_ids
print(f"Road graph: {len(context_ids):,} context cells ({len(outside_ids):,} outside grid), "
      f"{len(road_cells):,} road cells, {sum(map(len, road_graph.values())) // 2:,} shared-edge links.")

destination_sources = [
    (Path("sources/openstreetmap/railway_stations/h3_features.csv"), [("railway_station", "station_osm_object_count")]),
    (Path("sources/openstreetmap/amenities/h3_features.csv"),
     [(category, f"{category}_osm_object_count") for category in ("school", "doctors", "hospital", "supermarket")]),
]
for source, variables in destination_sources:
    counts = pd.read_csv(source, dtype={"h3_id": str}) if source.exists() else None
    if counts is not None:
        assert counts.h3_id.notna().all() and counts.h3_id.is_unique
        assert original_ids.issubset(set(counts.h3_id))
        assert all(h3.is_valid_cell(cell) and h3.get_resolution(cell) == 9 for cell in counts.h3_id)
    for name, count_field in variables:
        column = f"{name}_road_steps"
        result[column] = pd.Series(pd.NA, index=result.index, dtype="Int64")
        if counts is None or count_field not in counts:
            print(f"{column}: destination data unavailable; {len(grid):,} nulls.")
            continue
        assert counts[count_field].notna().all() and counts[count_field].ge(0).all()
        assert counts[count_field].mod(1).eq(0).all()
        destinations = set(counts.loc[counts[count_field].gt(0), "h3_id"])
        assert destinations.issubset(context_ids), "Destination cells extend beyond the collected road context."

        # Attach destinations to their nearest roads, retaining the FINAL off-road step cost.
        route_steps = {}
        for destination in destinations:
            for road in entrances.get(destination, set()):
                route_steps[road] = min(route_steps.get(road, float("inf")), access_steps[destination])
        heap = [(steps, cell) for cell, steps in route_steps.items()]
        heapify(heap)
        # Initial exit costs differ: Dijkstra handles them correctly, with unit road-edge costs.
        while heap:
            steps, cell = heappop(heap)
            if steps != route_steps[cell]:
                continue
            for other in road_graph[cell]:
                if steps + 1 < route_steps.get(other, float("inf")):
                    route_steps[other] = steps + 1
                    heappush(heap, (steps + 1, other))
        distances = {}
        for cell in original_ids:
            if cell in destinations:
                distances[cell] = 0
            else:
                reachable = [route_steps[road] for road in entrances.get(cell, set()) if road in route_steps]
                if reachable:
                    distances[cell] = access_steps[cell] + min(reachable)  # Include the INITIAL access leg.
        result[column] = result.h3_id.map(distances).astype("Int64")
        assert set(result.loc[result[column].eq(0), "h3_id"]) == destinations & original_ids
        print(f"{column}: {len(destinations)} destination cells; {result[column].isna().sum()} null/unreachable cells.")

assert result.h3_id.tolist() == grid.h3_id.tolist() and result.h3_id.is_unique
assert result.drop(columns="h3_id").stack().ge(0).all()
output = Path("proximity_calculations/road_network_proximity.csv")
output.parent.mkdir(parents=True, exist_ok=True)
result.to_csv(output, index=False)
assert pd.read_csv(output).h3_id.tolist() == grid.h3_id.tolist()
print(f"Saved {len(result):,} cells and {len(result.columns) - 1} variables; "
      f"road access nulls: {result.road_access_steps.isna().sum()}.")
print("H3 approximation, not routing: roads inside a cell may be disconnected or grade-separated; "
      "nearest-road attachments and finite source extent also limit reachability.")
