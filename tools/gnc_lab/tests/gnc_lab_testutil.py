"""Paths and helpers shared by the gnc_lab tests (imported by name, never through conftest)."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
for p in (PKG / "src", PKG.parent / "c2o_core" / "src", PKG.parent / "adcsbud" / "src"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from c2o_core import eosat1  # noqa: E402

REPO = eosat1.find_repo_root(HERE)
EXAMPLES = PKG / "examples" / "eosat1"
BENCH = PKG / "benchmarks"
S4 = None if REPO is None else REPO / "books" / "S4-attitude-determination-control"
I_CFG = [[0.180, 0.002, -0.003], [0.002, 0.150, 0.001], [-0.003, 0.001, 0.060]]
