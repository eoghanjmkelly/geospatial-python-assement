"""Prepare the official ONS December 2025 Rushcliffe district boundary."""

from math import isclose
from pathlib import Path

import geopandas as gpd


# 1. Load the original ONS file. The README records its download URL and licence.
# Keeping the local original makes reruns independent of the download service.
folder = Path(__file__).resolve().parent
original = gpd.read_file(folder / "original_boundary.geojson")
print(f"Original records: {len(original)}; original CRS: {original.crs}")
assert original.crs is not None, "Source CRS is missing; investigate before continuing."
assert {"LAD25CD", "LAD25NM"}.issubset(original.columns), "Expected LAD fields are missing."

# 2. Select the district using its official code, rather than a name match.
boundary = original.loc[original["LAD25CD"] == "E07000176"].copy()
print(f"Selected records: {len(boundary)}")
assert len(boundary) == 1, "Expected exactly one Rushcliffe district."
assert boundary["LAD25NM"].tolist() == ["Rushcliffe"], "Unexpected district name."
assert not boundary.geometry.isna().any(), "Missing boundary geometry."
assert not boundary.geometry.is_empty.any(), "Empty boundary geometry."
assert boundary.geometry.is_valid.all(), "Invalid boundary; investigate rather than repair silently."

# 3. Use British National Grid so lengths and areas use metres and square metres.
# The supplied original is already EPSG:27700, so this leaves its coordinates intact.
boundary = boundary.to_crs(epsg=27700)
# GeoPackage reserves FID for its row identifier; preserve the ONS value as a column.
boundary = boundary.rename(columns={"FID": "ons_fid"})

# 4. Check the processed boundary. The broad area range detects major errors;
# agreement with the ONS area attribute provides a more precise integrity check.
area_m2 = boundary.geometry.area.iloc[0]
assert boundary.crs.to_epsg() == 27700, "Incorrect processed CRS."
assert boundary.geometry.geom_type.isin(["Polygon", "MultiPolygon"]).all(), "Expected a polygon."
assert boundary.geometry.is_valid.all() and not boundary.geometry.is_empty.any()
assert 300 < area_m2 / 1_000_000 < 500, "Area is outside the broad 300–500 km² check."
assert isclose(area_m2, boundary["Shape__Area"].iloc[0], abs_tol=0.1, rel_tol=1e-8), \
    "Calculated area differs from the ONS source area."
print("Missing values by field:\n", boundary.isna().sum().to_string())
print(f"CRS: {boundary.crs}; valid geometries: {boundary.geometry.is_valid.sum()}")
print(f"Boundary area: {area_m2:,.2f} m² ({area_m2 / 1_000_000:.3f} km²)")
print("The empty LAD25NMW value is expected: Rushcliffe has no Welsh name.")

# 5. Save the cleaned boundary and check that reading it back preserves the data.
output_file = folder / "rushcliffe_boundary.gpkg"
boundary.to_file(output_file, layer="rushcliffe_boundary", driver="GPKG", index=False)
saved = gpd.read_file(output_file, layer="rushcliffe_boundary")
assert saved.equals(boundary), "GeoPackage read-back differs from the processed boundary."
print(f"All boundary checks passed. Saved {len(saved)} district to {output_file}")
