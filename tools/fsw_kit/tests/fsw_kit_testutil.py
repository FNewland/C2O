"""Paths and helpers shared by the fsw_kit tests.

Kept out of conftest.py so no test writes ``from conftest import ...``: every C2O tool has a
tests/conftest.py, and in one pytest run only the first of them can be imported as ``conftest``.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
EXAMPLES = PKG / "examples" / "eosat1"
BENCH = PKG / "benchmarks"


def _repo():
    for d in [HERE, *HERE.parents]:
        if (d / "sim" / "configs" / "eosat1").is_dir():
            return d
    return None


REPO = _repo()
S7 = REPO / "books" / "S7-flight-software" if REPO else None


def s7_json(name: str) -> dict:
    """An S7 analysis output (read as data; the scripts are not run because they write into books/)."""
    return json.loads((S7 / "analysis" / name).read_text(encoding="utf-8"))
