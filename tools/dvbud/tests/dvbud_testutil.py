"""Shared paths and the independent numerical route (Cowell integration) for the dvbud tests.

Kept out of conftest.py so no test writes ``from conftest import ...``: every C2O tool has a
tests/conftest.py, and in one pytest run only the first of them can be imported as ``conftest``.
"""
from __future__ import annotations

import importlib.util
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
EXAMPLES = PKG / "examples" / "eosat1"
BENCH = PKG / "benchmarks"
MU = 3.986004418e14
G0 = 9.80665


def elements(y):
    """(a, eccentricity vector) of a Cartesian state."""
    rr, vv = np.asarray(y[:3]), np.asarray(y[3:6])
    r = np.linalg.norm(rr)
    a = 1.0 / (2.0 / r - vv @ vv / MU)
    h = np.cross(rr, vv)
    return a, np.cross(vv, h) / MU - rr / r


def cowell(y0, t_end, accel=None, mass_flow=0.0, rtol=1e-12):
    """Two-body (plus accel(t, y) -> 3-vector, m/s^2) with an optional mass state."""
    def f(t, y):
        rr = y[:3]
        a = -MU * rr / np.linalg.norm(rr) ** 3
        if accel is not None:
            a = a + accel(t, y)
        out = [*y[3:6], *a]
        if len(y) > 6:
            out.append(-mass_flow)
        return out
    return solve_ivp(f, (0.0, t_end), y0, method="DOP853", rtol=rtol, atol=1e-6)


def finite_burn_cowell(r0, thrust, m0, isp, dt, law="tracking", sign=1.0):
    """Burn centred on (r0, 0, 0) of a circular equatorial orbit (books/S5 ch09_finite_burn.py
    method). Returns (a, e-vector) after the finite burn and after the impulsive equivalent."""
    v0 = math.sqrt(MU / r0)
    n0 = math.sqrt(MU / r0 ** 3)
    th = -n0 * dt / 2
    y0 = [r0 * math.cos(th), r0 * math.sin(th), 0.0, -v0 * math.sin(th), v0 * math.cos(th), 0.0, m0]
    mdot = thrust / (isp * G0)
    ufix = np.array([0.0, 1.0, 0.0])

    def acc(t, y):
        u = y[3:6] / np.linalg.norm(y[3:6]) if law == "tracking" else ufix
        return sign * thrust / y[6] * u
    sol = cowell(y0, dt, acc, mdot)
    dv = isp * G0 * math.log(m0 / (m0 - mdot * dt))
    return elements(sol.y[:, -1]), elements([r0, 0, 0, 0, v0 + sign * dv, 0]), dv


@lru_cache(maxsize=4)
def load_book_module(path: str, name: str):
    """Import a books/ analysis script read-only (no bytecode written into the book folder)."""
    p = Path(path)
    old = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(p.parent))
    try:
        spec = importlib.util.spec_from_file_location(name, p)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.path.remove(str(p.parent))
        sys.dont_write_bytecode = old
