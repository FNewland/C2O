"""Paths and helpers shared by the se_trace tests.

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
sys.path.insert(0, str(PKG / "src"))
sys.path.insert(0, str(PKG.parent / "c2o_core" / "src"))

from c2o_core import eosat1  # noqa: E402

REPO = eosat1.find_repo_root(HERE)
EXAMPLES = PKG / "examples" / "eosat1"
BENCH = PKG / "benchmarks"
D2 = REPO / "books" / "D2-space-systems-engineering" if REPO else None


def run_book_script(name: str, args: list[str], tmp_path: Path) -> dict:
    """Run a D2 analysis script as a separate process, writing its JSON to tmp_path only.

    Bytecode writing is off so nothing is written into books/ (the script reads only).
    """
    if D2 is None:
        pytest.skip("books/D2 not found")
    out = tmp_path / f"{Path(name).stem}.json"
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([sys.executable, str(D2 / "analysis" / name), *args, "--json", str(out)],
                       capture_output=True, text=True, env=env, cwd=str(tmp_path), timeout=600)
    assert p.returncode == 0, p.stderr[-2000:]
    return json.loads(out.read_text(encoding="utf-8"))


def book_json(name: str) -> dict:
    """A results file the D2 scripts committed (read only)."""
    if D2 is None:
        pytest.skip("books/D2 not found")
    return json.loads((D2 / "analysis" / name).read_text(encoding="utf-8"))
