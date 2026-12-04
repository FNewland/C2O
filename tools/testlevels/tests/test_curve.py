"""Log-log break-point machinery: closed forms, envelopes, crossings, steps."""
import math

import numpy as np
import pytest

from c2o_testlevels.curve import Curve, crossings, envelope, segment_integral
from c2o_testlevels.psd import PSD


@pytest.mark.parametrize("n", [-3.0, -2.0, -1.0, -0.5, 0.0, 1.0, 2.0])
@pytest.mark.parametrize("k", [0.0, -2.0, -4.0])
def test_segment_integral_matches_quadrature(n, k):
    f1, f2, p1 = 30.0, 900.0, 0.02
    p2 = p1 * (f2 / f1) ** n
    f = np.geomspace(f1, f2, 400_001)
    num = np.trapezoid(p1 * (f / f1) ** n * f ** k, f)
    assert segment_integral(f1, p1, f2, p2, k) == pytest.approx(num, rel=1e-8)


def test_from_slopes_db_per_octave():
    c = Curve.from_slopes(20, 0.01, [(80, 3.0, None), (500, None, 0.04), (2000, -3.0, None)])
    (_, _, s1), _, (_, _, s3) = c.slopes_db_per_oct()
    assert s1 == pytest.approx(3.0) and s3 == pytest.approx(-3.0)
    a = Curve.from_slopes(100, 30, [(1000, None, 1000)], power=False)
    # amplitude curve: 20 log10(1000/30) / log2(10) = 9.17 dB/oct (books/S1 WE 2.4)
    assert a.slopes_db_per_oct()[0][2] == pytest.approx(20 * math.log10(1000 / 30) / math.log2(10))


def test_value_outside_band_is_zero_and_inside_is_loglog():
    p = PSD.from_points([(20, 0.01), (80, 0.04)])
    assert p.value_at(10.0) == 0.0 and p.value_at(3000.0) == 0.0
    assert p.value_at(40.0) == pytest.approx(0.02)


def test_envelope_exact_against_dense_max(spx):
    wm = PSD.from_slopes_back(80, 0.04, 500, 20, 2000, 3.0, -3.0)
    e = envelope([spx.scaled(2.0), wm])
    f = np.geomspace(20, 2000, 300_001)
    dense = np.maximum(2 * spx.value_at(f), wm.value_at(f))
    assert np.max(np.abs(e.value_at(f) / dense - 1)) < 1e-9
    assert math.sqrt(e.integral()) == pytest.approx(math.sqrt(np.trapezoid(dense, f)), rel=1e-7)


def test_lower_envelope_and_crossings():
    a = PSD.flat(0.03, 20, 2000)
    b = PSD.from_points([(20, 0.01), (2000, 1.0)])          # slope 1, crosses 0.03 at 60 Hz
    assert crossings(a, b) == pytest.approx([60.0])
    lo = envelope([a, b], "min")
    assert lo.value_at(30.0) == pytest.approx(0.015) and lo.value_at(600.0) == pytest.approx(0.03)


def test_band_scaling_makes_steps_and_integrates_exactly():
    p = PSD.flat(0.04, 20, 2000)
    n = p.scaled_in_bands([(90, 110)], -10.0)
    assert n.integral() == pytest.approx(0.04 * 1960 + 0.004 * 20)
    pts = n.points()
    assert sum(1 for f, _ in pts if f == 90) == 2      # a step is two points at one frequency


def test_ratio_and_margin():
    spec = Curve.from_points([(100, 30), (1000, 1000), (10000, 1000)], power=False)
    test = spec.scaled_db(3.0)
    m, _ = test.min_margin_db(spec)
    assert m == pytest.approx(3.0)


def test_bad_input_refused():
    with pytest.raises(ValueError):
        Curve.from_points([(20, 0.01)])
    with pytest.raises(ValueError):
        Curve.from_points([(20, 0.0), (100, 0.01)])
    with pytest.raises(ValueError):
        Curve.from_points([(100, 0.01), (20, 0.01)])
    with pytest.raises(ValueError):
        envelope([PSD.flat(0.01, 20, 50), PSD.flat(0.01, 100, 200)])   # gap
