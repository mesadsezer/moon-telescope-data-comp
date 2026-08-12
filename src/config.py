"""Paths and run-time configuration."""
from dataclasses import dataclass
from pathlib import Path

DEFAULT_GLOBAL_NAME = "Lunar_LRO_LOLAKaguya_DEMmerge_60N60S_512ppd.tif"


@dataclass(frozen=True)
class Settings:
    """Configuration for one comparison run."""
    global_dem: Path
    nac_root: Path
    output_dir: Path
    vertical_offset: str = "none"
    overwrite: bool = False


def project_paths(root: Path) -> tuple[Path, Path, Path]:
    """Return default global DEM, NAC root, and output paths."""
    return (root / "data" / "global" / DEFAULT_GLOBAL_NAME,
            root / "data" / "nac", root / "output")
