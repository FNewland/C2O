"""Euler-Bernoulli beams, columns and beam frequencies (TOOL_MAP T3 ``beam``).

All inputs SI. Closed forms:

* bending of uniform beams: simply supported, fixed-fixed, cantilever (point or uniform)
* Euler column P = pi^2 E I / (K L)^2 and the Johnson parabola below the transition
  slenderness sqrt(2 pi^2 E / sy); local buckling of a plate element (k = 0.43 for an
  outstanding flange)
* Euler-Bernoulli natural frequencies f = (beta L)^2 / (2 pi) sqrt(E I / (m L^4)),
  the shear-beam frequency 1/(2L) sqrt(G A / m) and their Dunkerley combination
"""
from __future__ import annotations

import math

# (beta L) of the first three modes (characteristic equations of Euler-Bernoulli beams)
BETA_L = {
    "fixed-fixed": (4.730040745, 7.853204624, 10.99560784),
    "free-free": (4.730040745, 7.853204624, 10.99560784),
    "pinned-pinned": (math.pi, 2 * math.pi, 3 * math.pi),
    "fixed-free": (1.875104069, 4.694091133, 7.854757438),
    "fixed-pinned": (3.926602312, 7.068582745, 10.21017612),
}
BC_ALIASES = {"fixed": "fixed-fixed", "clamped": "fixed-fixed", "pinned": "pinned-pinned",
              "simply_supported": "pinned-pinned", "cantilever": "fixed-free"}
# effective-length factor K of a column (theoretical values)
K_COLUMN = {"pinned-pinned": 1.0, "fixed-fixed": 0.5, "fixed-free": 2.0, "fixed-pinned": 0.6992}


def bc_name(bc: str) -> str:
    bc = BC_ALIASES.get(bc, bc)
    if bc not in BETA_L:
        raise KeyError(f"unknown boundary condition {bc!r}; use one of {sorted(BETA_L)} or {sorted(BC_ALIASES)}")
    return bc


# ------------------------------------------------------------------ bending
def bending(support: str, L: float, EI: float, W: float = 0.0, P: float = 0.0) -> dict:
    """Peak moment, shear and deflection of a uniform beam.

    ``W`` total uniformly distributed load (N), ``P`` point load (N) at midspan
    (simply supported, fixed) or at the tip (cantilever).
    """
    s = bc_name(support)
    if s == "pinned-pinned":
        M = W * L / 8 + P * L / 4
        V = W / 2 + P / 2
        d = 5 * W * L ** 3 / (384 * EI) + P * L ** 3 / (48 * EI)
    elif s == "fixed-fixed":
        M = W * L / 12 + P * L / 8          # end moment governs
        V = W / 2 + P / 2
        d = W * L ** 3 / (384 * EI) + P * L ** 3 / (192 * EI)
    elif s == "fixed-free":
        M = W * L / 2 + P * L
        V = W + P
        d = W * L ** 3 / (8 * EI) + P * L ** 3 / (3 * EI)
    else:
        raise ValueError(f"bending: support {support!r} not available")
    return dict(M_max=M, V_max=V, deflection=d)


def bending_stress(M: float, c: float, I: float) -> float:
    return M * c / I


# ------------------------------------------------------------------ columns
def transition_slenderness(E: float, sy: float) -> float:
    """Johnson-Euler tangency slenderness sqrt(2 pi^2 E / sy)."""
    return math.sqrt(2.0 * math.pi ** 2 * E / sy)


def euler_stress(E: float, slenderness: float) -> float:
    return math.pi ** 2 * E / slenderness ** 2


def johnson_stress(E: float, sy: float, slenderness: float) -> float:
    return sy - sy ** 2 / (4.0 * math.pi ** 2 * E) * slenderness ** 2


def euler_load(E: float, I: float, L: float, end: str = "pinned-pinned", K: float | None = None) -> float:
    """Euler critical load pi^2 E I / (K L)^2."""
    k = K if K is not None else K_COLUMN[bc_name(end)]
    return math.pi ** 2 * E * I / (k * L) ** 2


def column(E: float, sy: float, A: float, r: float, L: float, end: str = "pinned-pinned",
           K: float | None = None) -> dict:
    """Critical stress and load of a column: Euler above, Johnson below the transition."""
    k = K if K is not None else K_COLUMN[bc_name(end)]
    lam = k * L / r
    lt = transition_slenderness(E, sy)
    s_e, s_j = euler_stress(E, lam), johnson_stress(E, sy, lam)
    gov = "Euler" if lam >= lt else "Johnson"
    s = s_e if gov == "Euler" else s_j
    return dict(K=k, Le=k * L, slenderness=lam, transition=lt, sigma_euler=s_e, sigma_johnson=s_j,
                governing=gov, sigma_cr=s, P_cr=s * A)


def plate_buckling_stress(E: float, nu: float, b_over_t: float, k: float = 0.43) -> float:
    """Elastic local buckling k pi^2 E / (12 (1 - nu^2)) (t/b)^2 (k 0.43: one edge free)."""
    return k * math.pi ** 2 * E / (12.0 * (1.0 - nu ** 2)) / b_over_t ** 2


# ------------------------------------------------------------------ frequencies
def bending_frequency(EI: float, m_per_length: float, L: float, bc: str = "fixed-fixed",
                      mode: int = 1) -> float:
    """Euler-Bernoulli natural frequency (Hz) of a uniform beam."""
    bl = BETA_L[bc_name(bc)][mode - 1]
    return bl ** 2 / (2.0 * math.pi) * math.sqrt(EI / (m_per_length * L ** 4))


def shear_frequency(GA: float, m_per_length: float, L: float, mode: int = 1) -> float:
    """Shear beam (string analogue) with both ends held in translation: n/(2L) sqrt(GA/m)."""
    return mode / (2.0 * L) * math.sqrt(GA / m_per_length)


def dunkerley(*freqs: float) -> float:
    """Dunkerley combination 1/f^2 = sum 1/f_i^2 (a lower bound for the first mode)."""
    return 1.0 / math.sqrt(sum(1.0 / f ** 2 for f in freqs))


def bench_euler_load(E: float, b: float, h: float, L: float, end: str) -> float:
    """Benchmark wrapper: Euler load of a solid rectangle b x h buckling across h."""
    return euler_load(E, b * h ** 3 / 12.0, L, end)


def bench_bending_frequency(E: float, rho: float, b: float, h: float, L: float, bc: str) -> float:
    """Benchmark wrapper: first bending frequency of a solid rectangle b x h bending across h."""
    return bending_frequency(E * b * h ** 3 / 12.0, rho * b * h, L, bc)
