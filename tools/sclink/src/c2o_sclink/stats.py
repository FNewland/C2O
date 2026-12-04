"""Worst-case, RSS and statistical link margin (design-control-table method).

Method of Yuen (ed.), Deep Space Telecommunications Systems Engineering, JPL
Publication 82-76 (1982), ch. 1 sec. 1.3, as S8 Chapter 3 uses it: each
uncertain line has a design value with a favourable and an adverse tolerance
and a distribution; the margin mean and variance are the sums of the line
means and variances; the criterion is mean - n sigma >= 0 (n = 2 for
telemetry, 3 for telecommand in the S8 policy, EOSAT1_EXTENSIONS E13).

Distributions (tolerances fav >= 0 >= adv, design value at 0):
  uniform     on [adv, fav]
  triangular  on [adv, fav] with mode 0
  gaussian    mean (adv + fav)/2, sigma (fav - adv)/6 (tolerances read as +-3 sigma)

The Monte Carlo route uses numpy's default generator with a recorded seed
(TOOL_MAP principle 12) and draws the lines in table order.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

import numpy as np

DISTRIBUTIONS = ("uniform", "triangular", "gaussian")


@dataclass(frozen=True)
class Tolerance:
    line: str
    favourable_db: float
    adverse_db: float
    distribution: str = "uniform"

    def __post_init__(self):
        if self.distribution not in DISTRIBUTIONS:
            raise ValueError(f"{self.line}: distribution must be one of {DISTRIBUTIONS}")
        if self.favourable_db < 0 or self.adverse_db > 0:
            raise ValueError(f"{self.line}: favourable >= 0 and adverse <= 0 (dB contribution to margin)")

    def moments(self) -> tuple[float, float]:
        a, b, c = self.adverse_db, self.favourable_db, 0.0
        if self.distribution == "uniform":
            return (a + b) / 2, (b - a) ** 2 / 12
        if self.distribution == "triangular":
            return (a + b + c) / 3, (a * a + b * b + c * c - a * b - a * c - b * c) / 18
        return (a + b) / 2, ((b - a) / 6) ** 2

    def sample(self, n: int, rng: np.random.Generator) -> np.ndarray:
        if self.distribution == "uniform":
            return rng.uniform(self.adverse_db, self.favourable_db, n)
        if self.distribution == "triangular":
            return rng.triangular(self.adverse_db, 0.0, self.favourable_db, n)
        return rng.normal((self.favourable_db + self.adverse_db) / 2,
                          (self.favourable_db - self.adverse_db) / 6, n)


def analyse(design_db: float, tolerances: Sequence[Tolerance], n_sigma: float = 2.0,
            samples: int = 1_000_000, seed: int = 1) -> dict:
    """Design, worst case, RSS, mean - n sigma and Monte Carlo percentiles of the margin."""
    mu = design_db + sum(t.moments()[0] for t in tolerances)
    var = sum(t.moments()[1] for t in tolerances)
    sd = math.sqrt(var)
    out = {"design_db": design_db, "mean_db": mu, "sigma_db": sd, "n_sigma": n_sigma,
           "mean_minus_n_sigma_db": mu - n_sigma * sd,
           "mean_minus_2sigma_db": mu - 2 * sd, "mean_minus_3sigma_db": mu - 3 * sd,
           "worst_case_db": design_db + sum(t.adverse_db for t in tolerances),
           "rss_adverse_db": design_db - math.sqrt(sum(t.adverse_db ** 2 for t in tolerances)),
           "seed": seed, "samples": samples}
    if samples:
        rng = np.random.default_rng(seed)
        s = design_db + sum(t.sample(samples, rng) for t in tolerances)
        p_lo = 100 * 0.5 * math.erfc(n_sigma / math.sqrt(2))
        out.update({"mc_mean_db": float(s.mean()), "mc_sigma_db": float(s.std()),
                    "mc_p2p275pct_db": float(np.percentile(s, 2.275)),
                    "mc_p0p135pct_db": float(np.percentile(s, 0.135)),
                    "mc_p_n_sigma_db": float(np.percentile(s, p_lo)),
                    "mc_min_db": float(s.min())})
    return out
