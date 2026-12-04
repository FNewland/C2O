"""Paths and helpers shared by the launch_if tests.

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
V2 = "books/V2-launch-interfaces-procurement"


def book_json(repo: Path, name: str) -> dict:
    """A V2 analysis result file, read only."""
    return json.loads((repo / V2 / "analysis" / name).read_text(encoding="utf-8"))


def book_value(repo: Path, name: str, key: str):
    return book_json(repo, name)[key]["value"]


def load_book_module(path: Path, name: str):
    """Import a book script read-only (no bytecode written into the book folder)."""
    old = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        sys.path.insert(0, str(path.parent))
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.path.remove(str(path.parent))
        sys.dont_write_bytecode = old
