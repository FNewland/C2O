"""Life laws and redundancy closed forms, each against a second route."""
import itertools
import math

import numpy as np
import pytest
from scipy import integrate

from dependability_testutil import HOUR, T3Y
from c2o_dependability import life as L


def test_fit_conversion():
    lam = L.fit_to_lambda(1500)
    assert lam * HOUR == pytest.approx(1.5e-6, rel=1e-15)
    assert L.lambda_to_fit(lam) == pytest.approx(1500, rel=1e-15)
    assert lam * T3Y == pytest.approx(1.5e-6 * 26298, rel=1e-12)     # D4 NUMBERS 2.3: lambda T 0.0394


@pytest.mark.parametrize("d", [0.0, 0.05, 0.1, 0.5, 1.0])
@pytest.mark.parametrize("c", [1.0, 0.95, 0.0])
def test_cold_pair_three_routes(d, c):
    """Closed form, Markov chain and quadrature of the conditioning integral."""
    lam, t = L.fit_to_lambda(1500), T3Y
    cf = L.r_cold_pair(lam, t, d, c)
    mk = L.r_standby_markov(lam, t, 2, d, c)
    f = lambda u: lam * math.exp(-lam * u) * math.exp(-d * lam * u) * c * math.exp(-lam * (t - u))
    q, _ = integrate.quad(f, 0.0, t, epsabs=1e-15, epsrel=1e-13)
    assert cf == pytest.approx(mk, abs=1e-12)
    assert cf == pytest.approx(math.exp(-lam * t) + q, abs=1e-12)


def test_cold_pair_limits():
    lam, t = L.fit_to_lambda(1500), T3Y
    x = lam * t
    assert L.r_cold_pair(lam, t, 1e-12) == pytest.approx(math.exp(-x) * (1 + x), abs=1e-10)
    assert L.r_cold_pair(lam, t, 1.0) == pytest.approx(1 - (1 - math.exp(-x)) ** 2, abs=1e-14)
    assert L.r_cold_pair(lam, t, 0.1, 0.0) == pytest.approx(math.exp(-x), abs=1e-15)


def test_standby_markov_against_monte_carlo():
    lam, t, n, d, c = L.fit_to_lambda(20000), T3Y, 4, 0.2, 0.9
    r = L.r_standby_markov(lam, t, n, d, c)
    from c2o_dependability import rbd
    b = rbd.build({"name": "s", "type": "standby", "n": n, "fit": 20000, "dormant_ratio": d, "coverage": c})
    assert rbd.R(b, t) == pytest.approx(r, abs=1e-14)
    m, se = rbd.monte_carlo(b, t, 400_000, seed=7)
    assert abs(m - r) < 4 * se


def test_standby_poisson_n4_no_dormant():
    lam, t = L.fit_to_lambda(30000), T3Y
    x = lam * t
    want = math.exp(-x) * sum(x ** j / math.factorial(j) for j in range(4))
    assert L.r_standby_markov(lam, t, 4, 0.0, 1.0) == pytest.approx(want, abs=1e-13)


def test_k_of_n_general_against_enumeration():
    rs = [0.9, 0.75, 0.6, 0.95, 0.5]
    for k in range(0, 6):
        brute = 0.0
        for st in itertools.product((0, 1), repeat=5):
            if sum(st) >= k:
                brute += math.prod(r if s else 1 - r for r, s in zip(rs, st))
        assert L.r_k_of_n_general(rs, k) == pytest.approx(brute, abs=1e-14)
    assert L.r_k_of_n_general([0.98] * 4, 3) == pytest.approx(L.r_k_of_n(0.98, 3, 4), abs=1e-15)


def test_k_of_n_limits():
    assert L.r_k_of_n(0.9, 3, 3) == pytest.approx(0.729)
    assert L.r_k_of_n(0.9, 1, 3) == pytest.approx(1 - 0.1 ** 3)
    with pytest.raises(ValueError):
        L.r_k_of_n(0.9, 4, 3)


def test_weibull_gsfc():
    beta, eta = 0.54, 200.25 * 86400
    assert L.weibull_median(beta, eta) / 86400 == pytest.approx(101.6, abs=0.05)       # D4 H3
    assert L.r_weibull(365.25 * 86400, beta, eta) == pytest.approx(0.251, abs=5e-4)
    num, _ = integrate.quad(lambda t: L.r_weibull(t, beta, 200.25), 0, np.inf, limit=500)   # days
    assert L.weibull_mean(beta, eta) / 86400 == pytest.approx(num, rel=1e-6)
    assert (L.h_weibull(30, beta, 200.25) / L.h_weibull(365, beta, 200.25)) == pytest.approx(3.2, abs=0.05)
    assert L.r_weibull(eta, 2.7, eta) == pytest.approx(math.exp(-1))


def test_lognormal_law():
    # D4 ch02 2G: median 10 y, sigma 0.5 -> R(3 y) 0.9919 (scipy route there)
    from scipy import stats
    assert L.r_lognormal(3.0, 10.0, 0.5) == pytest.approx(float(stats.lognorm(s=0.5, scale=10).sf(3.0)), rel=1e-12)


def test_success_run_and_bounds():
    assert math.ceil(L.success_run_n(0.98, 0.90)) == 114                # D4 C-LIFE-4
    assert L.success_run_n(0.98, 0.90) == pytest.approx(113.97, abs=0.01)
    assert L.success_run_R(10, 0.90) == pytest.approx(0.794, abs=5e-4)   # D4 3.21
    assert L.success_run_R(13, 0.90) == pytest.approx(0.838, abs=5e-4)   # D4 4.20
    # chi-square, zero failures: chi2(C; 2)/2 = -ln(1 - C)
    lam_u = L.chi2_lambda_upper(10 * 1000.0, 0, 0.90)
    assert 1 / lam_u == pytest.approx(4343, abs=1)                       # D4 Appendix A, 10 x 1000 h
    assert lam_u == pytest.approx(-math.log(0.10) / 10000.0, rel=1e-12)


def test_arrhenius():
    # D4 4.14 / 4H: 0.5 eV, 25 C -> 60 C: AF 7.73
    assert L.arrhenius_af(0.5, 298.15, 333.15) == pytest.approx(7.73, abs=0.005)


def test_error_factor():
    mu, s = L.lognormal_from_error_factor(2.0, 3.0)
    assert math.exp(mu) == 2.0 and math.exp(mu + 1.6448536 * s) == pytest.approx(6.0, rel=1e-6)
