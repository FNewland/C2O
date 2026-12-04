"""Triple modular redundancy: reliability, voters, common cause, partitioning, overhead.

R_TMR = 3 R^2 - 2 R^3 (perfect voter, independent modules), the form of
Lyons and Vanderkulk (1962), Eq. (1). With module reliability R = exp(-lambda t):
crossover with simplex at R = 1/2, t = ln 2 / lambda; MTTF_TMR = 5 / (6 lambda).
Partitioned TMR of m modules with voter reliability R_v per module (Lyons and
Vanderkulk Eq. (7)): R = (3 R_v^2 R_0^(2/m) - 2 R_v^3 R_0^(3/m))^m.
Common cause (beta factor): a fraction beta of each module's rate fails all three.
Register-level TMR with voting every clock: 3 lambda^2 / f_clk per bit.
"""
from __future__ import annotations

import math

import numpy as np

METHOD_STATUS = {"r_tmr": "validated (Lyons and Vanderkulk 1962)",
                 "r_tmr_partitioned": "validated (Lyons and Vanderkulk 1962)"}


def r_simplex(lam: float, t: float) -> float:
    return math.exp(-lam * t)


def r_tmr(r: float) -> float:
    """2-out-of-3 with a perfect voter."""
    return 3.0 * r * r - 2.0 * r ** 3


def r_tmr_time(lam: float, t: float, lam_voter: float = 0.0, beta: float = 0.0) -> float:
    """TMR of modules with rate lam over t, voter rate lam_voter in series, and a
    common-cause fraction beta of lam that fails all modules at once."""
    ri = math.exp(-(1.0 - beta) * lam * t)
    return r_tmr(ri) * math.exp(-beta * lam * t) * math.exp(-lam_voter * t)


def r_tmr_partitioned(r0: float, m: int, r_voter: float = 1.0) -> float:
    """TMR of a computer split into m modules (Lyons and Vanderkulk 1962, Eq. 7)."""
    rm = r0 ** (1.0 / m)
    return (3.0 * r_voter ** 2 * rm * rm - 2.0 * r_voter ** 3 * rm ** 3) ** m


def optimum_partitions(r0: float, r_voter: float, m_max: int = 100_000) -> tuple[int, float]:
    """Number of modules that maximises r_tmr_partitioned, by direct search."""
    best_m, best_r = 1, r_tmr_partitioned(r0, 1, r_voter)
    for m in range(2, m_max + 1):
        r = r_tmr_partitioned(r0, m, r_voter)
        if r > best_r:
            best_m, best_r = m, r
        elif m > 2 * best_m + 10:
            break
    return best_m, best_r


def partitions_for(r0: float, target: float, r_voter: float = 1.0, m_max: int = 100_000) -> int | None:
    """Smallest m with r_tmr_partitioned >= target (None if never reached)."""
    for m in range(1, m_max + 1):
        if r_tmr_partitioned(r0, m, r_voter) >= target:
            return m
    return None


def crossover_time(lam: float) -> float:
    """Mission time after which TMR is less reliable than simplex: R = 1/2."""
    return math.log(2.0) / lam


def mttf_simplex(lam: float) -> float:
    return 1.0 / lam


def mttf_tmr(lam: float) -> float:
    """integral of 3 e^{-2 lam t} - 2 e^{-3 lam t} dt = 3/(2 lam) - 2/(3 lam) = 5/(6 lam)."""
    return 5.0 / (6.0 * lam)


def voter_break_even_rate(lam: float, t: float) -> float:
    """Voter failure rate at which TMR with a voter equals simplex over t."""
    return (math.log(r_tmr(r_simplex(lam, t))) + lam * t) / t


def register_fail_rate(lam_bit: float, clock_hz: float) -> float:
    """Per-bit failure rate of a register voted (and refreshed) every clock: 3 lambda^2 T_clk."""
    return 3.0 * lam_bit * lam_bit / clock_hz


def p_upset(lam: float, t: float) -> float:
    return -math.expm1(-lam * t)


def mc_tmr_reliability(lam: float, t: float, runs: int, seed: int, lam_voter: float = 0.0,
                       beta: float = 0.0) -> float:
    """Monte Carlo of three modules and a voter: exponential lifetimes, a common-cause
    shock process; the system survives when at least two modules and the voter do."""
    rng = np.random.default_rng(seed)
    li = (1.0 - beta) * lam
    life = rng.exponential(1.0 / li, size=(runs, 3)) if li > 0 else np.full((runs, 3), np.inf)
    alive = (life > t).sum(axis=1) >= 2
    if beta > 0:
        alive &= rng.exponential(1.0 / (beta * lam), size=runs) > t
    if lam_voter > 0:
        alive &= rng.exponential(1.0 / lam_voter, size=runs) > t
    return float(alive.mean())


# ---------------------------------------------------------------- hardware overhead
def overhead(tmr: dict, simplex: dict) -> dict:
    """Ratios of resource counts (keys present in both, simplex count > 0)."""
    return {k: tmr[k] / simplex[k] for k in simplex if simplex.get(k) and k in tmr}


def structural_estimate(simplex: dict, width: int, kind: str) -> dict:
    """Expected iCE40 counts of a TMR counter from its simplex counts (S6 WE11.2):
    local TMR = 3 registers, one voter LUT per bit, shared incrementer; global TMR
    = three domains each with voter and incrementer plus an output voter."""
    if kind == "local":
        return {"ff": 3 * width, "lut4": simplex["lut4"] + width, "carry": simplex["carry"]}
    if kind == "global":
        return {"ff": 3 * width, "lut4": 3 * simplex["lut4"] + 4 * width,
                "carry": 3 * simplex["carry"]}
    raise ValueError("kind must be 'local' or 'global'")
