"""NAC elevation DTM discovery."""
from pathlib import Path
from .models import ComparisonError

EXCLUDED = ("_SHADE", "_SLOPE", "_CLR", "_LEGEND")


def discover_nac_dtms(root: Path) -> list[Path]:
    """Recursively find only elevation NAC DTM TIFFs."""
    if not root.is_dir():
        raise ComparisonError(f"NAC directory does not exist: {root}")
    files = [p for p in root.rglob("*") if p.is_file()
             and p.suffix.lower() == ".tif"
             and p.name.upper().startswith("NAC_DTM_")
             and not any(token in p.name.upper() for token in EXCLUDED)]
    return sorted(files)


def find_nac(root: Path, identifier: str) -> Path:
    """Find one NAC DTM by case-insensitive identifier substring."""
    matches = [p for p in discover_nac_dtms(root) if identifier.upper() in p.stem.upper()]
    if not matches:
        raise ComparisonError(f"No NAC elevation DTM matches '{identifier}'")
    if len(matches) > 1:
        raise ComparisonError(f"Ambiguous NAC identifier '{identifier}': {matches}")
    return matches[0]
