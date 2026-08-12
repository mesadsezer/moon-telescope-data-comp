"""High-level resilient processing pipeline."""
import logging
from pathlib import Path
from .alignment import align
from .metrics import calculate
from .models import ComparisonError, Statistics
from .outputs import write_raster
from .visualization import save_figure

LOG = logging.getLogger(__name__)


def compare_one(global_dem: Path, nac_tif: Path, output_dir: Path,
                vertical_offset: str = "none", overwrite: bool = False) -> Statistics:
    """Align, measure, and write diagnostics for a single NAC DTM."""
    stem = nac_tif.stem
    targets = [output_dir / f"{stem}_aligned.tif", output_dir / f"{stem}_difference.tif",
               output_dir / f"{stem}_comparison.png"]
    if not overwrite and all(p.exists() for p in targets):
        return Statistics(nac_file=str(nac_tif), status="skipped", error="Outputs already exist")
    try:
        aligned = align(global_dem, nac_tif)
        stat, difference = calculate(str(nac_tif), aligned.global_data, aligned.nac_aligned,
                                     aligned.valid_mask, vertical_offset)
        write_raster(targets[0], aligned.nac_aligned, aligned.profile)
        write_raster(targets[1], difference, aligned.profile)
        save_figure(targets[2], aligned, difference, stem)
        LOG.info("Completed %s (%d valid pixels)", nac_tif.name, stat.valid_pixel_count)
        return stat
    except (ComparisonError, OSError, ValueError) as exc:
        LOG.exception("Failed %s", nac_tif)
        return Statistics(nac_file=str(nac_tif), status="failed", error=str(exc))
