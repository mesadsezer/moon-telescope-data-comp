"""Diagnostic plot generation."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from .alignment import Alignment
from .hillshade import hillshade


def save_figure(path: Path, aligned: Alignment, difference: np.ndarray, title: str) -> None:
    """Save a nine-panel comparison figure for an aligned result."""
    valid = aligned.valid_mask
    values = np.r_[aligned.global_data[valid], aligned.nac_aligned[valid]]
    lo, hi = np.percentile(values, [2, 98])
    dlim = max(abs(np.nanpercentile(difference[valid], 2)), abs(np.nanpercentile(difference[valid], 98)))
    dlim = dlim or 1.0
    gh = hillshade(aligned.global_data, valid)
    nh = hillshade(aligned.nac_aligned, valid)
    fig, axes = plt.subplots(3, 3, figsize=(18, 15), constrained_layout=True)
    panels = [(aligned.global_data, "Global Kaguya/LOLA crop", "terrain", lo, hi),
              (aligned.nac_native, "Original high-resolution NAC DTM", "terrain", lo, hi),
              (aligned.nac_aligned, "NAC resampled to global grid", "terrain", lo, hi),
              (gh, "Global hillshade", "gray", 0, 1), (nh, "NAC hillshade", "gray", 0, 1),
              (difference, "NAC − global difference", "RdBu_r", -dlim, dlim)]
    for ax, (array, label, cmap, vmin, vmax) in zip(axes.flat[:6], panels):
        image = ax.imshow(array, cmap=cmap, vmin=vmin, vmax=vmax)
        ax.set_title(label); ax.set_axis_off(); fig.colorbar(image, ax=ax, shrink=.75)
    axes.flat[6].imshow(aligned.global_data, cmap="terrain", vmin=lo, vmax=hi)
    axes.flat[6].imshow(nh, cmap="gray", alpha=.42)
    axes.flat[6].set_title("NAC hillshade overlay"); axes.flat[6].set_axis_off()
    row = aligned.global_data.shape[0] // 2
    axes.flat[7].plot(aligned.global_data[row], label="Global")
    axes.flat[7].plot(aligned.nac_aligned[row], label="NAC aligned")
    axes.flat[7].set(title="Central elevation profile", xlabel="Global-grid column", ylabel="Elevation")
    axes.flat[7].legend()
    axes.flat[8].hist(difference[valid], bins=80, color="slategray")
    axes.flat[8].set(title="Difference histogram", xlabel="NAC − global elevation", ylabel="Pixels")
    fig.suptitle(title)
    fig.savefig(path, dpi=220)
    plt.close(fig)
