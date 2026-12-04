"""GMST, frames and the geomagnetic field (added 2026-12-04)."""
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pytest

from c2o_core import data, geomag, orbit


def test_c2o_core_gmst_j2000_and_vallado():
    # at J2000.0 the polynomial reduces to its constant term
    assert math.degrees(orbit.gmst(2451545.0)) == pytest.approx(280.46061837, abs=1e-9)
    # Vallado, Fundamentals of Astrodynamics, Example 3-5: 1992-08-20 12:14 UT1 -> 152.578788 deg
    t = datetime(1992, 8, 20, 12, 14, tzinfo=timezone.utc)
    assert math.degrees(orbit.gmst(t)) == pytest.approx(152.578788, abs=1e-5)
    # one sidereal day later the angle is the same
    jd = orbit.julian_date(t)
    assert orbit.gmst(jd + 0.99726958) == pytest.approx(orbit.gmst(jd), abs=2e-5)


def test_c2o_core_frames_round_trip():
    t = datetime(2026, 8, 20, 12, tzinfo=timezone.utc)
    r = np.array([7000e3, -1200e3, 300e3])
    assert np.allclose(orbit.ecef_to_eci(orbit.eci_to_ecef(r, t), t), r, atol=1e-6)
    assert orbit.decimal_year(datetime(2026, 7, 2, 12, tzinfo=timezone.utc)) == pytest.approx(2026.5, abs=2e-3)


def test_c2o_core_igrf_table_shipped_with_checksum():
    assert data.verify("igrf14")
    g, h, a = geomag.igrf_coefficients(2025.0)
    assert (g[1, 0], g[1, 1], h[1, 1]) == (-29350.0, -1410.3, 4545.5) and a == 6371200.0
    g, h, _ = geomag.igrf_coefficients(2027.0, 1)
    assert g[1, 0] == pytest.approx(-29350.0 + 2 * 12.6)
    with pytest.raises(ValueError):
        geomag.igrf_coefficients(2031.0)


def test_c2o_core_igrf_b0_closed_form():
    b0 = geomag.igrf_dipole_b0(2025.0)
    assert b0 == pytest.approx(1e-9 * math.sqrt(29350.0 ** 2 + 1410.3 ** 2 + 4545.5 ** 2))
    assert 29.7e-6 < b0 < 29.8e-6
    lo, hi = geomag.dipole_field_range(6371200.0 + 513e3, b0)
    assert hi == pytest.approx(2 * lo) and lo == pytest.approx(b0 * (6371.2 / 6884.2) ** 3)


def test_c2o_core_igrf_degree1_equals_tilted_dipole():
    b0, axis = geomag.igrf_dipole(2026.0)
    rng = np.random.default_rng(1)
    for _ in range(20):
        r = rng.normal(size=3)
        r *= 6.9e6 / np.linalg.norm(r)
        assert np.allclose(geomag.igrf_field_ecef(r, 2026.0, 1),
                           geomag.dipole_field_ecef(r, b0, axis, geomag.IGRF_REFERENCE_RADIUS),
                           rtol=1e-10, atol=1e-15)
    # axial dipole: field points north at the equator, down (inward) at the north pole
    b = geomag.dipole_field_ecef([7e6, 0, 0], 3e-5)
    assert b[2] > 0 and abs(b[0]) < 1e-20
    assert geomag.dipole_field_ecef([0, 0, 7e6], 3e-5)[2] < 0


def _potential(r, theta, phi, year, nmax):
    """IGRF scalar potential V (nT m), written out separately from geomag."""
    g, h, a = geomag.igrf_coefficients(year, nmax)
    x = math.cos(theta)
    V = 0.0
    for n in range(1, nmax + 1):
        for m in range(n + 1):
            # Schmidt semi-normalised P_n^m from the scipy-free Ferrers definition
            P = _schmidt_direct(n, m, x)
            V += a * (a / r) ** (n + 1) * (g[n, m] * math.cos(m * phi) + h[n, m] * math.sin(m * phi)) * P
    return V


def _schmidt_direct(n, m, x):
    # P_n^m(x) = (1-x^2)^(m/2) d^m/dx^m P_n(x), Schmidt factor sqrt(2 (n-m)!/(n+m)!) for m > 0
    from numpy.polynomial import legendre as L
    c = np.zeros(n + 1)
    c[n] = 1.0
    d = L.legder(c, m) if m else c
    val = (1 - x * x) ** (m / 2) * L.legval(x, d)
    if m:
        val *= math.sqrt(2 * math.factorial(n - m) / math.factorial(n + m))
    return val


@pytest.mark.parametrize("colat_deg,lon_deg", [(30, 10), (90, 200), (135, -75), (60, 120)])
def test_c2o_core_igrf_is_minus_gradient_of_potential(colat_deg, lon_deg):
    r, th, ph, yr, nmax = 6.884e6, math.radians(colat_deg), math.radians(lon_deg), 2026.5, 8
    Br, Bt, Bp = geomag.igrf_field_rtp(r, th, ph, yr, nmax)
    hr, ha = 1.0, 1e-6
    dVr = (_potential(r + hr, th, ph, yr, nmax) - _potential(r - hr, th, ph, yr, nmax)) / (2 * hr)
    dVt = (_potential(r, th + ha, ph, yr, nmax) - _potential(r, th - ha, ph, yr, nmax)) / (2 * ha)
    dVp = (_potential(r, th, ph + ha, yr, nmax) - _potential(r, th, ph - ha, yr, nmax)) / (2 * ha)
    assert Br == pytest.approx(-1e-9 * dVr, rel=1e-6)
    assert Bt == pytest.approx(-1e-9 * dVt / r, rel=1e-5, abs=1e-12)
    assert Bp == pytest.approx(-1e-9 * dVp / (r * math.sin(th)), rel=1e-5, abs=1e-12)


def test_c2o_core_field_eci_magnitude_at_eosat1_altitude():
    t = datetime(2026, 8, 20, 12, tzinfo=timezone.utc)
    r = 6878e3
    for lat in (-80, 0, 45, 80):
        for lon in (0, 90, 250):
            la, lo = math.radians(lat), math.radians(lon)
            r_ecef = r * np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])
            b = orbit.magnetic_field_eci(orbit.ecef_to_eci(r_ecef, t), t)
            assert 15e-6 < np.linalg.norm(b) < 55e-6      # LEO range at ~500 km


def test_c2o_core_igrf_agrees_with_adcsbud_if_present():
    src = Path(__file__).resolve().parents[2] / "adcsbud" / "src"
    if not (src / "c2o_adcsbud" / "env.py").is_file():
        pytest.skip("tools/adcsbud not present")
    sys.path.insert(0, str(src))
    try:
        from c2o_adcsbud import env
    finally:
        sys.path.remove(str(src))
    r = np.array([3.1e6, -4.2e6, 4.5e6])
    assert np.allclose(env.igrf_ecef(r, 2026.3), geomag.igrf_field_ecef(r, 2026.3), rtol=1e-12, atol=0)
    assert env.gmst(2461000.25) == pytest.approx(orbit.gmst(2461000.25), abs=1e-12)
