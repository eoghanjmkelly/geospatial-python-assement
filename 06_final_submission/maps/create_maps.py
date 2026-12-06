"""Create two small interview maps from saved H3 data and suitability results.

Inputs: saved H3 geometry, six source variables, model scores and evaluated candidate
characteristics.
Outputs: two small final HTML maps, candidate handover tables and a compact size audit.
"""

import json
from pathlib import Path
from shutil import copy2

import folium
import geopandas as gpd
import pandas as pd
from branca.colormap import LinearColormap


# 1. Load the shared inputs; run Python scripts from the repository root.
ROOT = Path(__file__).resolve().parents[2]
folder = ROOT / "06_final_submission/maps"
folder.mkdir(parents=True, exist_ok=True)
paths = [folder / "01_h3_variables.html", folder / "02_housing_suitability.html"]
old_sizes = {path.name: path.stat().st_size if path.exists() else None for path in paths}

# Six themes: avoid the EDA's redundant FZ2/FZ3 and supermarket/healthcare pairs.
variables = {
    "green_belt_pct": ("Green Belt coverage", "% of full H3 cell"),
    "flood_zone_3_pct": ("Flood Zone 3 coverage", "% of full H3 cell"),
    "uprn_over_20_steps": ("Proximity to >20 UPRNs (development proxy)", "H3 steps"),
    "road_access_steps": ("Access to nearest eligible road cell", "H3 steps"),
    "supermarket_road_steps": ("Supermarket accessibility via road cells", "approximate H3 steps"),
    "age_20_34_pct": ("Age 20–34 share (2021 area-weighted estimate)", "% of estimated population"),
}
fields = ["h3_id", *variables]
score_fields = [
    "h3_id", "suitability_score", "suitability_rank", "eligible", "candidate_area_id",
    "partial_boundary_cell", "strong_flood_screen", "factor_data_complete",
    "flood_zone_3_pct", "green_belt_pct",
]
model_folder = ROOT / "04_model/suitability_modelling/outputs"
grid = gpd.read_file(ROOT / "01_study_area/rushcliffe_hex/rushcliffe_h3.gpkg")[["h3_id", "geometry"]]
boundary = gpd.read_file(ROOT / "01_study_area/rushcliffe/rushcliffe_boundary.gpkg")[["geometry"]]
data = pd.read_csv(ROOT / "04_model/outputs/h3_modelling_dataset.csv", usecols=fields, dtype={"h3_id": str})
scores = pd.read_csv(model_folder / "suitability_scores.csv", usecols=score_fields + ["top_decile_candidate"], dtype={"h3_id": str})
candidates = pd.read_csv(model_folder / "candidate_areas.csv", usecols=["candidate_area_id", "cell_count", "area_ha", "mean_score"])
# Two small handover tables are final deliverables; large intermediate data stays in its stage.
candidate_folder = ROOT / "06_final_submission/candidate_results"
candidate_folder.mkdir(parents=True, exist_ok=True)
for source in [model_folder / "candidate_areas.csv", ROOT / "05_model_evaluation/outputs/candidate_validation.csv"]:
    copy2(source, candidate_folder / source.name)
    pd.testing.assert_frame_equal(pd.read_csv(source), pd.read_csv(candidate_folder / source.name))

# 2. Validate the original IDs and inputs before calculating measures.
assert len(variables) == 6 and grid.h3_id.notna().all() and grid.h3_id.is_unique
for table in (data, scores):
    assert table.h3_id.notna().all() and table.h3_id.is_unique
    assert table.h3_id.tolist() == grid.h3_id.tolist()
assert scores.eligible.isin([True, False]).all()
assert scores.loc[scores.eligible, "suitability_score"].between(0, 1).all()
assert scores.loc[~scores.eligible, ["suitability_score", "suitability_rank"]].isna().all().all()
assert scores.candidate_area_id.notna().equals(scores.top_decile_candidate)
assert candidates.candidate_area_id.is_unique


