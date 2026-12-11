import os
import re
import glob
import math
import numpy as np
import arcpy


AUTO = "Auto-detect"
L2 = "Collection 2 Level-2 (Surface Reflectance)"
L1 = "Level-1 (TOA Reflectance from MTL)"
CUSTOM = "Custom scale and offset"

L2_MULT = 0.0000275
L2_ADD = -0.2
OUT_NODATA = -9999.0


class Toolbox:
    def __init__(self):
        self.label = "Landsat Reflectance"
        self.alias = "landsatrefl"
        self.tools = [LandsatBandToReflectance]


def _band_number(name):
    m = re.search(r"_B(\d{1,2})(?=\D|$)", name, re.IGNORECASE)
    return int(m.group(1)) if m else None


def _scene_prefix(name):
    upper = name.upper()
    for tag in ("_SR_B", "_ST_B", "_B"):
        i = upper.rfind(tag)
        if i > 0:
            return name[:i]
    return os.path.splitext(name)[0]


def _find_mtl(folder, name):
    exact = os.path.join(folder, _scene_prefix(name) + "_MTL.txt")
    if os.path.exists(exact):
        return exact
    hits = glob.glob(os.path.join(folder, "*_MTL.txt"))
    return hits[0] if len(hits) == 1 else None


def _read_mtl(path):
    groups = {}
    current = "ROOT"
    with open(path, encoding="utf-8", errors="ignore") as f:
        for line in f:
            if "=" not in line:
                continue
            key, value = [p.strip() for p in line.split("=", 1)]
            value = value.strip('"')
            if key == "GROUP":
                current = value
            elif key != "END_GROUP":
                groups.setdefault(current, {})[key] = value
    return groups


def _mtl_value(groups, key, group_suffix=None):
    for g, items in groups.items():
        if group_suffix and not g.endswith(group_suffix):
            continue
        if key in items:
            return items[key]
    return None


def _to_reflectance(arr, nodata, zero_nodata, m, a, sin_sun):
    mask = np.zeros(arr.shape, dtype=bool)
    if nodata is not None:
        mask |= arr == nodata
    if zero_nodata:
        mask |= arr == 0
    out = arr.astype(np.float32)
    out *= np.float32(m)
    out += np.float32(a)
    out /= np.float32(sin_sun)
    np.clip(out, 0.0, 1.0, out=out)
    out[mask] = OUT_NODATA
    return out


