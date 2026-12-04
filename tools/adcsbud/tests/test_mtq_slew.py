"""Magnetorquers (books/S4 H5) and slews (WE6.3)."""
import math

import pytest

from adcsbud_helpers import R_513
from c2o_adcsbud import env, mtq, slew as S


def test_mtq_books_s4_h5():
    beq, bp = env.dipole_field_range(R_513, 3.12e-5)
    lo, hi = mtq.torque_range(1.6, beq, bp)
    assert (round(lo * 1e5, 2), round(hi * 1e5, 2)) == (3.96, 7.92)
    assert mtq.dump_time_lower_bound(0.020, 1.6, 30e-6) == pytest.approx(416.7, abs=0.1)
    assert round(mtq.desat_gain_ratio(0.002, env.orbit_rate(R_513)), 2) == 0.91


def test_mtq_sizing_routes():
    assert mtq.dipole_needed(3e-6, 3e-5) == pytest.approx(0.1)
    assert mtq.dipole_needed(3e-6, 3e-5, margin=2) == pytest.approx(0.2)
    # one orbit's momentum removed at full efficiency equals the torque route
    P, T, B = 5669.3, 1e-6, 25e-6
    assert mtq.dipole_for_momentum(T * P, P, B) == pytest.approx(mtq.dipole_needed(T, B))


def test_bang_bang_closed_form_and_simulation():
    th, I, T = math.radians(30), 0.15, 4.9e-3
    t = S.bang_bang_time(th, I, T)
    assert S.bang_bang_torque(th, I, t) == pytest.approx(T)
    assert S.simulate(th, I, T) == pytest.approx(t, rel=1e-8)
    r = S.slew(th, I, T)
    assert r.peak_momentum == pytest.approx(I * math.sqrt(th * T / I)) and not r.rate_limited


def test_rate_limited_slew_books_s4_we63():
    th, I, T, w = math.radians(30), 0.150, 4.899e-3, math.radians(0.5)
    r = S.slew(th, I, T, w)
    assert r.rate_limited
    assert r.peak_momentum * 1e3 == pytest.approx(1.31, abs=0.005)               # WE6.3
    assert r.accel_time_s == pytest.approx(0.27, abs=0.005)
    assert r.time_s == pytest.approx(60.27, abs=0.01)                           # kinematic 60 s + accel
    assert S.simulate(th, I, T, w) == pytest.approx(r.time_s, rel=1e-8)


def test_slew_table():
    rows = S.slew_table([math.radians(10), math.radians(30)], 0.15, [1e-3, 4e-3])
    assert len(rows) == 4 and rows[0]["time_s"] > rows[1]["time_s"]
