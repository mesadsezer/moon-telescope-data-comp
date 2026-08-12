# MoonDEMComparison

`MoonDEMComparison` compares a global Kaguya/LOLA lunar DEM to LROC NAC DTMs without ever reading the complete global GeoTIFF. It crops the global raster to each transformed NAC footprint, then reprojects the NAC elevation grid onto that crop's CRS, transform, and resolution.

## Layout

```text
data/
  global/Lunar_LRO_LOLAKaguya_DEMmerge_60N60S_512ppd.tif
  nac/<any nesting>/NAC_DTM_*.TIF
output/
src/
tests/
```

Only `NAC_DTM_*.TIF` elevation products are selected. Files with `_SHADE`, `_SLOPE`, `_CLR`, or `_LEGEND` are ignored. The pre-existing `global_dem/` and `nac_dtm/` folders are not the default layout; either move data to `data/` or pass explicit paths.

## Install

Python 3.11+ and a GDAL/PROJ build compatible with Rasterio are required.

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
```

## Commands

Inspect metadata without producing output:

```bash
python main.py inspect
python main.py inspect --global-dem "D:/global.tif" --nac-tif "D:/NAC_DTM_AITKEN01.TIF"
```

Run one product, all discovered products, or custom data paths:

```bash
python main.py compare --nac AITKEN01
python main.py compare-all --vertical-offset median
python main.py compare-all --overwrite
python main.py compare --global-dem "/path/global.tif" --nac-tif "/path/NAC_DTM_AITKEN01.TIF"
```

`inspect` prints CRS, affine-derived bounds/resolution, dtype, dimensions, and NoData metadata. It does not write large products.

## Method and scientific interpretation

The global DEM is read through Rasterio windows only. Each NAC footprint is transformed into the global CRS, clipped to its overlap, and then `rasterio.warp.reproject` maps NAC elevations to the exact cropped global grid. Ordinary image resizing is scientifically incorrect: it ignores map projection, pixel footprints, coordinate axes, and NoData semantics.

The original NAC panel remains at native NAC resolution for visual context; metrics use the common, lower-resolution global grid. The output figure includes both, common-limit elevation panels, symmetric robust-percentile difference limits, hillshades, overlay, central profile, and histogram.

Bias is the signed mean residual (NAC minus global); median is less sensitive to outliers; MAE is typical absolute error; RMSE emphasizes large residuals; correlation measures agreement in spatial variation, not vertical agreement. `--vertical-offset median` subtracts the raw median residual before the corrected metrics and difference raster. Raw mean/median are always retained in the CSV. This is a convenience datum adjustment, not a proof that the datasets share a physical vertical datum.

Lunar products can use different longitude domains (for example 0–360 versus -180–180), planetary bodies, or CRS definitions. GDAL/PROJ may reject or ambiguously transform some older lunar WKT definitions. Verify CRS names, longitude convention, and datum/frame in product labels; use a consistent planetary CRS or a carefully documented conversion before interpreting results. A zero overlap or no common valid pixels is reported as a per-product failure and does not stop a batch.

## Outputs and troubleshooting

For each NAC DTM, `output/` receives `<name>_aligned.tif`, `<name>_difference.tif`, and `<name>_comparison.png`; `statistics.csv` includes both successes and failures. GeoTIFFs use the global crop's CRS, transform, and NaN NoData.

If processing fails, first run `inspect` on both TIFFs. Check that paths exist, each source has a CRS and non-identity transform, global coverage reaches the NAC footprint, and GDAL/PROJ recognizes both lunar CRSs. For memory pressure, the global input is already windowed; unusually massive NAC inputs may still make the native diagnostic panel costly, in which case prepare a display overview separately while retaining the common-grid measurement workflow.
