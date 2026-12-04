"""Paths and book data shared by the fe_bridge tests.

Kept out of conftest.py so no test writes ``from conftest import ...``: every C2O tool has a
tests/conftest.py, and in one pytest run only the first of them can be imported as ``conftest``.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
EXAMPLES = PKG / "examples" / "eosat1"
BENCH = PKG / "benchmarks"
S1 = PKG.parents[1] / "books" / "S1-spacecraft-structures"
S1_OUT = S1 / "analysis" / "out"


def book_json(name: str) -> dict | None:
    """A cached S1 analysis output (analysis/out/<name>.json), read only; None when absent."""
    p = S1_OUT / f"{name}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None

