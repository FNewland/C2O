"""Benchmark entry points for ``c2o-mfg validate`` (``c2o_core.bench`` calls them
with the inputs of a ``benchmarks/*.yaml`` file)."""
from __future__ import annotations

from pathlib import Path

from .cases import run_case

ROOT = Path(__file__).resolve().parents[2]          # tools/mfg


def case_value(case: str, key: str) -> float:
    """Run a case file (path relative to tools/mfg) and return ``data[key]`` (dotted path)."""
    res = run_case(ROOT / case)
    v = res.data
    for k in key.split("."):
        v = v[k]
    return float(v)
