"""Counting statistics for fault-injection and beam-test campaigns (S6 Ch 11 and 14).

* Poisson upper confidence limit for k observed events (bisection on the Poisson CDF;
  the tests check it against the chi-square form chi2(conf, 2k+2)/2).
* Zero-failure demonstration: n >= ln(1 - C) / ln(1 - p).
* Sample size to estimate a proportion to +/- h at confidence C (normal approximation).
* Beam planning: fluence for N events, and the flux that keeps the upsets accumulated
  in one readback-scrub cycle below a limit.
"""
from __future__ import annotations

import math
from statistics import NormalDist


def poisson_cdf(k: int, mu: float) -> float:
    return sum(math.exp(-mu + i * math.log(mu) - math.lgamma(i + 1)) if mu > 0 else float(i == 0)
               for i in range(k + 1))


def poisson_upper(k: int, conf: float = 0.95) -> float:
    """Upper limit on a Poisson mean after observing k events (one-sided, ``conf``)."""
    lo, hi = 0.0, 10.0 * (k + 5)
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if poisson_cdf(k, mid) > 1.0 - conf:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def zero_failure_trials(p: float, conf: float = 0.95) -> int:
    """Trials with no failure needed to show the failure probability is below p."""
    return math.ceil(math.log(1.0 - conf) / math.log(1.0 - p))


def z_value(conf: float) -> float:
    return NormalDist().inv_cdf(0.5 + conf / 2.0)


def proportion_sample_size(halfwidth: float, conf: float = 0.95, p: float = 0.5) -> int:
    return math.ceil(z_value(conf) ** 2 * p * (1.0 - p) / halfwidth ** 2)


def proportion_halfwidth(n: int, conf: float = 0.95, p: float = 0.5) -> float:
    return z_value(conf) * math.sqrt(p * (1.0 - p) / n)


def fluence_for_events(n_events: float, cross_section: float) -> float:
    """Fluence (per unit area) at which the expected count reaches n_events."""
    return n_events / cross_section


def flux_limit(max_upsets_per_cycle: float, cross_section_total: float, cycle_time: float) -> float:
    """Flux keeping the expected upsets in one scrub cycle at max_upsets_per_cycle."""
    return max_upsets_per_cycle / (cross_section_total * cycle_time)


def relative_error(n_events: float) -> float:
    """1-sigma relative counting error of a Poisson count."""
    return 1.0 / math.sqrt(n_events)
