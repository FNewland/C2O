"""Closed forms the FE results are checked against (the independent routes of principle 7).

Plate and beam frequencies come from the T3 hand tool ``c2o_struct`` (the same functions a
volume uses before FE); the few closed forms that T3 does not hold are written out here.
"""
from __future__ import annotations

import math

from c2o_struct import beam as _beam
from c2o_struct import plate as _plate

BETA_CANTILEVER = (1.875104069, 4.694091133, 7.854757438)


def plate_rigidity(E: float, t: float, nu: float) -> float:
    return _plate.rigidity(E, t, nu)


def ssss_plate(a: float, b: float, E: float, t: float, nu: float, rho_h: float, m=1, n=1) -> float:
    """Navier SSSS plate frequency (Hz), Leissa NASA SP-160 Eq. 4.20."""
    return _plate.ssss_frequency(a, b, _plate.rigidity(E, t, nu), rho_h, m, n)


def cccc_plate_fd(a: float, b: float, E: float, t: float, nu: float, rho_h: float) -> float:
    """Clamped plate first frequency by the T3 finite-difference route (Richardson value)."""
    return _plate.fd_study(a, b, _plate.rigidity(E, t, nu), rho_h, "CCCC")["richardson"]


def cantilever(L: float, b: float, t: float, E: float, rho: float, P: float = 1.0) -> dict:
    """Euler-Bernoulli cantilever of a b x t rectangle bending across t: tip deflection under
    a tip load P, the first two bending frequencies and the first stiff-axis frequency."""
    EI, EI2, mpl = E * b * t ** 3 / 12, E * t * b ** 3 / 12, rho * b * t
    return {"tip_defl_m": P * L ** 3 / (3 * EI),
            "f1_Hz": _beam.bending_frequency(EI, mpl, L, "fixed-free", 1),
            "f2_Hz": _beam.bending_frequency(EI, mpl, L, "fixed-free", 2),
            "f1_stiff_Hz": _beam.bending_frequency(EI2, mpl, L, "fixed-free", 1)}


def cantilever_root_stress_ip(L: float, b: float, t: float, P: float, n_el: int) -> float:
    """Largest bending stress at the Gauss points of the root element of a cantilever strip
    meshed with ``n_el`` quadratic shells (expanded by CalculiX to C3D20R, 2 x 2 x 2 reduced
    integration at +-1/sqrt(3)): sigma = P (L - x_ip) z_ip / I."""
    g = 1 / math.sqrt(3)
    h = L / n_el
    x_ip = h / 2 * (1 - g)
    z_ip = t / 2 * g
    return P * (L - x_ip) * z_ip / (b * t ** 3 / 12)


def sdof_peak_transmissibility(q: float) -> float:
    """Peak |H| of absolute acceleration of a base-excited SDOF: sqrt(1 + 4 z^2) / (2 z) at
    r = 1 (z = 1/(2Q)); the exact maximum is slightly higher and is found numerically."""
    z = 1 / (2 * q)
    return math.sqrt(1 + 4 * z * z) / (2 * z)


def ribbed_plate(pitch: float, skin_t: float, rib_w: float, rib_h: float, E: float, nu: float,
                 t_eq: float) -> dict:
    """Stress recovery for a ribbed plate modelled as a bending-equivalent shell of thickness
    ``t_eq``: per rib strip the neutral axis, second moment and rib-tip distance; the factor
    sigma_rib / sigma_shell_surface = t_eq^2 c / (6 I_w), I_w the second moment per width."""
    A1, y1 = pitch * skin_t, skin_t / 2
    A2, y2 = rib_w * rib_h, skin_t + rib_h / 2
    yb = (A1 * y1 + A2 * y2) / (A1 + A2)
    I = pitch * skin_t ** 3 / 12 + A1 * (y1 - yb) ** 2 + rib_w * rib_h ** 3 / 12 + A2 * (y2 - yb) ** 2
    c = skin_t + rib_h - yb
    Iw = I / pitch
    return {"neutral_axis_m": yb, "I_strip_m4": I, "c_m": c, "Iw_m3": Iw, "t_eq_m": t_eq,
            "factor": t_eq ** 2 * c / (6 * Iw), "D_ribbed_Nm": E * Iw / (1 - nu ** 2)}


def bending_equivalent_thickness(D: float, E: float, nu: float) -> float:
    """t with E t^3 / (12 (1 - nu^2)) = D."""
    return (12 * D * (1 - nu ** 2) / E) ** (1 / 3)
