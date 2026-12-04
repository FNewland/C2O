"""SRS handling (books/S1 WE 2.4, Ch. 9.6; NASA-STD-7003A; GEVS)."""
import math

import numpy as np
import pytest

from c2o_testlevels.shock import (SRS, db_to_factor, halfsine_residual_srs, srs_envelope, srs_level,
                                  srs_from_time_history, srs_margin_db)

SPEC = [(100, 30), (1000, 1000), (10000, 1000)]     # RPUG Table 4-5 as used in S1 E-05


def test_margins_by_standard():
    lvl, r = srs_level(SPEC, "protoflight", "nasa-std-7003")
    assert lvl.value_at(1000) == pytest.approx(1000 * 10 ** 0.15) and r.confirmed   # +3 dB = x1.413
    lvl, r = srs_level(SPEC, "protoflight", "gevs")
    assert lvl.value_at(1000) == pytest.approx(1400) and not r.confirmed            # 1.4 x limit, C row
    lvl, r = srs_level(SPEC, "protoflight", "ecss")
    assert lvl.value_at(1000) == pytest.approx(1000)                                # no margin, Table 6-6
    assert db_to_factor(3.0) == pytest.approx(1.4125, abs=1e-4)


def test_s1_we24_values():
    s = SRS.from_points(SPEC, q=10)
    assert s.slopes_db_per_oct()[0][2] == pytest.approx(9.17, abs=0.005)
    n = math.log(1000 / 30) / math.log(10)
    assert s.value_at(300) == pytest.approx(30 * 3 ** n)
    assert s.pseudo_velocity_m_s(1000.0) == pytest.approx(1000 * 9.80665 / (2 * math.pi * 1000))


def test_envelope_and_margin():
    a = SRS.from_points([(100, 50), (2000, 500), (10000, 500)], q=10)
    b = SRS.from_points(SPEC, q=10)
    e = srs_envelope([a, b])
    assert e.q == 10 and e.value_at(1000) == pytest.approx(1000) and e.value_at(100) == pytest.approx(50)
    m, f = srs_margin_db(e, b)
    assert m == pytest.approx(0.0, abs=1e-9)
    m, f = srs_margin_db(b.scaled_db(2.0), e)
    assert m < 0 and f == pytest.approx(100.0)
    with pytest.raises(ValueError):
        srs_envelope([a, SRS.from_points(SPEC, q=20)])


def test_srs_routine_against_halfsine_closed_form():
    A, T = 100.0, 1.0e-3
    fs = 1.0e6
    t = np.arange(0, 0.02, 1 / fs)
    a = np.where(t < T, A * np.sin(math.pi * t / T), 0.0)
    fns = np.array([20.0, 50.0, 100.0, 200.0, 300.0])     # residual regime, fn T <= 0.3
    got = srs_from_time_history(t, a, fns, q=1e5)
    cf = halfsine_residual_srs(A, T, fns)
    assert np.allclose(got, cf, rtol=0.01)
    assert cf[0] == pytest.approx(4 * A * T * 20.0, rel=0.01)         # velocity-change asymptote
