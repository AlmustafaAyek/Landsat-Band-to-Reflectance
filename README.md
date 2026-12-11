# Landsat Band to Reflectance

An ArcGIS Pro Python Toolbox for converting Landsat digital numbers (DN) into reflectance values.

## Overview

**Landsat Band to Reflectance** is a Python-based geoprocessing tool developed for ArcGIS Pro. It converts individual Landsat raster bands into reflectance values using the appropriate radiometric rescaling coefficients.

The toolbox supports automatic product-level detection, metadata-based conversion, and custom scale and offset parameters.

## Features

- Automatic Landsat product-level detection.
- Landsat Collection 2 Level-2 Surface Reflectance conversion.
- Landsat Level-1 TOA Reflectance conversion using MTL metadata.
- Automatic detection of Landsat MTL metadata files.
- Custom scale factor and offset support.
- NoData pixel handling.
- Reflectance output in floating-point format.
- Integration with ArcGIS Pro geoprocessing workflows.

## Supported Conversion Methods

### 1. Collection 2 Level-2 Surface Reflectance

The conversion uses the USGS scaling coefficients:

\[
\rho = DN \times 0.0000275 - 0.2
\]

### 2. Level-1 Top-of-Atmosphere Reflectance

Reflectance is calculated using the coefficients provided in the Landsat MTL metadata file:

\[
\rho_{\lambda} =
\frac{M_{\rho} \times DN + A_{\rho}}
{\sin(\theta_{SE})}
\]

Where:

- \(DN\): Digital Number.
- \(M_{\rho}\): Reflectance multiplicative scaling factor.
- \(A_{\rho}\): Reflectance additive scaling factor.
- \(\theta_{SE}\): Solar elevation angle.

### 3. Custom Conversion

Users can specify their own multiplicative scale factor and additive offset.

## Requirements

- ArcGIS Pro
- ArcPy
- NumPy

The tool is designed to run within the ArcGIS Pro Python environment.

## Installation

1. Download `LandsatReflectance.pyt` from this repository.
2. Open ArcGIS Pro.
3. Open the Catalog pane.
4. Right-click Toolboxes.
5. Select Add Toolbox.
6. Browse to the downloaded `.pyt` file.
7. Open the toolbox and run **Landsat Band to Reflectance**.

## Usage

1. Select an input Landsat raster band.
2. Choose the appropriate product level or use Auto-detect.
3. Provide an MTL file when needed, or allow automatic detection.
4. Configure custom scale and offset values when applicable.
5. Select the output raster location.
6. Run the tool.

## Output

The output is a floating-point raster containing reflectance values.

The current implementation clips the calculated reflectance values to the range 0–1 and uses -9999 as the output NoData value.

## Limitations

- The tool processes one raster band at a time.
- Level-1 conversion requires valid reflectance coefficients and solar elevation metadata.
- The current implementation loads the input raster into memory during processing.
- The reflectance clipping behavior should be considered when interpreting values outside the 0–1 range.

## Author

Developed for Landsat remote sensing and geospatial analysis.

## Acknowledgment

Landsat data and metadata are provided by the U.S. Geological Survey (USGS).

