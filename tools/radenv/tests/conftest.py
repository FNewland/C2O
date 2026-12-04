import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
sys.path.insert(0, str(PKG / "src"))
sys.path.insert(0, str(PKG.parent / "c2o_core" / "src"))
sys.path.insert(0, str(HERE))   # radenv_testutil

from c2o_core import eosat1  # noqa: E402

REPO = eosat1.find_repo_root(HERE)


@pytest.fixture(scope="session")
def repo():
    if REPO is None:
        pytest.skip("C2O checkout with sim/configs/eosat1 not found")
    return REPO


@pytest.fixture(scope="session")
def d3(repo):
    p = repo / "books" / "D3-space-environment" / "analysis"
    if not p.is_dir():
        pytest.skip("books/D3-space-environment not present")
    return p
