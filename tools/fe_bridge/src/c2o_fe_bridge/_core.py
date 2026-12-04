"""Locate the shared core ``c2o_core`` and the hand-analysis tool ``c2o_struct`` (T3).

When they are pip-installed they are imported normally. In a C2O checkout where they are
not installed, ``tools/c2o_core/src`` and ``tools/struct/src`` are put on ``sys.path`` so a
volume's ``analysis/`` script can import this tool straight from the tree.

``parse`` adds the few units ``c2o_core.units`` does not know yet (GPa, N m2, kg/m2, N/m);
they are listed in the README under "What c2o_core should gain".
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

_TOOLS = Path(__file__).resolve().parents[3]
for _pkg, _dir in (("c2o_core", "c2o_core"), ("c2o_struct", "struct")):
    try:  # pragma: no cover - depends on the environment
        __import__(_pkg)
    except ImportError:  # pragma: no cover
        _src = _TOOLS / _dir / "src"
        if _src.is_dir():
            sys.path.insert(0, str(_src))

import c2o_core  # noqa: E402,F401
from c2o_core import bench, casefile, external, i18n, margins, numbers, units  # noqa: E402,F401
from c2o_core.units import g0  # noqa: E402,F401

__all__ = ["bench", "casefile", "external", "i18n", "margins", "numbers", "units", "g0", "parse"]

_LOCAL_UNITS = {"GPa": ("pressure", 1e9), "N/m": ("stiffness", 1.0), "kN/m": ("stiffness", 1e3),
                "N m2": ("flexural_rigidity", 1.0), "N*m2": ("flexural_rigidity", 1.0),
                "N m": ("flexural_rigidity_per_width", 1.0),
                "kg/m2": ("areal_density", 1.0), "kg/m": ("linear_density", 1.0)}
_RE = re.compile(r"^\s*([+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)\s*(.*?)\s*$")


def parse(value, dim: str) -> float:
    """``c2o_core.units.parse`` plus the local units above. A bare number is refused for any
    dimension other than ``dimensionless`` (principle 5)."""
    if isinstance(value, bool):
        raise units.UnitError(f"{value!r}: not a quantity")
    if isinstance(value, str):
        m = _RE.match(value)
        if m and m.group(2) in _LOCAL_UNITS:
            d, k = _LOCAL_UNITS[m.group(2)]
            if d != dim:
                raise units.UnitError(f"{value!r}: {m.group(2)} is {d}, expected {dim}")
            return float(m.group(1)) * k
        return units.parse(value, dim)
    if dim == "dimensionless" and isinstance(value, (int, float)):
        return float(value)
    raise units.UnitError(f"{value!r}: give a unit ({dim})")
