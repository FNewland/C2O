"""Paths and shared inputs of the c2o_struct tests (imported by the tests and by conftest.py).

Kept out of conftest.py so that the tests never write ``from conftest import ...``: several
C2O tool test suites have a conftest.py, and a shared module name would clash when pytest
collects them in one run.
"""
import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
for _p in (str(PKG.parent / "c2o_core" / "src"), str(PKG / "src")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from c2o_core import eosat1  # noqa: E402

REPO = eosat1.find_repo_root(HERE)
EXAMPLES = PKG / "examples" / "eosat1"
BENCH = PKG / "benchmarks"
S1 = REPO / "books" / "S1-spacecraft-structures" if REPO else None

SPX = [(20, 0.01), (50, 0.015), (700, 0.015), (800, 0.03), (925, 0.03), (2000, 0.00644)]
WM = [(20, 0.010047545726038321), (80, 0.04), (500, 0.04), (2000, 0.010047545726038321)]


# Fixtures: test modules import them by name (no conftest.py, so this suite never shadows
# the conftest module of another tool when pytest collects several suites in one run).
@pytest.fixture(scope="session")
def repo():
    if REPO is None:
        pytest.skip("C2O checkout with sim/configs/eosat1 not found")
    return REPO


@pytest.fixture(scope="session")
def book_out():
    """Read-only access to the S1 analysis outputs (analysis/out/*.json)."""
    def load(name: str) -> dict:
        if S1 is None:
            pytest.skip("books/S1 not found")
        p = S1 / "analysis" / "out" / f"{name}.json"
        if not p.is_file():
            pytest.skip(f"{p} not present (run the S1 analysis scripts)")
        return json.loads(p.read_text(encoding="utf-8"))
    return load


@pytest.fixture(scope="session")
def examples():
    from c2o_struct.cases import run_case
    cache = {}

    def get(name: str):
        if name not in cache:
            cache[name] = run_case(EXAMPLES / name)
        return cache[name]
    return get
