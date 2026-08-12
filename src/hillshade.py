"""Small dependency-free hillshade implementation."""
import numpy as np


def hillshade(data: np.ndarray, valid: np.ndarray, azimuth: float = 315,
              altitude: float = 45) -> np.ndarray:
    """Return a 0--1 hillshade; invalid cells remain NaN."""
    filled = np.where(valid, data, np.nanmedian(data[valid]))
    dy, dx = np.gradient(filled)
    slope = np.pi / 2 - np.arctan(np.hypot(dx, dy))
    aspect = np.arctan2(-dx, dy)
    az = np.deg2rad(360 - azimuth + 90)
    alt = np.deg2rad(altitude)
    shade = np.sin(alt) * np.sin(slope) + np.cos(alt) * np.cos(slope) * np.cos(az - aspect)
    shade = (shade + 1) / 2
    return np.where(valid, shade, np.nan)
