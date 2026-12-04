"""Paths and helpers shared by the review_pack tests.

Kept out of conftest.py so no test writes ``from conftest import ...``: every C2O tool has a
tests/conftest.py, and in one pytest run only the first of them can be imported as ``conftest``.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
TOOLS = PKG.parent
for p in (PKG / "src", TOOLS / "c2o_core" / "src", TOOLS / "se_trace" / "src"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from c2o_core import eosat1  # noqa: E402

REPO = eosat1.find_repo_root(HERE)
EXAMPLES = PKG / "examples" / "eosat1"
BENCH = PKG / "benchmarks"
D2 = REPO / "books" / "D2-space-systems-engineering" if REPO else None
SE_EXAMPLES = TOOLS / "se_trace" / "examples" / "eosat1"


def book_json(name: str) -> dict:
    """A results file the D2 scripts committed (read only). ch09, ch10 and ch11 write a temporary
    file into books/ when they run, so the tests read their committed results instead."""
    if D2 is None:
        pytest.skip("books/D2 not found")
    return json.loads((D2 / "analysis" / name).read_text(encoding="utf-8"))


def run_baseline(tmp_path: Path) -> dict:
    """Run D2's 00_baseline_check.py as a separate process; its JSON goes to tmp_path only."""
    if D2 is None:
        pytest.skip("books/D2 not found")
    out = tmp_path / "baseline.json"
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([sys.executable, str(D2 / "analysis" / "00_baseline_check.py"), "--json", str(out)],
                       capture_output=True, text=True, env=env, cwd=str(tmp_path), timeout=600)
    assert p.returncode == 0, p.stderr[-2000:]
    return json.loads(out.read_text(encoding="utf-8"))
