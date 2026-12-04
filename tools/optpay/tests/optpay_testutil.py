"""Paths and helpers shared by the optpay tests.

Kept out of conftest.py so no test writes ``from conftest import ...``: every C2O tool has a
tests/conftest.py, and in one pytest run only the first of them can be imported as ``conftest``.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
EXAMPLES = PKG / "examples" / "eosat1"
BENCH = PKG / "benchmarks"
P1 = Path("books") / "P1-optical-payloads"


def book_json(repo: Path, name: str) -> dict:
    """An output file of a P1 analysis script, read as data (the scripts are not run)."""
    return json.loads((repo / P1 / "analysis" / name).read_text(encoding="utf-8"))
