"""Paths and helpers shared by the mfg tests.

Kept out of conftest.py so no test writes ``from conftest import ...``: every C2O tool has a
tests/conftest.py, and in one pytest run only the first of them can be imported as ``conftest``.
"""
import shutil
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
EXAMPLES = PKG / "examples" / "eosat1"
BENCH = PKG / "benchmarks"


def copy_examples(tmp: Path) -> Path:
    """Copy the EOSAT-1 examples to a temporary folder so a test can edit them."""
    dst = tmp / "eosat1"
    shutil.copytree(EXAMPLES, dst)
    return dst


def edit_yaml(path: Path, fn) -> None:
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    fn(doc)
    path.write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True), encoding="utf-8")
