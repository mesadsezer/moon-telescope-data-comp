"""Backward-compatible launcher for the CRS-aware comparison CLI.

Use ``python main.py --help`` for the supported commands.
"""
from main import main


if __name__ == "__main__":
    raise SystemExit(main())
