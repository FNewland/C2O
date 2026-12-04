"""Paths and reference data shared by the mmod tests.

Kept out of conftest.py so no test writes ``from conftest import ...``: every C2O tool has a
tests/conftest.py, and in one pytest run only the first of them can be imported as ``conftest``.
"""
import importlib.util
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
EXAMPLES = PKG / "examples" / "eosat1"
BENCH = PKG / "benchmarks"
DATA = HERE / "data"

# books/D3 Ch. 15 inputs
H_D3 = 505.8e3
I_D3 = math.radians(97.39)
YEAR_D3 = 2027.0
S_D3 = 139.31898734177216

# ECSS-E-ST-10-04C Annex J Table J-5: mass (g), diameter (cm, 2.5 g/cm3), N_met (m^-2 yr^-1)
# https://www.spenvis.oma.be/ecss/e_st_10_04c/ecss_21_05_05.htm (read 2026-12-04)
TABLE_J5 = [
    (1e-12, 9.14e-5, 1.09e3), (5e-12, 1.56e-4, 6.11e2), (1e-11, 1.97e-4, 4.71e2), (5e-11, 3.37e-4, 2.57e2),
    (1e-10, 4.24e-4, 2.02e2), (5e-10, 7.26e-4, 1.20e2), (1e-9, 9.14e-4, 9.51e1), (5e-9, 1.56e-3, 5.15e1),
    (1e-8, 1.97e-3, 3.74e1), (5e-8, 3.37e-3, 1.51e1), (1e-7, 4.24e-3, 9.54e0), (5e-7, 7.26e-3, 2.75e0),
    (1e-6, 9.14e-3, 1.49e0), (5e-6, 1.56e-2, 3.07e-1), (1e-5, 1.97e-2, 1.47e-1), (5e-5, 3.37e-2, 2.36e-2),
    (1e-4, 4.24e-2, 1.04e-2), (5e-4, 7.26e-2, 1.43e-3), (1e-3, 9.14e-2, 5.97e-4), (5e-3, 1.56e-1, 7.57e-5),
    (1e-2, 1.97e-1, 3.07e-5), (5e-2, 3.37e-1, 3.72e-6), (1e-1, 4.24e-1, 1.49e-6), (5e-1, 7.26e-1, 1.77e-7),
    (1e0, 9.14e-1, 7.02e-8), (5e0, 1.56e0, 8.22e-9), (1e1, 1.97e0, 3.26e-9), (5e1, 3.37e0, 3.79e-10),
    (1e2, 4.24e0, 1.50e-10), (5e2, 7.26e0, 1.74e-11),
]


def load_book_module(path: Path, name: str):
    """Import a book analysis script read-only (no __pycache__ written into the book)."""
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


def d3_env(**kw):
    from c2o_mmod.risk import Environment
    base = dict(alt_m=H_D3, i_rad=I_D3, year=YEAR_D3, s_sfu=S_D3, shielding_method="grid",
                meteoroid_angle="separable")
    base.update(kw)
    return Environment(**base)


def write_synthetic_bfly(path: Path, table_fn, thresholds_m=(1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1.0),
                         half_width_deg: float = 90.0) -> Path:
    """A BFLY_SC.OUT-layout file (ORDEM 3.1 user guide Fig. 3-3) with the stream-normal flux of
    ``table_fn(d)`` spread uniformly over +-half_width_deg of ram. SYNTHETIC: not ORDEM output."""
    from c2o_mmod._core import YEAR_S
    labels = [">10um", ">100um", ">1mm", ">1cm", ">10cm", ">1m"]
    tot = [table_fn(d) * YEAR_S for d in thresholds_m]
    lines = ["ORDEM 3.1  -  SYNTHETIC test fixture (not produced by ORDEM)", "Debris Flux (#/m^2/yr/deg)",
             " synthetic", "*", "*", "*", "*", "*", "*", "*", " Az 1   Az 2   " + "  ".join(labels),
             " ------ ------ " + " ".join(["--------"] * 6),
             "  Min.:        " + " ".join(f"{0.0:.2E}" for _ in tot),
             "  Max.:        " + " ".join(f"{x / (2 * half_width_deg):.2E}" for x in tot),
             " ------ ------ " + " ".join(["--------"] * 6)]
    for a in range(-180, 180):
        mid = a + 0.5
        row = [x / (2 * half_width_deg) if abs(mid) < half_width_deg else 0.0 for x in tot]
        lines.append(f" {a:5d}  {a + 1:5d}  " + "  ".join(f"{x:.6E}" for x in row))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path
