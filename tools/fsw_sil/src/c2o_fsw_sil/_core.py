"""Locate the shared core package ``c2o_core`` (and, optionally, ``c2o_ait_kit``).

When ``c2o-core`` is pip-installed it is imported normally. In a C2O checkout
where it is not installed, ``tools/c2o_core/src`` is put on ``sys.path`` so that
a volume's ``analysis/`` script can import this tool straight from the tree.
``c2o_ait_kit`` (tool T16, MIT) parses the operations cards; it is optional and
found the same way. Nothing from ``sim/`` is ever imported (TOOL_MAP principle 8).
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

from c2o_core import bench, casefile, eosat1, i18n, numbers, units  # noqa: E402,F401


def ait_kit():
    """Return the ``c2o_ait_kit`` package (card and criteria parsers) or ``None``."""
    try:
        import c2o_ait_kit  # noqa: F401
    except ImportError:
        src = _TOOLS / "ait_kit" / "src"
        if not src.is_dir():
            return None
        sys.path.insert(0, str(src))
        try:
            import c2o_ait_kit  # noqa: F401
        except ImportError:  # pragma: no cover
            return None
    import c2o_ait_kit
    return c2o_ait_kit


__all__ = ["bench", "casefile", "eosat1", "i18n", "numbers", "units", "c2o_core", "ait_kit"]
