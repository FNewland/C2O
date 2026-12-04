"""Paths and helpers shared by the powerbal tests (a unique module name, so that running
several tools' test folders in one pytest call cannot pick up another tool's conftest)."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
for p in (PKG / "src", PKG.parent / "c2o_core" / "src"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from c2o_core import eosat1  # noqa: E402

REPO = eosat1.find_repo_root(HERE)
EXAMPLES = PKG / "examples"
BENCH = PKG / "benchmarks"
S3_OUT = (REPO / "books" / "S3-spacecraft-power-systems" / "analysis" / "out") if REPO else None


def val(d, key):
    v = d[key]
    return v["value"] if isinstance(v, dict) else v
