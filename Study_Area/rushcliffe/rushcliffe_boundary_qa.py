"""Prepare and quality-check the official ONS Rushcliffe district boundary."""

# Compare calculated and published areas while allowing for floating-point rounding.
from math import isclose
# Copy the verified GeoPackage into the shared folder of final QA layers.
from shutil import copy2
# Build explicit repository-root-relative paths; run this script from the repository root.
from pathlib import Path

# Read and write vector datasets while preserving their CRS and geometry.
import geopandas as gpd


# Point to the retained, unchanged ONS GeoJSON source file.
source_file = Path("Study_Area/rushcliffe/rushcliffe_original_boundary.geojson")
# Set the explicit path for the processed GeoPackage created by this script.
output_file = Path("Study_Area/rushcliffe/rushcliffe_boundary.gpkg")
# Set the shared folder used by the standalone mapping QA script.
processed_layers_folder = Path("sources/processed_layers")

# Load the source features and their attributes into a GeoDataFrame.
boundary = gpd.read_file(source_file)

# List the source attributes needed to identify the district and check its area.
required_fields = {"LAD25CD", "LAD25NM", "Shape__Area"}

# Find any required attributes that are absent from the source data.
missing_fields = required_fields.difference(boundary.columns)
# Stop early if the source does not contain the fields needed for QA.
if missing_fields:
    # Name the missing fields so the source problem is clear to the user.
    raise ValueError(f"Source is missing expected fields: {sorted(missing_fields)}")

# Require British National Grid, whose coordinate units are metres.
if boundary.crs is None or boundary.crs.to_epsg() != 27700:
    # Do not calculate area if the CRS is missing or is not the expected one.
    raise ValueError("Expected the source boundary to use EPSG:27700.")

# Select Rushcliffe by its official local-authority district code.
boundary = boundary.loc[boundary["LAD25CD"] == "E07000176"].copy()
# Check that the code selected exactly one feature and that its name agrees.
if len(boundary) != 1 or boundary["LAD25NM"].iloc[0] != "Rushcliffe":
    # Stop rather than saving a missing, duplicate, or unexpected district.
    raise ValueError("Expected exactly one district named Rushcliffe (E07000176).")

# Get the selected district's geometry column for the geometry checks below.
geometry = boundary.geometry
# Reject missing, empty, or topologically invalid boundary geometry.
if geometry.isna().any() or geometry.is_empty.any() or not geometry.is_valid.all():
    # Require the source issue to be investigated instead of silently repaired.
    raise ValueError("Boundary geometry is missing, empty or invalid.")
# Allow polygon or multipolygon geometry, both of which represent district areas.
if not geometry.geom_type.isin(["Polygon", "MultiPolygon"]).all():
    # Stop if the district is represented by a non-area geometry type.
    raise ValueError("Expected the district boundary to be polygon geometry.")

# Calculate the district area in square metres using EPSG:27700 coordinates.
area_m2 = geometry.area.iloc[0]
# Read the ONS-published area attribute for comparison with the calculation.
ons_area_m2 = boundary["Shape__Area"].iloc[0]
# Compare the areas using tolerances to allow for small numeric rounding differences.
if not isclose(area_m2, ons_area_m2, abs_tol=0.1, rel_tol=1e-8):
    # Stop if calculated geometry area materially differs from the ONS value.
    raise ValueError("Calculated area does not match the ONS Shape__Area value.")

# GeoPackage reserves FID for its internal row identifier, so preserve the source field under another name.
boundary = boundary.rename(columns={"FID": "ons_fid"})
# Write the checked feature and its attributes to a named GeoPackage layer.
boundary.to_file(output_file, layer="rushcliffe_boundary", driver="GPKG", index=False)

# Reopen the output to check what was actually written to disk.
saved_boundary = gpd.read_file(output_file, layer="rushcliffe_boundary")
# Compare all attributes and geometry against the data that was written.
if not saved_boundary.equals(boundary):
    # Report a failed round-trip check instead of claiming the output is valid.
    raise ValueError("Saved GeoPackage does not match the checked boundary.")

# Create the shared folder if this is the first QA layer being processed.
processed_layers_folder.mkdir(parents=True, exist_ok=True)
# Copy the verified boundary GeoPackage into the shared processed-layers folder.
processed_boundary_file = Path("sources/processed_layers/rushcliffe_boundary.gpkg")
copy2(output_file, processed_boundary_file)
# Reopen the shared copy so the map will use a file that has also been checked.
processed_boundary = gpd.read_file(processed_boundary_file, layer="rushcliffe_boundary")
# Check that the shared copy matches the locally saved, verified boundary.
if not processed_boundary.equals(saved_boundary):
    # Stop if the central copy differs from the QA-checked output.
    raise ValueError("Processed-layers copy does not match the checked boundary.")

# Print the key QA results and the location of the saved output.
print(
    # Report the number of records, verified CRS, and calculated area.
    f"Boundary QA passed: {len(saved_boundary)} valid district, "
    # Append the CRS, area, and paths to both generated copies.
    f"{saved_boundary.crs}, {area_m2:,.2f} m². Saved to {output_file} "
    f"and {processed_boundary_file}."
)
