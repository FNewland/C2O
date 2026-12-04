"""Paths shared by the thermnet tests (a uniquely named module, so that running several
tools' test folders in one pytest call does not mix up their conftest modules)."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
for p in (str(PKG / "src"), str(PKG.parent / "c2o_core" / "src")):
    if p not in sys.path:
        sys.path.insert(0, p)

from c2o_core import eosat1  # noqa: E402

REPO = eosat1.find_repo_root(HERE)
EXAMPLES = PKG / "examples" / "eosat1"
BENCH = PKG / "benchmarks"
S2 = None if REPO is None else REPO / "books" / "S2-spacecraft-thermal-control" / "analysis"
