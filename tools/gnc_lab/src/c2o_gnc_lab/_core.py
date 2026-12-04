"""Locate the shared core package ``c2o_core`` and the ADCS budget tool ``c2o_adcsbud``.

When they are pip-installed they are imported normally. In a C2O checkout where they are
not installed, ``tools/c2o_core/src`` and ``tools/adcsbud/src`` are put on ``sys.path`` so
that a volume's ``analysis/`` script can import this tool straight from the tree.
"""
from __future__ import annotations

import sys
from pathlib import Path

_TOOLS = Path(__file__).resolve().parents[3]

try:  # pragma: no cover - depends on the environment
    import c2o_core  # noqa: F401
except ImportError:  # pragma: no cover
    _src = _TOOLS / "c2o_core" / "src"
    if _src.is_dir():
        sys.path.insert(0, str(_src))
    import c2o_core  # noqa: F401

try:  # pragma: no cover
    import c2o_adcsbud  # noqa: F401
except ImportError:  # pragma: no cover
    _src = _TOOLS / "adcsbud" / "src"
    if _src.is_dir():
        sys.path.insert(0, str(_src))
    import c2o_adcsbud  # noqa: F401

from c2o_core import bench, casefile, constants, i18n, numbers, orbit, units  # noqa: E402,F401

__all__ = ["bench", "casefile", "constants", "i18n", "numbers", "orbit", "units", "c2o_core",
           "c2o_adcsbud"]
