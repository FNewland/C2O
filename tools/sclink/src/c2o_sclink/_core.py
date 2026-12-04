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

from c2o_core import bench, casefile, i18n, numbers, units  # noqa: E402,F401
from c2o_core.constants import C_LIGHT, K_BOLTZMANN, MU_EARTH, OMEGA_EARTH, R_EARTH_EQ, F_EARTH  # noqa: E402,F401

__all__ = ["bench", "casefile", "i18n", "numbers", "units", "c2o_core", "C_LIGHT", "K_BOLTZMANN",
           "MU_EARTH", "OMEGA_EARTH", "R_EARTH_EQ", "F_EARTH"]
