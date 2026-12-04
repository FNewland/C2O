"""Paths and helpers shared by the pcb tests.

Kept out of conftest.py so no test writes ``from conftest import ...``: every C2O tool has a
tests/conftest.py, and in one pytest run only the first of them can be imported as ``conftest``.
"""
import shutil
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
EXAMPLES = PKG / "examples" / "eosat1"
BENCH = PKG / "benchmarks"
REPO = PKG.parents[1]
MM = 1e-3
MIL = 25.4e-6


def needs_kicad_cli():
    return pytest.mark.skipif(shutil.which("kicad-cli") is None, reason="kicad-cli (KiCad >= 7) not installed")


def has_skidl() -> bool:
    try:
        import importlib.util
        return importlib.util.find_spec("skidl") is not None
    except Exception:
        return False
