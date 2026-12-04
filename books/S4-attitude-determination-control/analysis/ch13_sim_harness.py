"""Shared harness for S4 Chapters 13-15: runs the EOSAT-1 simulator AOCS model
(GPL-3.0, run as a library, unmodified) stand-alone, as its own unit tests do
(sim/tests/test_simulator/test_aocs_dynamics.py). Nothing in sim/ is edited."""
import math, random, sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[3]          # c2o/
for pkg in ("smo-common", "smo-simulator"):
    p = ROOT / "sim" / "packages" / pkg / "src"
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import numpy as np                                    # noqa: E402
from smo_common import attitude as att                # noqa: E402
from smo_simulator.models import aocs_basic as ab     # noqa: E402

DEG = math.pi / 180.0


def make_orbit(in_eclipse=False, beta=20.0, alt_km=450.0):
    """Same reduced orbit stub as the simulator's own AOCS unit tests."""
    return SimpleNamespace(in_eclipse=in_eclipse, solar_beta_deg=beta,
                           lat_deg=45.0, lon_deg=10.0, alt_km=alt_km,
                           vel_x=0.0, vel_y=7.5, vel_z=0.0, in_contact=False)


def make_model(seed=None):
    m = ab.AOCSBasicModel()
    m.configure({})
    if seed is not None:
        m.rng = random.Random(seed)
    return m
