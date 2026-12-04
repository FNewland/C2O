"""Geomagnetic field models and orbit helpers."""
import math

import numpy as np
import pytest

from adcsbud_helpers import R_513, S4, load_book_module
from c2o_adcsbud import env


def test_dipole_pole_is_twice_equator():
    beq, bp = env.dipole_field_range(R_513, 3.12e-5)
    assert bp == pytest.approx(2 * beq)
    assert beq * 1e6 == pytest.approx(24.74, abs=0.01)                          # books/S4 H3 24.7 uT


def test_igrf_degree1_equals_centred_dipole_formula():
    """Second route: the n = 1 synthesis equals the closed-form dipole with m = (g11, h11, g10)."""
    fm = env.field_model("igrf14_dipole", year=2026.634)
    for p in ([7.0e6, 1.0e6, 2.0e6], [-3e6, 5e6, -4e6], [1e5, -2e5, 6.9e6]):
        p = np.array(p)
        assert np.allclose(env.igrf_ecef(p, 2026.634, nmax=1), fm.ecef(p), rtol=1e-12, atol=1e-18)
    assert fm.b0 * 1e6 == pytest.approx(29.707, abs=0.001)                       # books/S4 WE4.2


def _potential(r, year, nmax=13):
    g, h, a = env.igrf_coefficients(year, nmax)
    x, y, z = r
    rr = math.sqrt(x * x + y * y + z * z)
    th, ph = math.acos(z / rr), math.atan2(y, x)
    P, _ = env._schmidt(nmax, th)
    V = 0.0
    for n in range(1, nmax + 1):
        for m in range(n + 1):
            V += a * (a / rr) ** (n + 1) * (g[n, m] * math.cos(m * ph) + h[n, m] * math.sin(m * ph)) * P[n, m]
    return V * 1e-9


def test_igrf_field_is_minus_gradient_of_potential():
    p = np.array([4.1e6, -3.3e6, 4.4e6])
    B = env.igrf_ecef(p, 2026.5)
    grad = np.array([(_potential(p + e, 2026.5) - _potential(p - e, 2026.5)) / 2 for e in np.eye(3)])
    assert np.linalg.norm(B + grad) / np.linalg.norm(B) < 1e-6


def test_sim_dipole_strength_and_axis():
    fm = env.field_model("sim_tilted_dipole")
    assert fm.b0 == pytest.approx(3.12e-5)
    # on the dipole axis the field is 2 b0 (R/r)^3 along the axis
    axis = np.array(fm.m_ecef) / fm.b0
    B = fm.ecef(axis * R_513)
    assert np.linalg.norm(B) == pytest.approx(2 * 3.12e-5 * (6378137.0 / R_513) ** 3)


def test_book_field_functions_match(repo):
    """books/S4 ch04_disturbances.py (imported read-only) gives the same IGRF and simulator dipole."""
    mod = load_book_module(S4 / "analysis" / "ch04_disturbances.py", "_s4ch04")
    fm = env.field_model("sim_tilted_dipole")
    for p, gm in (([6.9e6, 0.3e6, 0.5e6], 0.3), ([-2e6, 4e6, 5.3e6], 2.1)):
        p = np.array(p)
        assert np.allclose(mod.sim_dipole_eci(p, gm), fm.eci(p, gm), rtol=1e-12, atol=1e-18)
        assert np.allclose(mod.igrf_ecef(p, 2026.634), env.igrf_ecef(p, 2026.634), rtol=1e-12, atol=1e-18)


def test_orbit_helpers():
    assert env.orbit_rate(R_513) == pytest.approx(1.1037e-3, abs=1e-7)          # books/S4 H1
    assert env.orbital_speed(R_513) == pytest.approx(7605.4, abs=0.1)
    assert env.period_from_mean_motion(15.24) / 60 == pytest.approx(94.49, abs=0.01)
    assert env.gmst(2451545.0) == pytest.approx(math.radians(280.46061837))
    s = np.array([1.0, 0, 0])
    assert env.eclipse_cylindrical(np.array([-7e6, 0, 0]), s)
    assert not env.eclipse_cylindrical(np.array([-7e6, 7e6, 0]), s)
    with pytest.raises(ValueError):
        env.igrf_coefficients(2040.0)
