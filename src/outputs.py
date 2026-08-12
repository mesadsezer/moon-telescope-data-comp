"""Output writers."""
import csv
from pathlib import Path
import numpy as np
import rasterio
from .models import Statistics


def write_raster(path: Path, data: np.ndarray, profile: dict) -> None:
    """Write a single-band floating GeoTIFF with NaN NoData."""
    with rasterio.open(path, "w", **profile) as dst:
        dst.write(data.astype("float32"), 1)


def write_statistics(path: Path, rows: list[Statistics]) -> None:
    """Write all accumulated outcomes to a CSV, including failures."""
    fields = list(Statistics.__dataclass_fields__)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(row.row() for row in rows)
