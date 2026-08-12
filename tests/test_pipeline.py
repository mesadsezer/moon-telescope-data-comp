"""Synthetic georeferenced end-to-end command-line test."""
import sys
from pathlib import Path
import numpy as np
import rasterio
from rasterio.transform import from_origin
import main as cli


def _write(path: Path, data: np.ndarray, transform) -> None:
    with rasterio.open(path, "w", driver="GTiff", width=data.shape[1], height=data.shape[0],
                       count=1, dtype="float32", crs="EPSG:4326", transform=transform,
                       nodata=-9999) as ds:
        ds.write(data.astype("float32"), 1)


def test_complete_cli_pipeline_with_synthetic_rasters(tmp_path: Path, monkeypatch) -> None:
    global_path = tmp_path / "global.tif"
    nac_path = tmp_path / "NAC_DTM_SYNTHETIC.TIF"
    output = tmp_path / "result"
    global_data = np.add.outer(np.arange(20), np.arange(20))
    nac_data = np.add.outer(np.arange(10) * .5, np.arange(10) * .5) + 7
    _write(global_path, global_data, from_origin(0, 20, 1, 1))
    _write(nac_path, nac_data, from_origin(5, 15, .5, .5))
    monkeypatch.setattr(sys, "argv", ["main.py", "compare", "--global-dem", str(global_path),
        "--nac-tif", str(nac_path), "--output-dir", str(output), "--vertical-offset", "median"])
    assert cli.main() == 0
    assert (output / "NAC_DTM_SYNTHETIC_aligned.tif").is_file()
    assert (output / "NAC_DTM_SYNTHETIC_difference.tif").is_file()
    assert (output / "NAC_DTM_SYNTHETIC_comparison.png").is_file()
    assert "success" in (output / "statistics.csv").read_text(encoding="utf-8")