def display_geojson(frame):
    """Round only a display copy to six decimal places (about 0.1 m)."""
    display = frame.to_crs(4326).copy()
    display.geometry = display.geometry.set_precision(0.000001)
    assert display.geometry.notna().all() and display.is_valid.all() and not display.is_empty.any()
    return json.loads(display.to_json(drop_id=True, na="null"))


boundary_json = display_geojson(boundary)
west, south, east, north = boundary.to_crs(4326).total_bounds


def base_map(title):
    """Use the same basemap and boundary extent for both views."""
    view = folium.Map(tiles=None, prefer_canvas=True)
    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
        attr="Tiles &copy; Esri; data &copy; Esri and contributors",
        name="Esri World Street Map",
    ).add_to(view)
    view.fit_bounds([[south, west], [north, east]])
    view.get_root().html.add_child(folium.Element(
        f'<div style="position:fixed;top:12px;left:50%;transform:translateX(-50%);z-index:1000;'
        f'background:white;padding:6px 12px;border:1px solid #777;font:14px sans-serif">{title}</div>'
    ))
    return view


# Serialize the seven requested properties once, not one geometry layer per variable.
explorer_frame = grid.merge(data[fields], on="h3_id", validate="one_to_one", sort=False)
explorer_json = display_geojson(explorer_frame)
assert len(explorer_json["features"]) == len(grid)
assert all(set(feature["properties"]) == set(fields) for feature in explorer_json["features"])
serialized = pd.DataFrame([feature["properties"] for feature in explorer_json["features"]])
pd.testing.assert_frame_equal(serialized[fields].convert_dtypes(), data[fields].convert_dtypes())

specs = {}
for field, (label, units) in variables.items():
    values = data[field].dropna()
    assert len(values) and values.ge(0).all()
    if field in ("green_belt_pct", "flood_zone_3_pct"):
        lower, upper, scale_note = 0, 100, "Fixed percentage scale"
    else:
        lower, upper = (values.quantile(0.02), values.quantile(0.98)) if field == "age_20_34_pct" else (0, values.quantile(0.98))
        scale_note = "Colour tails capped; hover retains the actual value"
    upper = max(float(upper), float(lower) + 1)
    colours = ["#1a9850", "#91cf60", "#fee08b", "#fc8d59", "#d73027"] if field.endswith("_steps") else ["#ffffcc", "#a1dab4", "#41b6c4", "#2c7fb8", "#253494"]
    specs[field] = {"label": label, "units": units, "minimum": float(lower), "maximum": upper,
                    "colours": colours, "scale_note": scale_note}

