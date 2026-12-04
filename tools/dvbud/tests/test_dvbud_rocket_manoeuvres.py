"""Rocket equation and impulsive manoeuvres, each checked by a second route."""
import math

import numpy as np
import pytest

from dvbud_testutil import MU, cowell, elements
from c2o_dvbud import manoeuvres as M
from c2o_dvbud import rocket as R
from c2o_core.constants import R_EARTH_EQ

R513 = R_EARTH_EQ + 513e3


def test_rocket_inverse_and_burn_time():
    m0, isp, dv, f = 12.4, 208.0, 34.32, 0.33
    mp = R.propellant_for_dv(m0, dv, isp)
    assert R.dv_from_masses(m0, m0 - mp, isp) == pytest.approx(dv, rel=1e-12)
    assert R.propellant_for_dv_final(m0 - mp, dv, isp) == pytest.approx(mp, rel=1e-12)
    # burn time m_p/mdot equals the integral of dt = m dv / F along the burn (trapezoid, 1e5 steps)
    t = R.burn_time(m0, dv, f, isp)
    m = np.linspace(m0, m0 - mp, 100001)
    dvs = isp * 9.80665 * np.log(m0 / m)
    t_num = np.trapezoid(m / f, dvs)
    assert t == pytest.approx(t_num, rel=1e-9)
    assert R.dv_of_burn(m0, f, isp, t) == pytest.approx(dv, rel=1e-12)
    # constant-mass estimate is longer than the exact burn (mass falls)
    assert R.burn_time_constant_mass(m0, dv, f) > t
    # linear forms: error of c m_p/m_dry ~ +x/2 with x = dv/c (second-order series), mid-mass form ~ -x^2/12
    x = R.capability(12.0, 0.4, isp) / (isp * 9.80665)
    assert R.small_dv_error(12.0, 0.4, isp, "dry") == pytest.approx(x / 2 + x * x / 6, rel=2e-2)
    assert abs(R.small_dv_error(12.0, 0.4, isp, "mid")) < 1e-3
    assert R.total_impulse(0.4, 208.0) == pytest.approx(0.4 * 208 * 9.80665)


def test_capability_bounds_eosat1():
    """S5 H2a and Ch 12: 70.7 / 66.88 / 63.0 m/s at BOL / mean / EOL Isp."""
    assert R.capability(12.0, 0.4, 220.0) == pytest.approx(70.74, abs=0.01)
    assert R.capability(12.0, 0.4, 208.0) == pytest.approx(66.88, abs=0.005)
    assert R.capability(12.0, 0.4, 196.0) == pytest.approx(63.03, abs=0.01)


def test_apsis_and_hohmann_routes():
    r, rp = R513, R_EARTH_EQ + 390e3
    dv1, dv2, tof = M.hohmann(r, rp)
    assert M.perigee_lowering(r, rp) == pytest.approx(dv1, rel=1e-12)
    assert M.perigee_after(r, M.perigee_lowering(r, rp)) == pytest.approx(rp, abs=1e-6)
    assert M.perigee_lowering(r, rp) == pytest.approx(34.32, abs=0.005)            # S5 H4a
    assert M.perigee_lowering_linear(r, rp) == pytest.approx(33.94, abs=0.005)     # S5 15-1
    assert M.perigee_lowering(r, R_EARTH_EQ + 50e3) == pytest.approx(133.4, abs=0.05)   # S5 15-2
    # 1 km: linear Gauss form = Hohmann total = single burn to 1e-4 (S5 9-3, 9-4)
    lin = M.sma_change_linear(r, 1000.0)
    assert lin == pytest.approx(0.5518, abs=5e-5)
    assert M.hohmann_total(r, r + 1000.0) == pytest.approx(0.55177, abs=5e-6)
    assert M.hohmann_total(r, r + 1000.0) == pytest.approx(lin, rel=2e-4)          # 1.1e-4 apart (S5 9-4)
    assert M.single_tangential(r, r + 500.0) == pytest.approx(lin / 2, rel=1e-3)
    # Edelbaum coplanar = |v1 - v2| (S5 9-15: 68.8 m/s; equals the Hohmann total to first order)
    assert M.edelbaum(M.circular_speed(r), M.circular_speed(rp)) == pytest.approx(68.8, abs=0.05)
    assert tof == pytest.approx(math.pi * math.sqrt(((r + rp) / 2) ** 3 / MU))
    with pytest.raises(ValueError):
        M.perigee_lowering(rp, r)


