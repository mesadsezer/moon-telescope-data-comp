"""Numerically robust DEM comparison metrics."""
import numpy as np
from .models import ComparisonError, Statistics


def calculate(nac_file: str, global_data: np.ndarray, nac_data: np.ndarray,
              mask: np.ndarray, vertical_offset: str = "none") -> tuple[Statistics, np.ndarray]:
    """Calculate raw and optionally median-corrected residual statistics."""
    if not mask.any():
        raise ComparisonError("Cannot calculate metrics with an empty mask")
    raw = nac_data[mask] - global_data[mask]
    offset = float(np.median(raw)) if vertical_offset == "median" else 0.0
    corrected = raw - offset
    correlation = float("nan")
    if raw.size > 1 and np.ptp(global_data[mask]) > 0 and np.ptp(nac_data[mask]) > 0:
        correlation = float(np.corrcoef(global_data[mask], nac_data[mask])[0, 1])
    stat = Statistics(nac_file=nac_file, status="success", valid_pixel_count=int(mask.sum()),
        coverage_percent=float(mask.sum() / mask.size * 100), raw_mean_difference=float(raw.mean()),
        raw_median_difference=float(np.median(raw)), corrected_mean_difference=float(corrected.mean()),
        corrected_median_difference=float(np.median(corrected)), mae=float(np.mean(abs(corrected))),
        rmse=float(np.sqrt(np.mean(corrected ** 2))), standard_deviation=float(corrected.std()),
        minimum_difference=float(corrected.min()), maximum_difference=float(corrected.max()),
        percentile_5=float(np.percentile(corrected, 5)), percentile_95=float(np.percentile(corrected, 95)),
        pearson_correlation=correlation, vertical_offset_applied=offset)
    difference = np.full(mask.shape, np.nan, dtype="float64")
    difference[mask] = corrected
    return stat, difference