explorer = base_map("Rushcliffe: six H3 variables")
variable_layer = folium.GeoJson(
    explorer_json, name="Selected H3 variable", show=True,
    style_function=lambda feature: {"color": "#ffffff", "weight": 0.25, "fillColor": "#bdbdbd", "fillOpacity": 0.85},
).add_to(explorer)
options = "".join(f'<option value="{field}">{label}</option>' for field, (label, _) in variables.items())
explorer.get_root().html.add_child(folium.Element(
    '<div id="variable-selector" style="background:white;padding:8px;border:1px solid #777;max-width:330px;font:12px sans-serif">'
    '<label for="h3-variable"><b>Display variable</b></label><br><select id="h3-variable" style="width:320px">'
    + options + '</select><div id="h3-legend" style="margin-top:6px"></div>'
    '<hr style="margin:6px 0">Full existing H3 cells; boundary shown separately.<br>Road-cell accessibility approximates connectivity, not routing.'
    '<br>Age is contextual; the UPRN threshold is a proxy.</div>'
))
# Reuse the notebook's dropdown: restyle one layer and update only the active tooltip.
# Folium already wraps this script, so it must not contain another <script> tag.
script = """
window.addEventListener('load', function() {
  const map = __MAP__, layer = __LAYER__, specs = __SPECS__;
  const select = document.getElementById('h3-variable');
  const legend = document.getElementById('h3-legend');
  function colourFor(value, spec) {
    if (value === null || value === undefined || !Number.isFinite(Number(value))) return '#bdbdbd';
    const ratio = Math.max(0, Math.min(1, (value - spec.minimum) / (spec.maximum - spec.minimum)));
    return spec.colours[Math.min(spec.colours.length - 1, Math.floor(ratio * spec.colours.length))];
  }
  function updateVariable() {
    const field = select.value, spec = specs[field];
    layer.setStyle(feature => ({color:'#ffffff', weight:0.25, fillOpacity:0.85, fillColor:colourFor(feature.properties[field], spec)}));
    layer.eachLayer(cell => {
      const value = cell.feature.properties[field];
      const text = value === null || value === undefined ? 'No data / unreachable' : Number(value).toLocaleString('en-GB', {maximumFractionDigits:2}) + ' ' + spec.units;
      cell.unbindTooltip();
      cell.bindTooltip('<b>' + cell.feature.properties.h3_id + '</b><br>' + spec.label + ': ' + text);
    });
    const swatches = spec.colours.map(colour => '<span style="display:inline-block;width:35px;height:12px;background:' + colour + '"></span>').join('');
    legend.innerHTML = '<b>' + spec.label + '</b><br>' + swatches + '<br>' + spec.minimum.toFixed(2) + ' to ' + spec.maximum.toFixed(2) + ' ' + spec.units + '<br>' + spec.scale_note + '<br><span style="background:#bdbdbd">&nbsp;&nbsp;&nbsp;</span> No data / unreachable (distinct from zero)';
  }
  const control = L.control({position:'topleft'});
  control.onAdd = function() {
    const container = L.DomUtil.create('div', 'leaflet-control');
    container.appendChild(document.getElementById('variable-selector'));
    L.DomEvent.disableClickPropagation(container);
    L.DomEvent.disableScrollPropagation(container);
    return container;
  };
  control.addTo(map);
  select.addEventListener('change', updateVariable);
  updateVariable();
});
"""
script = script.replace("__MAP__", explorer.get_name()).replace("__LAYER__", variable_layer.get_name()).replace("__SPECS__", json.dumps(specs))
explorer.get_root().script.add_child(folium.Element(script))

# Use saved eligibility flags and scores; no model or ranking calculation occurs here.
map_scores = scores[score_fields].copy()
statuses = []
for row in scores.itertuples(index=False):
    reasons = []
    if row.partial_boundary_cell:
        reasons.append("Partial boundary cell")
    if row.strong_flood_screen:
        reasons.append("Flood Zone 3 screen")
    if not row.factor_data_complete:
        reasons.append("Missing model factors")
    statuses.append("; ".join(reasons) if reasons else ("Eligible" if row.eligible else "Ineligible"))
map_scores["screening_status"] = statuses
suitability_json = display_geojson(grid.merge(map_scores, on="h3_id", validate="one_to_one", sort=False))
serialized = pd.DataFrame([feature["properties"] for feature in suitability_json["features"]])
pd.testing.assert_frame_equal(serialized[map_scores.columns].convert_dtypes(), map_scores.convert_dtypes())
assert all(set(feature["properties"]) == set(map_scores.columns) for feature in suitability_json["features"])

# Reconstruct DISPLAY outlines from saved group membership, without regrouping candidates.
member_ids = scores.loc[scores.candidate_area_id.notna(), ["h3_id", "candidate_area_id"]]
assert member_ids.groupby("candidate_area_id").size().to_dict() == candidates.set_index("candidate_area_id").cell_count.to_dict()
candidate_display = grid.merge(member_ids, on="h3_id", validate="one_to_one").dissolve(by="candidate_area_id", as_index=False)[["candidate_area_id", "geometry"]]
candidate_display = candidate_display.merge(candidates, on="candidate_area_id", validate="one_to_one")
candidate_json = display_geojson(candidate_display)
assert len(candidate_json["features"]) == len(candidates)

score_colours = LinearColormap(["#d73027", "#fee08b", "#1a9850"], vmin=0, vmax=1)
score_colours.caption = "Eligible-cell suitability score (0 = lower, 1 = higher)"


