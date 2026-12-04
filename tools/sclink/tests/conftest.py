import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
sys.path.insert(0, str(PKG / "src"))
sys.path.insert(0, str(PKG.parent / "c2o_core" / "src"))
sys.path.insert(0, str(HERE))   # sclink_testutil

from sclink_testutil import REPO  # noqa: E402


@pytest.fixture(scope="session")
def repo():
    if REPO is None:
        pytest.skip("C2O checkout with sim/configs/eosat1 not found")
    return REPO


@pytest.fixture(scope="session")
def cfg(repo):
    from c2o_sclink import eosat1io
    return eosat1io.load()


@pytest.fixture(scope="session")
def s8(repo):
    """Load an S8 analysis script read-only (no bytecode written into the book folder)."""
    d = repo / "books" / "S8-spacecraft-communications" / "analysis"
    if not d.is_dir():
        pytest.skip("books/S8 analysis scripts not found")
    from sclink_testutil import load_book_module
    return lambda name: load_book_module(d / f"{name}.py", f"_s8_{name}")
