"""Paths and helpers shared by the fpga_flow tests.

Kept out of conftest.py so no test writes ``from conftest import ...``: every C2O tool has a
tests/conftest.py, and in one pytest run only the first of them can be imported as ``conftest``.
"""
from __future__ import annotations

import json
import os
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
EXAMPLES = PKG / "examples" / "eosat1"
BENCH = PKG / "benchmarks"
REPO = PKG.parents[1]
S6 = REPO / "books" / "S6-onboard-computers-fpgas"
S6A = S6 / "analysis"
FLOW_EXAMPLES = ("eosat1_flow_ch12.yaml", "eosat1_verify_ch12.yaml", "eosat1_tmr_overhead_ch11.yaml")


def needs(*programs: str):
    """Skip marker: every named program (toolchain logical name) must be installed."""
    from c2o_fpga_flow import toolchain
    missing = [p for p in programs if toolchain.find(p) is None]
    return pytest.mark.skipif(bool(missing), reason=f"not installed: {', '.join(missing)}")


def needs_s6():
    return pytest.mark.skipif(not S6A.is_dir(), reason="books/S6 analysis folder not in this checkout")


def s6_json(name: str) -> dict:
    p = S6A / name
    if not p.is_file():
        pytest.skip(f"{name} not found")
    return json.loads(p.read_text(encoding="utf-8"))


def s6_value(name: str, key: str) -> float:
    d = s6_json(name)
    d = d.get("results", d)
    v = d[key]
    return v["value"] if isinstance(v, dict) else v


@lru_cache(maxsize=None)
def flow_results(tmp_root: str) -> dict:
    """Run the three EOSAT-1 flow examples once per session, two at a time by default
    (each waits mostly on the external programs); C2O_FPGA_FLOW_WORKERS=1 runs them in turn."""
    from c2o_fpga_flow.cases import run_case

    def one(name):
        return name, run_case(EXAMPLES / name, workdir=Path(tmp_root) / name.replace(".yaml", ""))

    workers = int(os.environ.get("C2O_FPGA_FLOW_WORKERS", "2"))
    if workers <= 1:
        return dict(one(n) for n in FLOW_EXAMPLES)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        return dict(ex.map(one, FLOW_EXAMPLES))