class LandsatBandToReflectance:
    def __init__(self):
        self.label = "Landsat Band to Reflectance"
        self.description = (
            "Converts a single Landsat band (DN) to reflectance and clamps "
            "the result to the range 0-1."
        )
        self.canRunInBackground = False

    def getParameterInfo(self):
        in_band = arcpy.Parameter(
            displayName="Input Landsat Band",
            name="in_band",
            datatype="GPRasterLayer",
            parameterType="Required",
            direction="Input",
        )

        mode = arcpy.Parameter(
            displayName="Product Level",
            name="mode",
            datatype="GPString",
            parameterType="Required",
            direction="Input",
        )
        mode.filter.type = "ValueList"
        mode.filter.list = [AUTO, L2, L1, CUSTOM]
        mode.value = AUTO

        mtl = arcpy.Parameter(
            displayName="MTL Metadata File (optional, found automatically if beside the band)",
            name="mtl_file",
            datatype="DEFile",
            parameterType="Optional",
            direction="Input",
        )
        mtl.filter.list = ["txt"]

        mult = arcpy.Parameter(
            displayName="Scale Factor (multiplicative)",
            name="scale",
            datatype="GPDouble",
            parameterType="Optional",
            direction="Input",
        )
        mult.value = L2_MULT

        add = arcpy.Parameter(
            displayName="Offset (additive)",
            name="offset",
            datatype="GPDouble",
            parameterType="Optional",
            direction="Input",
        )
        add.value = L2_ADD

        zero_nodata = arcpy.Parameter(
            displayName="Treat DN = 0 as NoData (fill pixels)",
            name="zero_nodata",
            datatype="GPBoolean",
            parameterType="Optional",
            direction="Input",
        )
        zero_nodata.value = True

        out = arcpy.Parameter(
            displayName="Output Reflectance Raster",
            name="out_raster",
            datatype="DERasterDataset",
            parameterType="Required",
            direction="Output",
        )

        return [in_band, mode, mtl, mult, add, zero_nodata, out]

    def updateParameters(self, parameters):
        mode = parameters[1].valueAsText
        parameters[2].enabled = mode in (AUTO, L1)
        parameters[3].enabled = mode == CUSTOM
        parameters[4].enabled = mode == CUSTOM
        return

    def updateMessages(self, parameters):
        if parameters[1].valueAsText == CUSTOM:
            for p in (parameters[3], parameters[4]):
                if p.value is None:
                    p.setErrorMessage("Required for custom scale and offset.")
        return

    def _resolve(self, src, mode, mtl_path, mult, add):
        name = os.path.basename(src)
        upper = name.upper()

        if mode == AUTO:
            if "_ST_B" in upper:
                raise ValueError("Surface temperature (ST) bands are not reflectance bands.")
            mode = L2 if "_SR_B" in upper else L1

        if mode == L2:
            return L2, L2_MULT, L2_ADD, 1.0, None

        if mode == CUSTOM:
            return CUSTOM, float(mult), float(add), 1.0, None

        mtl_path = mtl_path or _find_mtl(os.path.dirname(src), name)
        if not mtl_path:
            raise ValueError("MTL file not found. Provide it, or choose another Product Level.")
        band = _band_number(name)
        if band is None:
            raise ValueError("Could not read the band number from the file name: " + name)

        groups = _read_mtl(mtl_path)
        m = _mtl_value(groups, "REFLECTANCE_MULT_BAND_%d" % band, "RADIOMETRIC_RESCALING")
        a = _mtl_value(groups, "REFLECTANCE_ADD_BAND_%d" % band, "RADIOMETRIC_RESCALING")
        sun = _mtl_value(groups, "SUN_ELEVATION")
        if m is None or a is None:
            raise ValueError("Band %d has no reflectance coefficients (thermal band?)." % band)
        if sun is None:
            raise ValueError("SUN_ELEVATION not found in the MTL file.")

        sin_sun = math.sin(math.radians(float(sun)))
        return L1, float(m), float(a), sin_sun, (band, float(sun), mtl_path)

    def execute(self, parameters, messages):
        src = arcpy.Describe(parameters[0].valueAsText).catalogPath
        mode = parameters[1].valueAsText
        mtl_path = parameters[2].valueAsText
        mult = parameters[3].value
        add = parameters[4].value
        zero_nodata = bool(parameters[5].value)
        out_path = parameters[6].valueAsText

        try:
            used, m, a, sin_sun, info = self._resolve(src, mode, mtl_path, mult, add)
        except ValueError as e:
            arcpy.AddError(str(e))
            raise arcpy.ExecuteError

        arcpy.AddMessage("Input: " + src)
        arcpy.AddMessage("Product level: " + used)
        arcpy.AddMessage("Scale = %g, Offset = %g" % (m, a))
        if info:
            arcpy.AddMessage("Band %d, Sun elevation = %.4f deg, MTL: %s" % info)

        desc = arcpy.Describe(src)
        ext = desc.extent
        sr = desc.spatialReference
        cell_w = desc.meanCellWidth
        cell_h = desc.meanCellHeight
        nodata = arcpy.Raster(src).noDataValue

        arr = arcpy.RasterToNumPyArray(src)
        out_arr = _to_reflectance(arr, nodata, zero_nodata, m, a, sin_sun)
        del arr

        out_ras = arcpy.NumPyArrayToRaster(
            out_arr, arcpy.Point(ext.XMin, ext.YMin), cell_w, cell_h, OUT_NODATA
        )
        out_ras.save(out_path)
        del out_ras, out_arr

        arcpy.management.DefineProjection(out_path, sr)
        arcpy.AddMessage("Saved: " + out_path)
        return
