"""Shared test constants and helpers (a uniquely named module, so that several tools' test
suites can run in one pytest session without a clash on ``conftest``)."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
sys.path.insert(0, str(PKG / "src"))
sys.path.insert(0, str(PKG.parent / "c2o_core" / "src"))

from c2o_core import eosat1  # noqa: E402

REPO = eosat1.find_repo_root(HERE)
EXAMPLES = PKG / "examples" / "eosat1"
BENCH = PKG / "benchmarks"
S4 = None if REPO is None else REPO / "books" / "S4-attitude-determination-control"

# EOSAT-1 values as configured (aocs.yaml), used by the closed-form tests
I_CFG = np.array([[0.180, 0.002, -0.003], [0.002, 0.150, 0.001], [-0.003, 0.001, 0.060]])
R_513 = 6378137.0 + 513e3


def load_book_module(path: Path, name: str):
    """Import a book analysis script read-only (no bytecode written into books/)."""
    import importlib.util
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        sys.path.insert(0, str(path.parent))
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.path.remove(str(path.parent))
        sys.dont_write_bytecode = False
