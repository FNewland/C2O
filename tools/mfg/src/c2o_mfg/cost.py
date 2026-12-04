"""Cost roll-up with uncertainty.

Inputs: the cost lines of a BOM (recurring = quantity x unit cost, fully
correlated within a line; NRE once per part number) and any non-hardware WBS
lines (software, AIT, PM/SE/PA, launch, ground, operations), each with a
distribution from :mod:`c2o_mfg.dist`.

Two routes for every result:

* Monte Carlo with a recorded seed (TOOL_MAP principle 12). Lines are
  independent by default and are drawn in file order with the same numpy calls
  as D2's ``00_baseline_check.py``, so D2's seed reproduces D2's P50/P80. With
  ``correlation: rho`` the lines are joined by an equicorrelated Gaussian copula.
* Method of moments: mean = sum of line means, variance = sum of variances
  plus rho times the cross terms; percentiles from the normal approximation.
  The two routes agree within the skewness of the lognormal lines; the test
  suite checks the Monte Carlo mean and standard deviation against the moments.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy import stats

from .dist import Dist


@dataclass
class CostLine:
    name: str
    dist: Dist
    basis: str = ""
    wbs: str = ""
    qty: float = 1.0


@dataclass
class CostResult:
    lines: list[CostLine]
    point: float
    mean: float
    sd: float
    mc_mean: float
    mc_sd: float
    percentiles: dict[int, float]
    normal_percentiles: dict[int, float]
    point_percentile: float
    draws: int
    seed: int
    rho: float
    samples: np.ndarray | None = None

    def to_dict(self) -> dict:
        return {"point": self.point, "mean_moments": self.mean, "sd_moments": self.sd,
                "mc_mean": self.mc_mean, "mc_sd": self.mc_sd,
                "percentiles": {f"P{k}": v for k, v in self.percentiles.items()},
                "normal_approx": {f"P{k}": v for k, v in self.normal_percentiles.items()},
                "point_percentile": self.point_percentile, "draws": self.draws, "seed": self.seed,
                "rho": self.rho,
                "lines": [{"name": c.name, "dist": c.dist.describe(), "point": c.dist.est,
                           "mean": c.dist.mean(), "sd": c.dist.sd(), "wbs": c.wbs, "basis": c.basis,
                           "variance_share": (c.dist.sd() ** 2 / sum(x.dist.sd() ** 2 for x in self.lines))
                           if any(x.dist.sd() for x in self.lines) else 0.0}
                          for c in self.lines]}


def moments(lines: list[CostLine], rho: float = 0.0) -> tuple[float, float]:
    mu = sum(c.dist.mean() for c in lines)
    s = [c.dist.sd() for c in lines]
    var = sum(x * x for x in s) + rho * (sum(s) ** 2 - sum(x * x for x in s))
    return mu, math.sqrt(var)


def simulate(lines: list[CostLine], draws: int = 200_000, seed: int = 20261201, rho: float = 0.0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    tot = np.zeros(draws)
    if rho == 0.0:
        for c in lines:
            tot += c.dist.sample(rng, draws)
        return tot
    if not 0.0 <= rho < 1.0:
        raise ValueError("correlation must be in [0, 1)")
    common = rng.standard_normal(draws)
    for c in lines:
        z = math.sqrt(rho) * common + math.sqrt(1 - rho) * rng.standard_normal(draws)
        u = np.clip(stats.norm.cdf(z), 1e-12, 1 - 1e-12)
        tot += c.dist.cdf_u_to_x(u)
    return tot


def rollup(lines: list[CostLine], draws: int = 200_000, seed: int = 20261201, rho: float = 0.0,
           percentiles=(50, 70, 80), keep_samples: bool = False) -> CostResult:
    tot = simulate(lines, draws, seed, rho)
    point = sum(c.dist.est for c in lines)
    mu, sd = moments(lines, rho)
    pct = {int(p): float(np.percentile(tot, p)) for p in percentiles}
    npct = {int(p): float(mu + stats.norm.ppf(p / 100) * sd) for p in percentiles}
    return CostResult(lines, point, mu, sd, float(tot.mean()), float(tot.std(ddof=1)), pct, npct,
                      float((tot <= point).mean() * 100), draws, seed, rho, tot if keep_samples else None)


def lines_from_bom(bom, wbs_level: int = 1) -> list[CostLine]:
    """Cost lines of a BOM, labelled with the level-``wbs_level`` assembly they sit under."""
    top_of: dict[str, str] = {}
    for r in bom.explode():
        path = r["path"]
        top_of.setdefault(r["pn"], path[wbs_level] if len(path) > wbs_level else path[-1])
    return [CostLine(c["name"], c["dist"], basis=bom.parts[c["pn"]].basis, wbs=top_of.get(c["pn"], ""),
                     qty=c["qty"]) for c in bom.cost_lines()]