def suitability_style(feature):
    properties = feature["properties"]
    if properties["partial_boundary_cell"]:
        colour = "#9ca3af"
    elif properties["strong_flood_screen"]:
        colour = "#7f1d1d"
    elif not properties["eligible"] or properties["suitability_score"] is None:
        colour = "#d1d5db"
    else:
        colour = score_colours(properties["suitability_score"])
    return {"color": "#ffffff", "weight": 0.25, "fillColor": colour, "fillOpacity": 0.85}


suitability = base_map("Rushcliffe: illustrative housing suitability screening")
folium.GeoJson(
    suitability_json, name="H3 suitability scores",
    style_function=suitability_style,
    tooltip=folium.GeoJsonTooltip(
        fields=["h3_id", "suitability_score", "suitability_rank", "candidate_area_id", "screening_status", "flood_zone_3_pct", "green_belt_pct"],
        aliases=["H3 ID", "Score (0–1)", "Rank", "Candidate group", "Status / reasons", "Flood Zone 3 (%)", "Green Belt (%)"],
        localize=True,
    ),
).add_to(suitability)
folium.GeoJson(
    candidate_json, name=f"Top-decile candidate groups ({len(candidates)})",
    style_function=lambda feature: {"color": "#f59e0b", "weight": 2.5, "fill": False},
    tooltip=folium.GeoJsonTooltip(fields=["candidate_area_id", "cell_count", "area_ha", "mean_score"], aliases=["Group", "Cells", "Area (ha)", "Mean score"], localize=True),
).add_to(suitability)
score_colours.add_to(suitability)
suitability.get_root().html.add_child(folium.Element(
    '<div style="position:fixed;bottom:28px;left:12px;z-index:1000;background:white;padding:8px;border:1px solid #777;font:12px sans-serif">'
    '<b>Screening status</b><br><span style="color:#9ca3af">&#9632;</span> Partial boundary: ineligible<br>'
    '<span style="color:#7f1d1d">&#9632;</span> Flood Zone 3 screen<br><span style="color:#d1d5db">&#9632;</span> Other ineligible / unscored<br>'
    '<span style="color:#f59e0b">&#9633;</span> Top-decile candidate groups<br>'
    'Blank scores/ranks are unavailable, not zero.<br>Green Belt/conservation are soft model factors.'
    '<br>Illustrative screening, not confirmed developable sites.<br>Full H3 cells retained; partial edge cells are excluded.</div>'
))
# Add the boundary last so opaque cell fills cannot hide its outline.
for view, path in zip([explorer, suitability], paths):
    folium.GeoJson(
        boundary_json, name="Rushcliffe boundary",
        style_function=lambda feature: {"color": "#111827", "weight": 2, "fill": False},
    ).add_to(view)
    folium.LayerControl(collapsed=True).add_to(view)
    view.save(path)

# Check the prepared features and disk sizes, never reload complete HTML for QA.
summary = {
    "h3_features_per_map": len(grid), "explorer_variables": list(variables),
    "explorer_properties": fields, "suitability_properties": list(map_scores.columns),
    "eligible_cells": int(scores.eligible.sum()), "excluded_cells": int((~scores.eligible).sum()),
    "candidate_cells": len(member_ids), "candidate_groups": len(candidates),
    "explorer_null_counts": data[list(variables)].isna().sum().to_dict(),
    "geometry_decimal_places": 6, "external_assets": "Leaflet/Folium CDNs and Esri tiles require internet; no Python server",
    "maps": [],
}
for path in paths:
    assert path.is_file() and path.stat().st_size > 0
    summary["maps"].append({"file": path.name, "bytes": path.stat().st_size, "previous_bytes": old_sizes[path.name]})
    print(f"Saved {path}: {path.stat().st_size / 1_000_000:.2f} MB; {len(grid):,} H3 features")
# 3. Save results and retain the existing read-back/consistency checks.
(ROOT / "06_final_submission/outputs/map_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
print(f"Six explorer variables; {summary['eligible_cells']:,} eligible cells; {len(member_ids)} candidate cells in {len(candidates)} groups.")
print("Saved values match the CSVs; source geometries and model results are unchanged. Open the HTML files directly in a browser.")
