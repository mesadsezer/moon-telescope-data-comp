"""Raster metadata, validation, and safe window calculations."""
from pathlib import Path
import numpy as np
import rasterio
from rasterio.windows import Window, from_bounds
from .models import ComparisonError, RasterMetadata


def metadata(path: Path) -> RasterMetadata:
    """Read source metadata without loading raster pixels."""
    with rasterio.open(path) as ds:
        validate_georeferencing(ds, path)
        return RasterMetadata(str(path), str(ds.crs), tuple(ds.bounds), ds.res,
                              ds.dtypes[0], ds.nodata, ds.width, ds.height)


def validate_georeferencing(ds: rasterio.DatasetReader, path: Path) -> None:
    """Reject rasters without a usable CRS or non-degenerate transform."""
    if ds.crs is None:
        raise ComparisonError(f"Raster has no CRS: {path}")
    if ds.transform.is_identity or not np.isfinite(tuple(ds.transform)).all():
        raise ComparisonError(f"Raster has unusable affine transform: {path}")
    if ds.width < 1 or ds.height < 1 or ds.res[0] == 0 or ds.res[1] == 0:
        raise ComparisonError(f"Raster has invalid dimensions/resolution: {path}")


def clipped_window(bounds: tuple[float, float, float, float], ds: rasterio.DatasetReader) -> Window:
    """Return integer pixel window intersected with a dataset; fail on no overlap."""
    requested = from_bounds(*bounds, transform=ds.transform)
    full = Window(0, 0, ds.width, ds.height)
    window = requested.round_offsets().round_lengths().intersection(full)
    if window.width <= 0 or window.height <= 0:
        raise ComparisonError("NAC footprint has no overlap with global DEM")
    return window
