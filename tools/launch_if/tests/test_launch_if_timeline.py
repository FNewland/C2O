"""Separation timeline arithmetic with second routes."""
import pytest

from c2o_launch_if.timeline import TimerDesign, min_nominal, single_timer_for_rf, tolerance_covered


def _bisect(f, lo, hi):
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
    return 0.5 * (lo + hi)


@pytest.mark.parametrize("tol", [0.001, 0.01, 0.02, 0.05])
def test_min_nominal_by_bisection(tol):
    t = _bisect(lambda x: (1 - tol) * x - 2700.0, 0, 1e5)
    assert min_nominal(2700.0, tol) == pytest.approx(t, rel=1e-12)
    assert tolerance_covered(min_nominal(2700.0, tol), 2700.0) == pytest.approx(tol)


def test_design():
    d = TimerDesign("c", 1800.0, [("a", 30.0), ("b", 60.0), ("c", 10.0)])
    assert d.first_rf_s == 1900.0 and single_timer_for_rf(2700.0, d.steps_after_timer_s) == 2600.0
    assert TimerDesign("x", 1800.0, [("a", 30.0)], 2700.0).first_rf_s == 2700.0
    with pytest.raises(ValueError):
        min_nominal(2700, 1.0)
