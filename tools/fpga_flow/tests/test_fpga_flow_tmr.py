import math

import numpy as np
import pytest
from scipy.integrate import quad

from c2o_fpga_flow import tmr

FIT = 1e-9 / 3600
YEAR = 365.25 * 86400


def test_r_tmr_closed_form_points():
    assert tmr.r_tmr(1.0) == 1.0 and tmr.r_tmr(0.0) == 0.0
    assert tmr.r_tmr(0.5) == pytest.approx(0.5, abs=1e-15)
    assert tmr.r_tmr(0.9) == pytest.approx(0.972, abs=1e-12)        # 3(0.81) - 2(0.729)
    assert tmr.r_tmr(0.4) < 0.4 < 0.6 < tmr.r_tmr(0.6)


def test_r_tmr_against_monte_carlo():
    lam, t = 2000 * FIT, 3 * YEAR
    for lv, beta in ((0.0, 0.0), (100 * FIT, 0.0), (0.0, 0.1)):
        an = tmr.r_tmr_time(lam, t, lv, beta)
        mc = tmr.mc_tmr_reliability(lam, t, 400_000, 7, lv, beta)
        se = math.sqrt(an * (1 - an) / 400_000)
        assert abs(mc - an) < 4 * se


def test_beta_one_returns_simplex_and_voter_break_even():
    lam, t = 2000 * FIT, 3 * YEAR
    assert tmr.r_tmr_time(lam, t, 0.0, 1.0) == pytest.approx(tmr.r_simplex(lam, t), rel=1e-12)
    lv = tmr.voter_break_even_rate(lam, t)
    assert tmr.r_tmr_time(lam, t, lv) == pytest.approx(tmr.r_simplex(lam, t), rel=1e-12)


def test_mttf_by_numerical_integration():
    lam = 1e-4
    num, _ = quad(lambda t: tmr.r_tmr(math.exp(-lam * t)), 0, np.inf)
    assert num == pytest.approx(tmr.mttf_tmr(lam), rel=1e-8)
    assert tmr.crossover_time(lam) == pytest.approx(math.log(2) / lam)
    assert tmr.r_tmr(math.exp(-lam * tmr.crossover_time(lam))) == pytest.approx(0.5, abs=1e-12)


def test_partitioned_limits():
    r0 = math.exp(-1)
    assert tmr.r_tmr_partitioned(r0, 1) == pytest.approx(tmr.r_tmr(r0))
    # perfect voters: more modules is always better and tends to 1
    assert tmr.r_tmr_partitioned(r0, 10) < tmr.r_tmr_partitioned(r0, 100) < tmr.r_tmr_partitioned(r0, 10_000) < 1
    m, r = tmr.optimum_partitions(r0, 0.999)
    assert 900 < m < 1100 and r == pytest.approx(0.988, abs=5e-4)
    assert tmr.partitions_for(r0, 0.95, 0.999) == 65


def test_register_fail_rate_and_overhead():
    lam = 4.15e-7 / 86400
    assert tmr.register_fail_rate(lam, 80e6) == pytest.approx(3 * lam ** 2 / 80e6)
    simplex = {"ff": 16, "lut4": 16, "carry": 14}
    assert tmr.structural_estimate(simplex, 16, "local") == {"ff": 48, "lut4": 32, "carry": 14}
    assert tmr.structural_estimate(simplex, 16, "global") == {"ff": 48, "lut4": 112, "carry": 42}
    assert tmr.overhead({"ff": 48, "lut4": 32}, simplex) == {"ff": 3.0, "lut4": 2.0}
    with pytest.raises(ValueError):
        tmr.structural_estimate(simplex, 16, "spatial")
