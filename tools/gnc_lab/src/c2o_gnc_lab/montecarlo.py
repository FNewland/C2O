"""Seeded Monte Carlo campaigns (TOOL_MAP principle 12: no hidden seeds).

A campaign has one master seed. Each run gets its own child seed from numpy's
``SeedSequence(master).spawn(n)``, recorded in the output, so any single run can be repeated
alone (``run_one(seed=child)``) and the campaign is identical on every machine.

Statistics: mean, standard deviation, minimum, maximum and empirical percentiles; for a
percentile p the number of runs needed so that at least one sample is expected beyond it is
reported (``n_for_percentile``), so a 99.73 % figure from 50 runs is flagged as an
extrapolation rather than a measurement (books/S4 Chapter 13, sample sizes).
"""
from __future__ import annotations

import math
from typing import Callable

import numpy as np


def child_seeds(master: int, n: int) -> list[int]:
    return [int(s.generate_state(1)[0]) for s in np.random.SeedSequence(master).spawn(n)]


def campaign(run_one: Callable[[int, np.random.Generator], dict], n: int, master_seed: int) -> dict:
    """Call ``run_one(seed, rng)`` for n child seeds; returns the runs and their seeds."""
    seeds = child_seeds(master_seed, n)
    runs = []
    for s in seeds:
        out = run_one(s, np.random.default_rng(s))
        out = dict(out)
        out["seed"] = s
        runs.append(out)
    return {"master_seed": master_seed, "n": n, "seeds": seeds, "runs": runs}


def n_for_percentile(p: float) -> int:
    """Runs needed for one expected sample beyond the p-th percentile (p in %)."""
    return int(math.ceil(1.0 / (1.0 - p / 100.0)))


def summary(values, percentiles=(50.0, 95.0, 99.73)) -> dict:
    v = np.asarray(values, float)
    out = {"n": int(v.size), "mean": float(v.mean()), "std": float(v.std(ddof=1)) if v.size > 1 else 0.0,
           "min": float(v.min()), "max": float(v.max())}
    for p in percentiles:
        out[f"p{p:g}"] = float(np.percentile(v, p))
        out[f"p{p:g}_extrapolated"] = v.size < n_for_percentile(p)
    return out


def binomial_upper(failures: int, n: int, confidence: float = 0.95) -> float:
    """One-sided upper bound on a failure probability (Clopper-Pearson)."""
    from scipy.stats import beta
    if failures >= n:
        return 1.0
    return float(beta.ppf(confidence, failures + 1, n - failures))


def runs_for_success_rate(rate: float, confidence: float = 0.95) -> int:
    """Zero-failure runs needed to show success probability >= rate (n = ln(1-C)/ln(rate))."""
    return int(math.ceil(math.log(1.0 - confidence) / math.log(rate)))
