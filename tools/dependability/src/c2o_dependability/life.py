"""Life models and the closed forms every other module builds on.

All times are seconds (SI) inside the tool; failure rates are per second.
Failure rates are usually quoted in FIT (failures per 10^9 device hours);
:func:`fit_to_lambda` and :func:`lambda_to_fit` convert at the boundary.

Closed forms
  exponential   R = exp(-lambda t)
  Weibull       R = exp(-(t/eta)^beta), hazard (beta/eta)(t/eta)^(beta-1)
  lognormal     R = 1 - Phi((ln t - mu)/sigma)
  k of n        R = sum_{j=k}^{n} C(n,j) R^j (1-R)^(n-j)   (identical, independent units)
  cold pair     R = e^{-lt} [1 + c (1 - e^{-d l t}) / d]   (dormant ratio d, coverage c)
                d -> 0: e^{-lt}(1 + c l t);  d = 1, c = 1: hot parallel 1 - (1 - e^{-lt})^2
  success run   n = ln(1 - C) / ln(R)
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy import linalg, special, stats

HOUR = 3600.0
YEAR = 365.25 * 86400.0          # Julian year, as c2o_core.units "yr" and the D4 scripts (8766 h)
FIT_HOURS = 1e9                  # FIT = failures per 1e9 device hours


def fit_to_lambda(fit: float) -> float:
    """FIT -> failures per second."""
    return float(fit) / FIT_HOURS / HOUR


def lambda_to_fit(lam_per_s: float) -> float:
    return float(lam_per_s) * HOUR * FIT_HOURS


def mtbf_to_lambda(mtbf_s: float) -> float:
    return 1.0 / float(mtbf_s)


# ------------------------------------------------------------------ single-unit laws
def r_exp(lam: float, t: float) -> float:
    return math.exp(-lam * t)


def r_weibull(t: float, beta: float, eta: float) -> float:
    if t <= 0:
        return 1.0
    return math.exp(-((t / eta) ** beta))


def h_weibull(t: float, beta: float, eta: float) -> float:
    return (beta / eta) * (t / eta) ** (beta - 1.0)


def weibull_median(beta: float, eta: float) -> float:
    return eta * math.log(2.0) ** (1.0 / beta)


def weibull_mean(beta: float, eta: float) -> float:
    return eta * special.gamma(1.0 + 1.0 / beta)


def r_lognormal(t: float, median: float, sigma: float) -> float:
    if t <= 0:
        return 1.0
    return float(stats.norm.sf((math.log(t) - math.log(median)) / sigma))


@dataclass(frozen=True)
class Life:
    """Life law of one unit: ``exp`` (lam per s), ``weibull`` (beta, eta in s),
    ``lognormal`` (median s, sigma), or ``fixed`` (R independent of time)."""
    law: str = "exp"
    lam: float = 0.0
    beta: float = 1.0
    eta: float = 1.0
    median: float = 1.0
    sigma: float = 1.0
    r_fixed: float = 1.0

    def R(self, t: float) -> float:
        if self.law == "exp":
            return r_exp(self.lam, t)
        if self.law == "weibull":
            return r_weibull(t, self.beta, self.eta)
        if self.law == "lognormal":
            return r_lognormal(t, self.median, self.sigma)
        if self.law == "fixed":
            return self.r_fixed
        raise ValueError(f"unknown life law {self.law!r}")

    def sample(self, rng: np.random.Generator, n: int) -> np.ndarray:
        """Lifetimes in s (``fixed``: inf with probability R, else 0)."""
        if self.law == "exp":
            return rng.exponential(1.0 / self.lam, n) if self.lam > 0 else np.full(n, np.inf)
        if self.law == "weibull":
            return self.eta * rng.weibull(self.beta, n)
        if self.law == "lognormal":
            return self.median * np.exp(self.sigma * rng.standard_normal(n))
        if self.law == "fixed":
            return np.where(rng.random(n) < self.r_fixed, np.inf, 0.0)
        raise ValueError(self.law)

    @property
    def is_exponential(self) -> bool:
        return self.law == "exp"


# ------------------------------------------------------------------ redundancy closed forms
def r_k_of_n(r: float, k: int, n: int) -> float:
    """k of n identical independent units each of reliability r."""
    if not 0 <= k <= n:
        raise ValueError("need 0 <= k <= n")
    return sum(math.comb(n, j) * r ** j * (1.0 - r) ** (n - j) for j in range(k, n + 1))


def r_k_of_n_general(rs: list[float], k: int) -> float:
    """k of n non-identical independent units (dynamic programming on the count)."""
    dist = np.zeros(len(rs) + 1)
    dist[0] = 1.0
    for r in rs:
        dist[1:] = dist[1:] * (1.0 - r) + dist[:-1] * r
        dist[0] *= (1.0 - r)
    return float(dist[k:].sum())


def r_cold_pair(lam: float, t: float, d: float = 0.0, c: float = 1.0) -> float:
    """Two identical units, one operating, one cold spare failing at d*lam while dormant,
    switching coverage c (probability the switchover succeeds)."""
    if d == 0.0:
        return math.exp(-lam * t) * (1.0 + c * lam * t)
    return math.exp(-lam * t) * (1.0 - c * math.expm1(-d * lam * t) / d)    # expm1: exact as d -> 0


def r_standby_markov(lam: float, t: float, n: int, d: float = 0.0, c: float = 1.0) -> float:
    """1 operating unit + (n-1) cold spares (identical, exponential), dormant ratio d, coverage c.

    Exact Markov chain: state i = units lost so far (i = 0 .. n-1 alive states, plus failed).
    From state i the operating unit fails at lam (switchover succeeds with c, else the
    system fails) and each of the n-1-i dormant spares fails at d lam. Solved with the
    matrix exponential. For n = 2 it equals :func:`r_cold_pair`.
    """
    if n < 1:
        raise ValueError("n >= 1")
    m = n + 1                       # states 0..n-1 alive, n = failed (absorbing)
    Q = np.zeros((m, m))
    for i in range(n):
        spares = n - 1 - i
        if spares > 0:
            Q[i, i + 1] += c * lam + spares * d * lam
            Q[i, n] += (1.0 - c) * lam
        else:
            Q[i, n] += lam
        Q[i, i] = -Q[i].sum()
    p0 = np.zeros(m)
    p0[0] = 1.0
    p = p0 @ linalg.expm(Q * t)
    return float(p[:n].sum())


def r_hot_kofn_beta(r_unit_life: float, k: int, n: int, beta: float, lam: float, t: float) -> float:
    """Beta-factor common cause on k of n identical exponential units (hot):
    independent part at (1-beta) lam, common part at beta lam taking all units."""
    ri = math.exp(-(1.0 - beta) * lam * t)
    return math.exp(-beta * lam * t) * r_k_of_n(ri, k, n)


# ------------------------------------------------------------------ demonstration and bounds
def success_run_n(R: float, C: float) -> float:
    """Number of failure-free trials demonstrating R at confidence C (real; ceil it)."""
    return math.log(1.0 - C) / math.log(R)


def success_run_R(n: int, C: float) -> float:
    """Lower bound on R demonstrated by n failure-free trials at confidence C."""
    return (1.0 - C) ** (1.0 / n)


def chi2_lambda_upper(total_time: float, failures: int, C: float) -> float:
    """One-sided upper bound on a constant failure rate, time-terminated test."""
    return float(stats.chi2.ppf(C, 2 * failures + 2) / (2.0 * total_time))


def arrhenius_af(ea_ev: float, t_use_k: float, t_stress_k: float) -> float:
    k_ev = 8.617333262e-5     # eV/K, CODATA 2018
    return math.exp(ea_ev / k_ev * (1.0 / t_use_k - 1.0 / t_stress_k))


def lognormal_from_error_factor(median: float, ef: float, quantile: float = 0.95) -> tuple[float, float]:
    """(mu, sigma) of a lognormal with the given median and error factor EF = q95/q50."""
    z = float(stats.norm.ppf(quantile))
    return math.log(median), math.log(ef) / z
