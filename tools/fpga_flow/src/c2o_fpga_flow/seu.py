"""Configuration-memory upset budget of an SRAM-based FPGA and its scrubbing (S6 Ch 10-11).

All rates are per second, all times in seconds (SI, TOOL_MAP principle 5).

Upset rate (TOOL_MAP T17):     lambda = sigma_bit * N_bits * Phi
Essential upsets:              L_e = N_c * f_e * lambda_bit
Simplex design: functional interrupts are Poisson with rate L_e whatever the scrub
period; a readback or blind scrub repairs the upset at the next pass, so the mean
outage per upset is T/2 and the unavailability is U = L_e T / 2 (L_e T << 1).
TMR design in G independent voting partitions, essential bits spread evenly over
3G domain-partitions: a partition fails when a second domain of the same partition
is hit before the scrub repairs the first, rate L_e^2 T / (3 G) (first order).
These are the S6 Chapter 11 section 11.2.2 forms; the Monte Carlo below simulates the
same renewal process without the first-order step and is the second route.

Status: no published open benchmark reproduces the scrub-period laws; their results
carry the label "engineering estimate" (VALIDATION.md section 2).
"""
from __future__ import annotations

import math

import numpy as np

METHOD_STATUS = {
    "upset_rate": "closed form; per-bit cross section benchmarked against Sturesson et al. 2011",
    "simplex_unavailability": "engineering estimate",
    "tmr_failure_rate": "engineering estimate",
}


def upset_rate_per_bit(cross_section_m2: float, flux_m2_s: float) -> float:
    """lambda_bit = sigma_bit * Phi (cross section per bit, omnidirectional flux)."""
    return cross_section_m2 * flux_m2_s


def device_upset_rate(cross_section_m2: float, n_bits: float, flux_m2_s: float) -> float:
    """lambda = sigma_bit * N_bits * Phi, upsets per second in the whole memory."""
    return cross_section_m2 * n_bits * flux_m2_s


def cross_section_per_bit(cross_section_device: float, n_bits: float) -> float:
    """Saturation cross section per bit from a whole-device value (same area unit)."""
    return cross_section_device / n_bits


def essential_upset_rate(n_bits: float, essential_fraction: float, lam_bit: float) -> float:
    """L_e = N_c f_e lambda_bit (1/s)."""
    if not 0.0 <= essential_fraction <= 1.0:
        raise ValueError("essential fraction must lie in [0, 1]")
    return n_bits * essential_fraction * lam_bit


def p_at_least_one(rate: float, t: float) -> float:
    """1 - exp(-rate t), computed without cancellation."""
    return -math.expm1(-rate * t)


def simplex_unavailability(le: float, period: float) -> float:
    """U = L_e T / 2 (mean outage T/2 per essential upset)."""
    return le * period / 2.0


def tmr_failure_rate(le: float, period: float, partitions: int = 1) -> float:
    """Rate at which a TMR partition sees two domains corrupted inside one scrub period."""
    return le * le * period / (3.0 * partitions)


def p_tmr_defeat(le: float, period: float, partitions: int, t: float) -> float:
    return p_at_least_one(tmr_failure_rate(le, period, partitions), t)


def period_for_unavailability(le: float, target: float) -> float:
    """Longest scrub period that keeps U = L_e T / 2 at or below ``target``."""
    return 2.0 * target / le


def period_for_tmr(le: float, target_p: float, t: float, partitions: int = 1) -> float:
    """Longest scrub period for P(TMR defeated over t) = target_p (inverts p_tmr_defeat)."""
    return -math.log1p(-target_p) * 3.0 * partitions / (le * le * t)


def readback_time(n_bits: float, width_bits: int, clock_hz: float) -> float:
    """Time for one full pass over the configuration memory through a port."""
    return n_bits / (width_bits * clock_hz)


def port_duty(t_pass: float, period: float) -> float:
    return t_pass / period


def mc_tmr(le: float, period: float, partitions: int, horizon: float, runs: int,
           seed: int) -> float:
    """Monte Carlo of the TMR renewal model: probability of at least one two-domain
    coincidence in a partition within one scrub window over ``horizon`` seconds.

    Upsets: Poisson in time, uniform over 3G domain-partitions; a periodic scrub at
    k*T clears all corruption. Deterministic for a given ``seed`` (principle 12).
    """
    rng = np.random.default_rng(seed)
    fails = 0
    for _ in range(runs):
        n = rng.poisson(le * horizon)
        if n < 2:
            continue
        t = rng.uniform(0.0, horizon, n)
        part = rng.integers(0, partitions, n)
        dom = rng.integers(0, 3, n)
        key = np.floor(t / period).astype(np.int64) * partitions + part
        order = np.lexsort((dom, key))
        k_s, d_s = key[order], dom[order]
        if np.any((k_s[1:] == k_s[:-1]) & (d_s[1:] != d_s[:-1])):
            fails += 1
    return fails / runs


def mc_simplex_unavailability(le: float, period: float, horizon: float, seed: int) -> float:
    """Monte Carlo of the simplex outage: each upset lasts until the next k*T boundary
    (overlapping outages in one window counted once). Second route for U = L_e T/2."""
    rng = np.random.default_rng(seed)
    n = rng.poisson(le * horizon)
    t = np.sort(rng.uniform(0.0, horizon, n))
    win = np.floor(t / period)
    first = {}
    for ti, w in zip(t, win):
        first.setdefault(w, ti)
    down = sum((w + 1) * period - ti for w, ti in first.items())
    return down / horizon
