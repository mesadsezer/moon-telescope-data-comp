import numpy as np
from src.metrics import calculate


def test_metrics_and_median_offset() -> None:
    global_data = np.array([[1., 2.], [3., 4.]])
    nac_data = global_data + 10
    stat, difference = calculate("nac.tif", global_data, nac_data,
                                 np.ones((2, 2), dtype=bool), "median")
    assert stat.valid_pixel_count == 4
    assert stat.raw_median_difference == 10
    assert stat.vertical_offset_applied == 10
    assert stat.mae == 0
    assert stat.rmse == 0
    assert np.all(difference == 0)


def test_correlation_is_nan_for_constant_arrays() -> None:
    a = np.ones((2, 2))
    stat, _ = calculate("nac.tif", a, a + 1, np.ones((2, 2), dtype=bool))
    assert np.isnan(stat.pearson_correlation)
