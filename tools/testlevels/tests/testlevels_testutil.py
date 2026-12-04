"""Paths shared by the testlevels tests.

Kept out of conftest.py so no test writes ``from conftest import ...``: every C2O tool has a
tests/conftest.py, and in one pytest run only the first of them can be imported as ``conftest``.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
EXAMPLES = PKG / "examples" / "eosat1"
BENCH = PKG / "benchmarks"
