"""Map every GeoPackage layer saved in the shared processed-layers folder.

Inputs: verified GeoPackages in 02_sources/processed_layers/.
Outputs: large local source-inspection HTML in 02_sources/outputs/; not a final
demonstration map.
"""

from pathlib import Path

import geopandas as gpd
import folium


# 1. Load the shared inputs; run Python scripts from the repository root.
processed_layers_folder = Path("02_sources/processed_layers")
map_file = Path("02_sources/outputs/data_layers.html")
api_bbox_file = Path("01_study_area/outputs/api_call_bbox.geojson")
api_bbox = gpd.read_file(api_bbox_file) if api_bbox_file.exists() else None

geopackage_files = sorted(processed_layers_folder.glob("*.gpkg"))
if not geopackage_files:
    raise FileNotFoundError(
        f"No GeoPackages found in {processed_layers_folder}. Run the QA scripts first."
    )

# Load every verified layer independently; this large map is source QA only.
map_layers = []
for geopackage_file in geopackage_files:
    layer_names = gpd.list_layers(geopackage_file)["name"].tolist()
    if not layer_names:
        raise ValueError(f"No vector layers found in {geopackage_file}.")

    for layer_name in layer_names:
        display_name = f"{geopackage_file.stem}: {layer_name}"
        data = gpd.read_file(geopackage_file, layer=layer_name)
        if data.crs is None:
            raise ValueError(f"Layer {display_name} has no declared CRS.")
        if geopackage_file.stem.startswith("environment_agency_") and api_bbox is not None:
            # Clip/simplify only flood DISPLAY copies; measurements retain full-detail data.
            display_data = gpd.clip(data.to_crs(27700), api_bbox.to_crs(27700), keep_geom_type=True)
            display_data.geometry = display_data.geometry.simplify(1, preserve_topology=True)  # metres in EPSG:27700
            display_data = display_data.to_crs(4326)
        else:
            display_data = data.to_crs(epsg=4326)
        map_layers.append((display_name, display_data))

layer_colours = ["#176B87", "#B5473C", "#4B7F52", "#8A5A9E", "#B27A20", "#3C5A8F"]

esri_tiles = (
    "https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/"
    "MapServer/tile/{z}/{y}/{x}"
)
esri_attribution = (
    "Tiles &copy; Esri &mdash; Source: Esri, DeLorme, NAVTEQ, USGS, Intermap, "
    "iPC, NRCAN, Esri Japan, METI, Esri China (Hong Kong), Esri (Thailand), "
    "TomTom, 2012"
)
inspection_map = folium.Map(tiles=None, prefer_canvas=True)
folium.TileLayer(
    tiles=esri_tiles, attr=esri_attribution, name="Esri World Street Map"
).add_to(inspection_map)
layer_bounds = []

for layer_index, (display_name, display_data) in enumerate(map_layers):
    layer_colour = layer_colours[layer_index % len(layer_colours)]
    tooltip_fields = [
        column for column in display_data.columns
        if column != display_data.geometry.name
    ][:3]
    tooltip = folium.GeoJsonTooltip(fields=tooltip_fields) if tooltip_fields else None
    folium.GeoJson(
        display_data.to_json(drop_id=True, default=str),
        name=display_name,
        show=display_name.startswith(("rushcliffe_boundary:", "rushcliffe_h3:")),
        style_function=lambda feature, colour=layer_colour: {
            "color": colour,
            "fillColor": colour,
            "weight": 1.5,
            "fillOpacity": 0.12,
        },
        tooltip=tooltip,
    ).add_to(inspection_map)
    layer_bounds.append(display_data.total_bounds)

west = min(bounds[0] for bounds in layer_bounds)
south = min(bounds[1] for bounds in layer_bounds)
east = max(bounds[2] for bounds in layer_bounds)
north = max(bounds[3] for bounds in layer_bounds)
inspection_map.fit_bounds([[south, west], [north, east]])
if api_bbox is not None:
    west, south, east, north = api_bbox.total_bounds
    inspection_map.fit_bounds([[south, west], [north, east]])
folium.LayerControl(collapsed=False).add_to(inspection_map)

map_note = folium.Element(
    '<div style="position:fixed;top:10px;left:50px;z-index:1000;'
    'background:white;padding:8px 10px;border:1px solid #bbb;'
    'font:13px sans-serif;max-width:380px">'
    '<strong>Rushcliffe QA layers</strong><br>'
    'Visual QA only; no suitability results.<br>'
    'Flood display: clipped to API bounds, simplified by 1 m.<br>'
    'Source: Office for National Statistics, Open Government Licence v3.0.<br>'
    'Planning Data / MHCLG and Environment Agency: Open Government Licence v3.0.<br>'
    'OpenStreetMap contributors: ODbL, openstreetmap.org/copyright.<br>'
    'Contains OS data © Crown copyright and database right 2025/2026.</div>'
)
inspection_map.get_root().html.add_child(map_note)

map_file.parent.mkdir(parents=True, exist_ok=True)
# 3. Save results and retain the existing read-back/consistency checks.
inspection_map.save(map_file)
print(f"Mapped {len(map_layers)} spatial layer(s) to {map_file}")
