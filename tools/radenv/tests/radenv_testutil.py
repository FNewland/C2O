"""Paths and helpers shared by the radenv tests.

Kept out of conftest.py so no test writes ``from conftest import ...``: every C2O tool has a
tests/conftest.py, and in one pytest run only the first of them can be imported as ``conftest``.
"""
import importlib.util
import json
import sys
from functools import lru_cache
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
EXAMPLES = PKG / "examples" / "eosat1"
BENCH = PKG / "benchmarks"


def book_json(d3: Path, name: str) -> dict:
    return json.loads((d3 / name).read_text(encoding="utf-8"))


def load_book_module(path: Path, name: str):
    """Import a books/ analysis script read-only (no bytecode written into the book)."""
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        sys.path.insert(0, str(path.parent))
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.path.remove(str(path.parent))
        sys.dont_write_bytecode = False


def irbem_or_skip():
    from c2o_radenv import irbem
    if not irbem.available():
        pytest.skip("IRBEM (SpacePy) not installed: optional irbem extra")
    return irbem


@lru_cache(maxsize=None)
def case(name: str):
    from c2o_radenv.cases import run_case
    return run_case(EXAMPLES / name)
