"""Paths and helpers shared by the sclink tests.

Kept out of conftest.py so no test writes ``from conftest import ...``: every C2O tool has a
tests/conftest.py, and in one pytest run only the first of them can be imported as ``conftest``.
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
EXAMPLES = PKG / "examples" / "eosat1"
BENCH = PKG / "benchmarks"
sys.path.insert(0, str(PKG / "src"))
sys.path.insert(0, str(PKG.parent / "c2o_core" / "src"))

from c2o_core import eosat1  # noqa: E402

REPO = eosat1.find_repo_root(HERE)
S8 = None if REPO is None else REPO / "books" / "S8-spacecraft-communications"


def load_book_module(path: Path, name: str):
    """Import a book analysis script read-only (bytecode writing off, its folder on sys.path
    only while it loads)."""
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
