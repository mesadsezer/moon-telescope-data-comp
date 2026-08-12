"""Typed domain models and project exceptions."""
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


class ComparisonError(RuntimeError):
    """A recoverable error while comparing a single DTM."""


@dataclass
class RasterMetadata:
    """Essential source-raster metadata suitable for logging."""
    path: str
    crs: str
    bounds: tuple[float, float, float, float]
    resolution: tuple[float, float]
    dtype: str
    nodata: float | None
    width: int
    height: int


@dataclass
class Statistics:
    """A CSV-ready set of comparison results."""
    nac_file: str
    status: str
    error: str = ""
    valid_pixel_count: int | None = None
    coverage_percent: float | None = None
    raw_mean_difference: float | None = None
    raw_median_difference: float | None = None
    corrected_mean_difference: float | None = None
    corrected_median_difference: float | None = None
    mae: float | None = None
    rmse: float | None = None
    standard_deviation: float | None = None
    minimum_difference: float | None = None
    maximum_difference: float | None = None
    percentile_5: float | None = None
    percentile_95: float | None = None
    pearson_correlation: float | None = None
    vertical_offset_applied: float | None = None

    def row(self) -> dict[str, Any]:
        """Return a serializable row."""
        return asdict(self)
