"""Paths and helpers shared by the harness tests (imported by name; never `from conftest import`)."""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
sys.path.insert(0, str(PKG / "src"))
sys.path.insert(0, str(PKG.parent / "c2o_core" / "src"))

from c2o_core import eosat1  # noqa: E402

REPO = eosat1.find_repo_root(HERE)
EXAMPLES = PKG / "examples" / "eosat1"
BENCH = PKG / "benchmarks"

# NIST Handbook 100 (1966) Table 11 / Table 12, read on 2026-12-04: ASTM B258 diameters (mm),
# ohm/km at 20 C and kg/km. Used as independent data, not through the package.
NIST = {20: (0.813, 33.2, 4.61), 22: (0.643, 53.2, 2.88), 24: (0.511, 84.2, 1.82),
        26: (0.404, 135.0, 1.14), 28: (0.320, 214.0, 0.715)}


def load_book_module(path: Path, name: str):
    """Import a book analysis script read-only (no bytecode written into books/)."""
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


def coord_neighbours(coords: dict, p: int, pitch: float = 1.0) -> set:
    """Contacts within 1.2 pitch of contact p, from coordinates only (second route to the
    index arithmetic of connectors.neighbours)."""
    x0, y0 = coords[p]
    return {q for q, (x, y) in coords.items() if q != p and ((x - x0) ** 2 + (y - y0) ** 2) ** 0.5 <= 1.2 * pitch}
