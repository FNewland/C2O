"""Uncertainty distributions for cost and lead time.

A distribution is written in a case file as a mapping. Two families:

* point estimate plus spread, the convention of D2's cost baseline
  (``books/D2-.../analysis/d2_extensions.yaml``, ``bottom_up``):
  ``{est: 110, dist: normal|lognormal|triangular|uniform, sigma: 0.10}``
  where ``sigma`` is the standard deviation as a fraction of ``est``.
  ``est`` is the mean of the normal, triangular and uniform cases and the
  median of the lognormal (whose standard deviation is then ``sigma * est``
  by construction); the triangular and uniform are symmetric about ``est``.
* three-point estimates: ``{dist: pert, o: 8, m: 12, p: 20}`` (beta-PERT,
  mean (o + 4m + p)/6, the PERT expected time) and
  ``{dist: triangular, low: 8, mode: 12, high: 20}``.

A bare number is a fixed value (no uncertainty). ``Dist.sample`` draws in the
same order and with the same numpy calls as D2's ``00_baseline_check.py`` so
that a cost run with D2's seed reproduces D2's published percentiles exactly.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy import stats

KINDS = ("fixed", "normal", "lognormal", "triangular", "uniform", "pert")
_Z = {}


class DistError(ValueError):
    pass


@dataclass(frozen=True)
class Dist:
    kind: str
    est: float                    # mean (normal, triangular, uniform, fixed), median (lognormal), mode (pert)
    sigma: float = 0.0            # sd as a fraction of est (point-estimate family)
    low: float | None = None      # three-point family
    mode: float | None = None
    high: float | None = None

    # ------------------------------------------------------------ construction
    @classmethod
    def parse(cls, spec, scale=None, where: str = "") -> "Dist":
        """``spec``: number, or mapping as in the module docstring. ``scale``:
        optional function applied to every number (unit conversion)."""
        f = scale or (lambda v: float(v))
        if isinstance(spec, bool):
            raise DistError(f"{where}: a distribution is a number or a mapping")
        if isinstance(spec, (int, float, str)):
            return cls("fixed", f(spec))
        if not isinstance(spec, dict):
            raise DistError(f"{where}: a distribution is a number or a mapping")
        kind = str(spec.get("dist", "fixed" if set(spec) == {"est"} else "normal")).lower()
        if kind not in KINDS:
            raise DistError(f"{where}: dist must be one of {KINDS}")
        if kind == "pert" or (kind == "triangular" and "mode" in spec):
            keys = ("o", "m", "p") if kind == "pert" else ("low", "mode", "high")
            allowed = set(keys) | {"dist", "note"}
            if set(spec) - allowed:
                raise DistError(f"{where}: unknown keys {sorted(set(spec) - allowed)}")
            try:
                lo, mo, hi = (f(spec[k]) for k in keys)
            except KeyError as e:
                raise DistError(f"{where}: {kind} needs {keys}") from e
            if not lo <= mo <= hi or lo == hi:
                raise DistError(f"{where}: need low <= mode <= high and low < high")
            return cls(kind, mo, 0.0, lo, mo, hi)
        allowed = {"est", "dist", "sigma", "note"}
        if set(spec) - allowed:
            raise DistError(f"{where}: unknown keys {sorted(set(spec) - allowed)}")
        if "est" not in spec:
            raise DistError(f"{where}: give est")
        s = float(spec.get("sigma", 0.0))
        if s < 0:
            raise DistError(f"{where}: sigma must be >= 0")
        return cls(kind if s > 0 or kind != "normal" else "fixed", f(spec["est"]), s)

    def scaled(self, k: float) -> "Dist":
        """The distribution of k X (k > 0)."""
        mul = (lambda v: None if v is None else v * k)
        return Dist(self.kind, self.est * k, self.sigma, mul(self.low), mul(self.mode), mul(self.high))

    # ------------------------------------------------------------ moments
    def _q(self) -> float:
        s = self.sigma
        return math.log((1 + math.sqrt(1 + 4 * s * s)) / 2)

    def _beta(self) -> tuple[float, float]:
        lo, mo, hi = self.low, self.mode, self.high
        return 1 + 4 * (mo - lo) / (hi - lo), 1 + 4 * (hi - mo) / (hi - lo)

    def mean(self) -> float:
        k = self.kind
        if k == "lognormal":
            return self.est * math.exp(self._q() / 2)
        if k == "pert":
            return (self.low + 4 * self.mode + self.high) / 6
        if k == "triangular" and self.low is not None:
            return (self.low + self.mode + self.high) / 3
        return self.est

    def sd(self) -> float:
        k = self.kind
        if k == "fixed":
            return 0.0
        if k == "lognormal":
            q = self._q()
            return self.est * math.sqrt((math.exp(q) - 1) * math.exp(q))
        if k == "pert":
            a, b = self._beta()
            w = self.high - self.low
            return w * math.sqrt(a * b / ((a + b) ** 2 * (a + b + 1)))
        if k == "triangular" and self.low is not None:
            a, c, b = self.low, self.mode, self.high
            return math.sqrt((a * a + b * b + c * c - a * b - a * c - b * c) / 18)
        return self.sigma * self.est

    def half_width(self) -> float:
        """Half-width of the symmetric triangular / uniform built from sigma."""
        if self.kind == "triangular":
            return self.sigma * math.sqrt(6) * self.est
        if self.kind == "uniform":
            return self.sigma * math.sqrt(3) * self.est
        raise DistError("half_width is defined for the symmetric triangular and uniform")

    # ------------------------------------------------------------ quantiles
    def ppf(self, p: float) -> float:
        """Closed-form (or scipy) quantile; the Monte Carlo is the second route."""
        k = self.kind
        if k == "fixed":
            return self.est
        if k == "normal":
            return float(stats.norm.ppf(p, self.est, self.sd()))
        if k == "lognormal":
            return float(self.est * math.exp(math.sqrt(self._q()) * stats.norm.ppf(p)))
        if k == "uniform":
            h = self.half_width()
            return self.est - h + 2 * h * p
        if k == "triangular":
            if self.low is None:
                h = self.half_width()
                a, c, b = self.est - h, self.est, self.est + h
            else:
                a, c, b = self.low, self.mode, self.high
            fc = (c - a) / (b - a)
            if p < fc:
                return a + math.sqrt(p * (b - a) * (c - a))
            return b - math.sqrt((1 - p) * (b - a) * (b - c))
        if k == "pert":
            a, b = self._beta()
            return float(self.low + (self.high - self.low) * stats.beta.ppf(p, a, b))
        raise DistError(k)

    # ------------------------------------------------------------ sampling
    def sample(self, rng: np.random.Generator, n: int) -> np.ndarray:
        k = self.kind
        if k == "fixed":
            return np.full(n, self.est)
        if k == "normal":
            return rng.normal(self.est, self.sd(), n)
        if k == "lognormal":
            return self.est * np.exp(rng.normal(0, math.sqrt(self._q()), n))
        if k == "triangular":
            if self.low is None:
                h = self.half_width()
                return rng.triangular(self.est - h, self.est, self.est + h, n)
            return rng.triangular(self.low, self.mode, self.high, n)
        if k == "uniform":
            h = self.half_width()
            return rng.uniform(self.est - h, self.est + h, n)
        if k == "pert":
            a, b = self._beta()
            return self.low + (self.high - self.low) * rng.beta(a, b, n)
        raise DistError(k)

    def cdf_u_to_x(self, u: np.ndarray) -> np.ndarray:
        """Inverse CDF applied to uniforms (used by the Gaussian copula)."""
        k = self.kind
        if k == "fixed":
            return np.full_like(u, self.est)
        if k == "normal":
            return stats.norm.ppf(u, self.est, self.sd())
        if k == "lognormal":
            return self.est * np.exp(math.sqrt(self._q()) * stats.norm.ppf(u))
        if k == "pert":
            a, b = self._beta()
            return self.low + (self.high - self.low) * stats.beta.ppf(u, a, b)
        return np.vectorize(self.ppf)(u)

    def describe(self, fmt="{:.4g}") -> str:
        k = self.kind
        if k == "fixed":
            return fmt.format(self.est)
        if self.low is not None:
            return f"{k} ({fmt.format(self.low)}, {fmt.format(self.mode)}, {fmt.format(self.high)})"
        return f"{k} {fmt.format(self.est)} ± {100 * self.sigma:g} %"


def pert_te(o: float, m: float, p: float) -> float:
    """PERT expected time (o + 4m + p)/6."""
    return (o + 4 * m + p) / 6.0
