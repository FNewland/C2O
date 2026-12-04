"""Paths and helpers shared by the orbenv tests.

Kept out of conftest.py so no test writes ``from conftest import ...``: every C2O tool has a
tests/conftest.py, and in one pytest run only the first of them can be imported as ``conftest``.
"""
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
EXAMPLES = PKG / "examples" / "eosat1"
BENCH = PKG / "benchmarks"
TRACK_FILE = EXAMPLES / "eosat1_msis_track.csv"


def d3_analysis(repo: Path) -> Path:
    return repo / "books" / "D3-space-environment" / "analysis"


def book_json(repo: Path, name: str) -> dict:
    return json.loads((d3_analysis(repo) / name).read_text(encoding="utf-8"))


def load_book_module(path: Path, name: str):
    """Import a book analysis script read-only (no bytecode written into the book folder)."""
    old = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(path.parent))
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.path.remove(str(path.parent))
        sys.dont_write_bytecode = old
