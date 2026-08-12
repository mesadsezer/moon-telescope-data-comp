from pathlib import Path
import rasterio
from rasterio.transform import from_origin
from src.raster_reader import clipped_window


def test_window_is_clipped_to_dataset(tmp_path: Path) -> None:
    path = tmp_path / "grid.tif"
    with rasterio.open(path, "w", driver="GTiff", width=10, height=10, count=1,
                       dtype="float32", crs="EPSG:4326", transform=from_origin(0, 10, 1, 1)) as ds:
        ds.write(__import__("numpy").zeros((1, 10, 10), dtype="float32"))
    with rasterio.open(path) as ds:
        window = clipped_window((-2, 2, 4, 12), ds)
    assert (window.col_off, window.row_off, window.width, window.height) == (0, 0, 4, 8)
