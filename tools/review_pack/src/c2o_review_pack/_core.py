"""Locate the shared core ``c2o_core`` and tool T1 ``c2o_se_trace``.

When they are pip-installed they are imported normally. In a C2O checkout where they are not,
``tools/c2o_core/src`` and ``tools/se_trace/src`` are put on ``sys.path`` so that a volume's
``analysis/`` script can import this tool straight from the tree.
"""
from __future__ import annotations

import sys
from pathlib import Path

_TOOLS = Path(__file__).resolve().parents[3]

for _name, _sub in (("c2o_core", "c2o_core"), ("c2o_se_trace", "se_trace")):
    try:  # pragma: no cover - depends on the environment
        __import__(_name)
    except ImportError:  # pragma: no cover
        _src = _TOOLS / _sub / "src"
        if _src.is_dir():
            sys.path.insert(0, str(_src))
        __import__(_name)

from c2o_core import bench, casefile, i18n, numbers, units  # noqa: E402,F401

i18n.register(Path(__file__).resolve().parent / "i18n")

__all__ = ["bench", "casefile", "i18n", "numbers", "units"]
