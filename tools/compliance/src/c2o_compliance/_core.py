"""Locate the shared core package ``c2o_core``.

When ``c2o-core`` is pip-installed it is imported normally. In a C2O checkout
where it is not installed, ``tools/c2o_core/src`` is put on ``sys.path`` so that
a volume's ``analysis/`` script can import this tool straight from the tree.
"""
from __future__ import annotations

import sys
from pathlib import Path

try:  # pragma: no cover - depends on the environment
    import c2o_core  # noqa: F401
except ImportError:  # pragma: no cover
    _src = Path(__file__).resolve().parents[3] / "c2o_core" / "src"
    if _src.is_dir():
        sys.path.insert(0, str(_src))
    import c2o_core  # noqa: F401

from c2o_core import bench, casefile, constants, i18n, numbers, result, units  # noqa: E402,F401
from c2o_core.data import Manifest  # noqa: E402

DATA_DIR = Path(__file__).resolve().parent / "data"
I18N_DIR = Path(__file__).resolve().parent / "i18n"
i18n.register(I18N_DIR)

MU = float(constants.MU_EARTH)        # m^3/s^2, 398600.4418 km^3/s^2 (= prop.yaml)
RE = float(constants.R_EARTH_EQ)      # m, WGS-84 equatorial radius (altitudes above it, as prop.yaml)
YEAR = 365.25 * 86400.0               # s, Julian year (c2o_core.units "yr")
G0 = float(units.g0)


def manifest() -> Manifest:
    """The tool's own ``data/MANIFEST.yaml`` (every read checks the SHA-256)."""
    return Manifest(DATA_DIR)


__all__ = ["bench", "casefile", "constants", "i18n", "numbers", "result", "units", "Manifest",
           "manifest", "DATA_DIR", "MU", "RE", "YEAR", "G0", "c2o_core"]
