"""Sine levels, kinematics and notching (books/V1 NUMBERS H2, Ch. 9 section S)."""
import math

import numpy as np
import pytest

from c2o_testlevels.response import transmissibility
from c2o_testlevels.sine import (crossover_frequency, displacement_limited, displacement_m,
                                 halfpower_time_s, notch_depth_db, notched_profile, sine_level,
                                 sine_profile, sine_test_needed, sweep_time_s, velocity_m_s)


def test_protoflight_lateral():
    s = sine_level(1.5, "protoflight", "gevs", (5, 100), "lateral")
    assert s.level_g == pytest.approx(1.875)
    assert s.sweep_time_s / 60 == pytest.approx(1.08, abs=0.005)          # V1 H2.1
    assert displacement_m(s.level_g, 5) * 1e3 == pytest.approx(18.6, abs=0.05)   # V1 H2.2
    assert velocity_m_s(s.level_g, 5) == pytest.approx(0.585, abs=0.0005)
    assert crossover_frequency(s.level_g, 12.7e-3) == pytest.approx(6.06, abs=0.005)   # V1 H2.3
    assert crossover_frequency(1.25, 12.5e-3) == pytest.approx(4.98, abs=0.005)        # V1 H2.5 (D1)


def test_ecss_protoflight_band_from_standard():
    s = sine_level(1.4, "protoflight", "ecss", axis="axial")
    assert (s.f_lo, s.f_hi) == (5.0, 100.0) and s.level_g == pytest.approx(1.75)
    with pytest.raises(ValueError):
        sine_level(1.4, "protoflight", "gevs")          # GEVS row has no band: launcher defines it


def test_displacement_limited_profile_is_exact():
    p = displacement_limited(sine_profile(1.875, 5, 100), 12.7e-3)
    fc = crossover_frequency(1.875, 12.7e-3)
    assert p.points()[1][0] == pytest.approx(fc, rel=1e-9)
    assert displacement_m(p.value_at(5.0), 5.0) == pytest.approx(12.7e-3, rel=1e-9)
    assert p.value_at(50.0) == pytest.approx(1.875)


def test_sweep_times_and_halfpower():
    assert sweep_time_s(5, 100, 6) / 60 == pytest.approx(0.72, abs=0.005)
    assert sweep_time_s(5, 2000, 2) / 60 == pytest.approx(4.32, abs=0.005)
    assert halfpower_time_s(100, 10, 4, symmetric=False) == pytest.approx(2.06, abs=0.005)   # V1 S.t_halfpower
    assert halfpower_time_s(100, 10, 4) > halfpower_time_s(100, 10, 4, symmetric=False)


def test_notch_depth_and_notched_profile():
    assert notch_depth_db(1.875, 100, 10, 21.25) == 0.0
    assert notch_depth_db(1.875, 100, 25, 21.25) == pytest.approx(-6.9, abs=0.05)   # V1 S.notch_q25_db
    prof = sine_profile(1.875, 5, 100)
    r = notched_profile(prof, 80.0, 25.0, 21.25)
    f = np.geomspace(5, 100, 20001)
    resp = r["notched"].value_at(f) * transmissibility(f, 80.0, 25.0)
    assert resp.max() <= 21.25 * (1 + 2e-3)
    lo, hi = r["band_hz"]
    assert lo < 80 < hi and r["notched"].value_at(50.0) == pytest.approx(1.875)


def test_sine_test_needed():
    need, lim, rule = sine_test_needed(100.0, 100.0)
    assert need and lim == 150.0 and rule.confirmed                       # V1 H2.4
    assert not sine_test_needed(200.0, 100.0)[0]
