# Landsat Band to Reflectance – ArcGIS Pro Toolbox

A Python Toolbox for ArcGIS Pro designed to convert Landsat Digital Numbers (DN) into Top-of-Atmosphere (TOA) or Surface Reflectance values.

## Overview

**Landsat Band to Reflectance** is a geoprocessing tool developed for ArcGIS Pro. It provides a straightforward workflow for converting individual Landsat raster bands into reflectance values using the appropriate radiometric scaling coefficients.

The toolbox supports three conversion approaches: Landsat Collection 2 Level-2 Surface Reflectance, Landsat Level-1 Top-of-Atmosphere Reflectance, and custom scale and offset parameters.

It also supports automatic product-level detection, MTL metadata extraction, and NoData pixel handling.

## Features

- Automatic Landsat product-level detection.
- Landsat Collection 2 Level-2 Surface Reflectance conversion.
- Landsat Level-1 Top-of-Atmosphere Reflectance conversion.
- Automatic extraction of radiometric coefficients from MTL metadata.
- Automatic detection of MTL files located alongside the input raster.
- Custom multiplicative scale factor and additive offset.
- Optional treatment of zero-valued pixels as NoData.
- Floating-point reflectance output (32-bit).
- Configurable output raster location.
- Integration with ArcGIS Pro geoprocessing workflows.

## Supported Conversion Methods

### 1. Landsat Collection 2 Level-2 Surface Reflectance

The toolbox applies the official Collection 2 Level-2 optical surface reflectance scaling coefficients:

$$
\rho = DN \times 0.0000275 - 0.2
$$

Where:

- $\rho$: Surface reflectance.
- $DN$: Digital Number.
- $0.0000275$: Multiplicative scaling factor.
- $-0.2$: Additive offset.

### 2. Landsat Level-1 Top-of-Atmosphere Reflectance

For Level-1 products, the toolbox extracts the required radiometric coefficients and solar elevation angle from the Landsat MTL metadata file.

The TOA reflectance is calculated using:

$$
\rho_{\lambda} =
\frac{M_{\rho} \times DN + A_{\rho}}
{\sin(\theta_{SE})}
$$

Where:

- $DN$: Digital Number.
- $M_{\rho}$: Reflectance multiplicative scaling factor.
- $A_{\rho}$: Reflectance additive scaling factor.
- $\theta_{SE}$: Solar elevation angle.
- $\rho_{\lambda}$: Top-of-atmosphere reflectance at a specific wavelength.

The solar elevation angle is converted from degrees to radians before calculating the sine.

### 3. Custom Scale and Offset

Users can specify custom multiplicative and additive coefficients.

The conversion is performed using:

$$
\rho = DN \times Scale + Offset
$$

This mode does not apply an additional solar elevation correction.

## Input Parameters

| Parameter | Description |
|---|---|
| Input Landsat Band | Input single-band Landsat raster. |
| Product Level | Auto-detect, Level-2, Level-1, or Custom. |
| MTL Metadata File | Optional Landsat metadata file. |
| Scale Factor | Custom multiplicative coefficient. |
| Offset | Custom additive coefficient. |
| Treat DN = 0 as NoData | Option to mask zero-valued pixels. |
| Output Reflectance Raster | Destination for the output raster. |

## Automatic Product-Level Detection

When Auto-detect is selected:

- Files containing `_SR_B` in their names are identified as Level-2 Surface Reflectance products.
- Files containing `_ST_B` are rejected because surface temperature bands are not reflectance bands.
- Other input band filenames are treated as Level-1 products and require the corresponding MTL metadata.

For reliable automatic detection, retain the original Landsat product filenames.

## NoData Handling

The toolbox supports two NoData conditions:

1. Existing NoData values from the input raster.
2. Zero-valued pixels, when the corresponding option is enabled.

The output NoData value is set to:

$$
NoData = -9999
$$

The output raster is stored as 32-bit floating-point data.

## Requirements

- ArcGIS Pro.
- ArcPy.
- NumPy.

ArcPy and NumPy are provided through the ArcGIS Pro Python environment.

## Installation

1. Download `LandsatReflectance.pyt` from this repository.
2. Open ArcGIS Pro.
3. Open the **Catalog** pane.
4. Locate the **Toolboxes** section.
5. Right-click **Toolboxes** and select **Add Toolbox**.
6. Browse to the downloaded `LandsatReflectance.pyt` file.
7. Expand the toolbox.
8. Open **Landsat Band to Reflectance**.

The tool is now available in the ArcGIS Pro geoprocessing environment.

## Usage

1. Select an input Landsat raster band.
2. Choose the appropriate product level.
3. Select an MTL metadata file when required, or allow automatic detection.
4. Configure the scale factor and offset when using Custom mode.
5. Choose whether zero-valued pixels should be treated as NoData.
6. Specify the output raster location.
7. Run the tool.

## Output Characteristics

The resulting raster has the following characteristics:

- Data type: 32-bit floating point.
- Output NoData value: -9999.
- Reflectance range: 0–1, due to the clipping operation implemented in the current version.
- Spatial reference: inherited from the input raster.
- Pixel size: inherited from the input raster.

## Important Notes and Limitations

- The toolbox processes one raster band at a time.
- Level-1 conversion requires valid MTL metadata containing the appropriate band coefficients and solar elevation angle.
- The input filename must contain a recognizable band number for Level-1 metadata extraction.
- Thermal surface temperature bands are not supported.
- The current implementation loads the complete input raster into memory. Large raster datasets may require substantial RAM.
- Reflectance values are clipped to the range 0–1. Consequently, values outside this interval are modified.
- The toolbox performs radiometric conversion; it does not perform atmospheric correction on Level-1 data or remove clouds and cloud shadows.
- The custom conversion mode applies only the specified scale and offset without solar angle correction.

## Data Source and Acknowledgment

Landsat imagery and associated metadata are provided by the United States Geological Survey (USGS).

This project is an independent geospatial tool and is not affiliated with or officially endorsed by Esri or the USGS.

## Author

Developed for Landsat remote sensing and geospatial analysis.

## License

No open-source license is currently provided.

All rights are reserved by the author unless otherwise stated.

Public access to this repository does not automatically grant permission to redistribute, modify, or commercially use the source code.
