"""CLI entry point for MoonDEMComparison."""
import argparse
import logging
from pathlib import Path
from tqdm import tqdm
from src.config import project_paths
from src.discovery import discover_nac_dtms, find_nac
from src.models import ComparisonError
from src.outputs import write_statistics
from src.pipeline import compare_one
from src.raster_reader import metadata

ROOT = Path(__file__).resolve().parent


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="CRS-aware, windowed lunar DEM comparison")
    subs = p.add_subparsers(dest="command", required=True)
    inspect = subs.add_parser("inspect", help="Print raster metadata; writes nothing")
    inspect.add_argument("--global-dem", type=Path)
    inspect.add_argument("--nac-tif", type=Path)
    for name in ("compare", "compare-all"):
        command = subs.add_parser(name)
        command.add_argument("--global-dem", type=Path)
        command.add_argument("--nac-tif", type=Path, help="Explicit NAC TIFF (compare only)")
        command.add_argument("--nac", help="NAC identifier (compare only)")
        command.add_argument("--nac-root", type=Path)
        command.add_argument("--output-dir", type=Path)
        command.add_argument("--vertical-offset", choices=("none", "median"), default="none")
        command.add_argument("--overwrite", action="store_true")
    return p


def main() -> int:
    args = parser().parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    default_global, default_nac, default_out = project_paths(ROOT)
    global_dem = getattr(args, "global_dem", None) or default_global
    if args.command == "inspect":
        paths = [p for p in (global_dem, args.nac_tif) if p]
        if not paths: paths = [global_dem]
        for path in paths:
            if not path.is_file(): print(f"MISSING: {path}"); continue
            print(metadata(path))
        return 0
    if not global_dem.is_file():
        raise SystemExit(f"Global DEM does not exist: {global_dem}")
    nac_root, output = args.nac_root or default_nac, args.output_dir or default_out
    if args.command == "compare":
        try: nac_files = [args.nac_tif or find_nac(nac_root, args.nac)] if (args.nac_tif or args.nac) else []
        except ComparisonError as exc: raise SystemExit(str(exc))
        if not nac_files: raise SystemExit("compare requires --nac or --nac-tif")
    else:
        nac_files = discover_nac_dtms(nac_root)
        if not nac_files: raise SystemExit(f"No NAC elevation TIFFs found beneath {nac_root}")
    output.mkdir(parents=True, exist_ok=True)
    rows = [compare_one(global_dem, f, output, args.vertical_offset, args.overwrite)
            for f in tqdm(nac_files, desc="Comparing NAC DTMs")]
    write_statistics(output / "statistics.csv", rows)
    return 0 if all(r.status != "failed" for r in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