def test_plane_change_routes():
    v = M.circular_speed(R513)
    di = math.radians(0.05)
    assert M.plane_change(v, di) == pytest.approx(6.637, abs=5e-4)                  # S5 9-9
    assert M.plane_change(v, di) == pytest.approx(v * di, rel=1e-6)                  # small angle
    assert M.combined_plane_change(v, v, di) == pytest.approx(M.plane_change(v, di), rel=1e-9)
    comb = M.combined_plane_change(v, v + M.single_tangential(R513, R513 + 1000.0), di)
    assert comb == pytest.approx(6.66, abs=0.005)                                     # S5 9-12


def test_disposal_burn_numerical_perigee():
    """Cowell two-body integration of the post-burn orbit gives the 390 km perigee (S5 H4a)."""
    r, rp = R513, R_EARTH_EQ + 390e3
    v = math.sqrt(MU / r) - M.perigee_lowering(r, rp)
    a = 1 / (2 / r - v * v / MU)
    sol = cowell([r, 0, 0, 0, v, 0], math.pi * math.sqrt(a ** 3 / MU) * 1.02)
    rmin = np.min(np.linalg.norm(sol.y[:3], axis=0))
    # dense enough sampling near perigee: refine with the elements instead of the samples
    a_f, e_f = elements(sol.y[:, -1])
    assert a_f * (1 - np.linalg.norm(e_f)) == pytest.approx(rp, abs=1.0)
    assert rmin == pytest.approx(rp, abs=50.0)


def test_drag_makeup_two_routes():
    rho, B = 6.45e-13, 77.9
    a1 = M.drag_makeup_per_year(rho, R513, B)
    assert a1 == pytest.approx(M.drag_makeup_per_year_revs(rho, R513, B), rel=1e-12)
    assert a1 == pytest.approx(7.557, abs=5e-4)                                       # S5 H3a
    assert M.drag_acceleration(rho, M.circular_speed(R513), B) == pytest.approx(2.395e-7, rel=2e-4)
    # Cowell two-body + drag over 10 orbits: the decay of a, converted with v/(2a), gives the same rate
    T = 2 * math.pi * math.sqrt(R513 ** 3 / MU)

    def acc(t, y):
        vv = np.asarray(y[3:6])
        return -rho * np.linalg.norm(vv) * vv / (2 * B)
    v0 = M.circular_speed(R513)
    sol = cowell([R513, 0, 0, 0, v0, 0], 10 * T, acc)
    da = elements(sol.y[:, -1])[0] - R513
    assert da == pytest.approx(-24.7, abs=0.1)                                         # S5 H3a check
    dv_yr = v0 / (2 * R513) * abs(da) / (10 * T) * M.YEAR
    assert dv_yr == pytest.approx(a1, rel=2e-3)
    assert M.decay_rate(rho, R513, B) * 86400 == pytest.approx(-37.5, abs=0.05)          # S5 10-12


def test_cam_alongtrack_numerical():
    """CW secular term |y| = 3 dv t against a Cowell integration of two orbits (S5 H6a)."""
    T = 86400.0 / 15.24
    dv = M.cam_alongtrack_dv(500.0, T)
    assert dv * 1e3 == pytest.approx(29.4, abs=0.05)
    a = (MU * (T / (2 * math.pi)) ** 2) ** (1 / 3)
    vc = math.sqrt(MU / a)
    s_a = cowell([a, 0, 0, 0, vc, 0], T)
    s_b = cowell([a, 0, 0, 0, vc + dv, 0], T)
    sep = np.linalg.norm(s_b.y[:3, -1] - s_a.y[:3, -1])
    assert sep == pytest.approx(500.0, rel=1e-3)
    n = 2 * math.pi / T
    x, y = M.cw_tangential(dv, n, T / 2)
    assert x == pytest.approx(4 * dv / n, rel=1e-12) and x == pytest.approx(106.10, abs=0.01)   # S5 11-4
    assert M.cam_radial_halforbit_dv(350.0, n) * 1e3 == pytest.approx(97.0, abs=0.05)         # S5 11-5
    xr, yr = M.cw_radial(dv, n, T / 4)
    assert xr == pytest.approx(dv / n) and yr == pytest.approx(-2 * dv / n)
