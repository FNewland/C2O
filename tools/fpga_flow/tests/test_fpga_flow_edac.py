import math

import numpy as np
import pytest

from c2o_fpga_flow import edac

DAY, YEAR = 86400.0, 365.25 * 86400.0


@pytest.mark.parametrize("x", [1e-8, 1e-4, 2e-3, 0.05, 1.0, 5.0, 40.0])
def test_p_ge2_against_direct_form(x):
    direct = 1 - math.exp(-x) * (1 + x)
    assert edac.p_ge2(x) == pytest.approx(direct, rel=1e-6 if x > 1e-3 else 1e-3)
    if x < 1e-3:
        assert edac.p_ge2(x) == pytest.approx(x * x / 2, rel=x)


def test_p_ge2_monte_carlo():
    rng = np.random.default_rng(11)
    x = 1e-2
    n2 = sum(int(np.count_nonzero(rng.poisson(x, size=200_000) >= 2)) for _ in range(100))
    p = n2 / (100 * 200_000)
    assert p == pytest.approx(edac.p_ge2(x), rel=0.05)


def test_word_model_against_symbol_code_with_one_bit_symbols():
    # SEC-DED as a 39-symbol code of 1-bit symbols correcting one: binomial over distinct bits
    lam, W, T = 1.5e-4, 2 ** 26, 86400.0
    a = edac.ue_rate(lam, W, T)
    b = edac.symbol_code_ue_rate(lam / (W * 39), W, 39, 1, 1, T)
    assert b == pytest.approx(a, rel=0.03)      # differs only by repeat hits on one bit (1/39)
    assert b < a


def test_t2_law_and_approx():
    lam, W = 302.7147718377115 / DAY, 2 ** 26
    assert edac.ue_rate(lam, W, 1200) == pytest.approx(edac.ue_rate_approx(lam, W, 1200), rel=1e-4)
    r1, r2 = edac.ue_rate(lam, W, 1200), edac.ue_rate(lam, W, 86400)
    assert r2 / r1 == pytest.approx(72, rel=1e-3)           # linear in T
    tgt = 1e-3 / YEAR
    assert edac.max_scrub_period(lam, W, tgt) == pytest.approx(edac.max_scrub_period_approx(lam, W, tgt), rel=1e-4)


def test_mbe_conventions():
    p = edac.mbe_rate(5.8e-7, 34816, 0.5, "pair_bound") * DAY
    q = edac.mbe_rate(5.8e-7, 34816, 0.5, "poisson") * DAY
    assert p == pytest.approx(4.17e-13, rel=1e-3) and q == pytest.approx(p / 2, rel=1e-6)
    with pytest.raises(ValueError):
        edac.mbe_rate(1, 1, 1, "other")


def test_scrub_engine_eosat1():
    r = edac.scrub_engine(2 ** 26, 4, 80e6, 1200)
    assert r["min_full_pass_s"] == pytest.approx(3.3554432)
    assert r["gap_cycles"] == pytest.approx(1426.51, abs=0.01)
    assert 100 * r["duty"] == pytest.approx(0.2796, abs=1e-4)


def test_weight_chain_and_campaign_routes():
    wd = edac.weight_distribution(2, 39)
    assert wd[0] == pytest.approx(1 / 39) and wd[2] == pytest.approx(38 / 39)
    assert sum(edac.weight_distribution(5, 39)) == pytest.approx(1.0)
    e = edac.scrub_campaign_expectation(256, 0, 12500, 250000, mc_samples=400_000, seed=3)
    assert e["expected_unc_closed_form"] == pytest.approx(302.28, abs=0.01)
    assert e["expected_unc_exact"] < e["expected_unc_closed_form"]
    assert abs(e["expected_unc_mc"] - e["expected_unc_exact"]) < 4 * e["mc_std_err"]


@pytest.mark.parametrize("gap,ppm,visits,exact", [(0, 12500, 250000, 289.7), (4, 12500, 125000, 551.5),
                                                  (0, 25000, 250000, 1103.0)])
def test_campaign_exact_expectation(gap, ppm, visits, exact):
    """Exact even-weight expectation of the S6 Ch 12 campaigns (README, findings)."""
    e = edac.scrub_campaign_expectation(256, gap, ppm, visits, mc_samples=1000, seed=1)
    assert e["expected_unc_exact"] == pytest.approx(exact, abs=0.05)
    # first-order check: P(k = 2) (1 - 1/39) dominates
    m = e["m_per_word_per_period"]
    assert e["p_detected_exact"] == pytest.approx(math.exp(-m) * m * m / 2 * 38 / 39, rel=2 * m)
