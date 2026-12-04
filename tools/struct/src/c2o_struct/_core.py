"""Locate the shared core package ``c2o_core``.

When ``c2o-core`` is pip-installed it is imported normally. In a C2O checkout
where it is not installed, ``tools/c2o_core/src`` is put on ``sys.path`` so that
a volume's ``analysis/`` script can import this tool straight from the tree.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

try:  # pragma: no cover - depends on the environment
    import c2o_core  # noqa: F401
except ImportError:  # pragma: no cover
    _src = Path(__file__).resolve().parents[3] / "c2o_core" / "src"
    if _src.is_dir():
        sys.path.insert(0, str(_src))
    import c2o_core  # noqa: F401

from c2o_core import bench, casefile, i18n, margins, numbers, units  # noqa: E402,F401
from c2o_core.units import g0  # noqa: E402,F401

__all__ = ["bench", "casefile", "i18n", "margins", "numbers", "units", "g0", "c2o_core"]

# Units c2o_core.units does not know yet (reported in README "What c2o_core should gain").
# Parsed here at the boundary, then passed on as SI floats.
_LOCAL_UNITS = {"GPa": ("pressure", 1e9), "kN": ("force", 1e3), "N/m": ("stiffness", 1.0),
                "kN/mm": ("stiffness", 1e6), "N/mm": ("stiffness", 1e3),
                "N*m2": ("flexural_rigidity", 1.0), "N m2": ("flexural_rigidity", 1.0),
                "kg/m": ("linear_density", 1.0), "kg/m2": ("areal_density", 1.0),
                "mm4": ("second_moment", 1e-12), "m4": ("second_moment", 1.0),
                "1/K": ("expansion", 1.0)}


_RE = re.compile(r"^\s*([+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)\s*(.*?)\s*$")


def parse(value, dim: str) -> float:
    """``c2o_core.units.parse`` plus the local units above. Bare numbers are refused
    for dimensions other than ``dimensionless``."""
    if isinstance(value, str):
        m = _RE.match(value)
        if m and m.group(2) in _LOCAL_UNITS:
            d, k = _LOCAL_UNITS[m.group(2)]
            if d != dim:
                raise units.UnitError(f"{value!r}: {m.group(2)} is {d}, expected {dim}")
            return float(m.group(1)) * k
        return units.parse(value, dim)
    if dim == "dimensionless" and isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value)
    raise units.UnitError(f"{value!r}: give a unit ({dim})")
