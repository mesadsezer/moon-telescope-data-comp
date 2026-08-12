from pathlib import Path
from src.discovery import discover_nac_dtms


def test_discovery_filters_derivative_products(tmp_path: Path) -> None:
    for name in ("NAC_DTM_A.TIF", "NAC_DTM_A_SHADE.TIF", "NAC_DTM_B_slope.tif",
                 "OTHER.TIF", "NAC_DTM_C_CLR.TIF"):
        (tmp_path / name).touch()
    assert [p.name for p in discover_nac_dtms(tmp_path)] == ["NAC_DTM_A.TIF"]
