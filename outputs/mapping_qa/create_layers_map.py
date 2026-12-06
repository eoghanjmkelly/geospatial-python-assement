"""Map every GeoPackage layer saved in the shared processed-layers folder."""

# Set explicit repository-root-relative paths; run this script from the repository root.
from pathlib import Path

# Read GeoPackage layers and convert them to the CRS expected by web maps.
import geopandas as gpd
# Build an interactive map and independent toggleable layer controls.
import folium


# Set the folder where QA scripts place verified GeoPackage copies.
processed_layers_folder = Path("sources/processed_layers")
# Save the map at an explicit location within the mapping QA folder.
map_file = Path("outputs/data_layers.html")
api_bbox_file = Path("Study_Area/rushcliffe_hex/api_call_bbox.geojson")
api_bbox = gpd.read_file(api_bbox_file) if api_bbox_file.exists() else None

# Find every GeoPackage in the shared folder in a stable, predictable order.
geopackage_files = sorted(processed_layers_folder.glob("*.gpkg"))
# Stop with a clear message if there are no processed GeoPackages to map.
if not geopackage_files:
    raise FileNotFoundError(
        f"No GeoPackages found in {processed_layers_folder}. Run the QA scripts first."
    )

# Keep each loaded layer and its display name for mapping and bounds calculation.
map_layers = []
# Read each GeoPackage so multiple files can be added to the same map.
for geopackage_file in geopackage_files:
    # List all named vector layers stored inside this GeoPackage.
    layer_names = gpd.list_layers(geopackage_file)["name"].tolist()
    # Stop if a matching file contains no readable vector layers.
    if not layer_names:
        raise ValueError(f"No vector layers found in {geopackage_file}.")

    # Add every internal layer as its own map layer, not just the first one.
    for layer_name in layer_names:
        # Combine file and layer names so each map control is easy to identify.
        display_name = f"{geopackage_file.stem}: {layer_name}"
        # Read the named layer and all its attributes with GeoPandas.
        data = gpd.read_file(geopackage_file, layer=layer_name)
        # Require a CRS so coordinates can be placed correctly on a web map.
        if data.crs is None:
            raise ValueError(f"Layer {display_name} has no declared CRS.")
        # Transform a display copy to WGS 84; source GeoPackages stay unchanged.
        if geopackage_file.stem.startswith("environment_agency_") and api_bbox is not None:
            # Large river polygons extend far away. Trim and simplify only their map copies.
            # One-metre display simplification does not affect checked files or measurements.
            display_data = gpd.clip(data.to_crs(27700), api_bbox.to_crs(27700), keep_geom_type=True)
            display_data.geometry = display_data.geometry.simplify(1, preserve_topology=True)
            display_data = display_data.to_crs(4326)
        else:
            display_data = data.to_crs(epsg=4326)
        # Store this layer for drawing and calculating the overall map extent.
        map_layers.append((display_name, display_data))

# Choose distinct colours that repeat only if there are more layers than colours.
layer_colours = ["#176B87", "#B5473C", "#4B7F52", "#8A5A9E", "#B27A20", "#3C5A8F"]

# Use Esri's public street-map tiles instead of the blocked OSM tile endpoint.
esri_tiles = (
    "https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/"
    "MapServer/tile/{z}/{y}/{x}"
)
# Include Esri's required attribution for the selected basemap.
esri_attribution = (
    "Tiles &copy; Esri &mdash; Source: Esri, DeLorme, NAVTEQ, USGS, Intermap, "
    "iPC, NRCAN, Esri Japan, METI, Esri China (Hong Kong), Esri (Thailand), "
    "TomTom, 2012"
)
# Start the map without a default tile source, then add the Esri layer explicitly.
inspection_map = folium.Map(tiles=None, prefer_canvas=True)
# Add Esri World Street Map as the basemap and provide its attribution.
folium.TileLayer(
    tiles=esri_tiles, attr=esri_attribution, name="Esri World Street Map"
).add_to(inspection_map)
# Save each layer's bounding box so the map can fit all mapped data.
layer_bounds = []

# Add every loaded dataset as an independently selectable Folium overlay.
for layer_index, (display_name, display_data) in enumerate(map_layers):
    # Cycle through the colour list to distinguish neighbouring overlays.
    layer_colour = layer_colours[layer_index % len(layer_colours)]
    # Choose up to three non-geometry attributes for the feature hover tooltip.
    tooltip_fields = [
        column for column in display_data.columns
        if column != display_data.geometry.name
    ][:3]
    # Build a tooltip only when this layer has attributes to display.
    tooltip = folium.GeoJsonTooltip(fields=tooltip_fields) if tooltip_fields else None
    # Draw the data and add it as a separate layer in the control menu.
    folium.GeoJson(
        # Convert date attributes to text for HTML display; checked files retain their types.
        display_data.to_json(drop_id=True, default=str),
        name=display_name,
        # Start with the study area and H3 cells; switch on source layers one at a time for QA.
        show=display_name.startswith(("rushcliffe_boundary:", "rushcliffe_h3:")),
        style_function=lambda feature, colour=layer_colour: {
            "color": colour,
            "fillColor": colour,
            "weight": 1.5,
            "fillOpacity": 0.12,
        },
        tooltip=tooltip,
    ).add_to(inspection_map)
    # Record the layer's west, south, east, and north bounds in WGS 84.
    layer_bounds.append(display_data.total_bounds)

# Find the combined extent so all processed layers are visible when the map opens.
west = min(bounds[0] for bounds in layer_bounds)
south = min(bounds[1] for bounds in layer_bounds)
east = max(bounds[2] for bounds in layer_bounds)
north = max(bounds[3] for bounds in layer_bounds)
# Zoom the map to include every loaded processed layer.
inspection_map.fit_bounds([[south, west], [north, east]])
# Whole source polygons can extend far beyond Rushcliffe; start the inspection at the study area.
if api_bbox is not None:
    west, south, east, north = api_bbox.total_bounds
    inspection_map.fit_bounds([[south, west], [north, east]])
# Add checkboxes so each processed layer can be switched on or off independently.
folium.LayerControl(collapsed=False).add_to(inspection_map)

# Add a compact map title, purpose note, and the source attribution.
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
# Place the title and attribution in the HTML map above the map controls.
inspection_map.get_root().html.add_child(map_note)

# Create the output folder if needed and write the standalone HTML map.
map_file.parent.mkdir(parents=True, exist_ok=True)
inspection_map.save(map_file)
# Report the number of mapped layers and the generated HTML path.
print(f"Mapped {len(map_layers)} spatial layer(s) to {map_file}")
