"""CRS-aware alignment to a small global DEM window."""
from dataclasses import dataclass
from pathlib import Path
import numpy as np
import rasterio
from rasterio.warp import Resampling, transform_bounds, reproject
from rasterio.windows import transform as window_transform
from .models import ComparisonError
from .raster_reader import clipped_window, validate_georeferencing


@dataclass
class Alignment:
    global_data: np.ndarray
    nac_native: np.ndarray
    nac_aligned: np.ndarray
    valid_mask: np.ndarray
    transform: rasterio.Affine
    crs: rasterio.crs.CRS
    profile: dict


def align(global_path: Path, nac_path: Path) -> Alignment:
    """Read only overlap from global DEM and reproject NAC to its exact grid."""
    with rasterio.open(global_path) as global_ds, rasterio.open(nac_path) as nac_ds:
        validate_georeferencing(global_ds, global_path)
        validate_georeferencing(nac_ds, nac_path)
        try:
            bounds = transform_bounds(nac_ds.crs, global_ds.crs, *nac_ds.bounds,
                                      densify_pts=21)
        except Exception as exc:
            raise ComparisonError(f"Could not transform NAC footprint: {exc}") from exc
        window = clipped_window(bounds, global_ds)
        transform = window_transform(window, global_ds.transform)
        global_data = global_ds.read(1, window=window, masked=True).astype("float64")
        # NAC products are normally manageable in size; retain this view only for
        # diagnostics. The much larger global product is always windowed above.
        native = np.asarray(nac_ds.read(1, masked=True).filled(np.nan), dtype="float64")
        target = np.full(global_data.shape, np.nan, dtype="float64")
        reproject(source=rasterio.band(nac_ds, 1), destination=target,
                  src_transform=nac_ds.transform, src_crs=nac_ds.crs,
                  src_nodata=nac_ds.nodata, dst_transform=transform, dst_crs=global_ds.crs,
                  dst_nodata=np.nan, resampling=Resampling.bilinear)
        global_values = np.asarray(global_data.filled(np.nan))
        valid = np.isfinite(global_values) & np.isfinite(target)
        if not valid.any():
            raise ComparisonError("Overlap contains no common valid elevation pixels")
        profile = global_ds.profile.copy()
        # A small crop cannot retain a source's strip/block dimensions; keeping
        # them while writing an untiled GeoTIFF makes GDAL issue layout warnings.
        profile.pop("blockxsize", None)
        profile.pop("blockysize", None)
        profile.pop("tiled", None)
        profile.update(driver="GTiff", height=global_data.shape[0], width=global_data.shape[1],
                       transform=transform, count=1, dtype="float32", nodata=np.nan,
                       compress="deflate")
        return Alignment(global_values, native, target, valid, transform, global_ds.crs, profile)
