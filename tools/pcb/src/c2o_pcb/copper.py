"""Copper conductors on a board: resistivity, traces, planes and plated vias.

Resistivity follows the International Annealed Copper Standard as NBS Handbook 100 (1966)
states it: 0.017 241 ohm mm^2/m at 20 degC (1/58 exactly), temperature coefficient 0.00393 /K
at 20 degC. Electrodeposited board copper is usually a few per cent more resistive than
annealed wire copper; ``rho_factor`` in every function lets a case raise it (Brooks and Adam
2019 quote 1.68e-8 for plated and 1.72e-8 ohm m for rolled copper).

All lengths in m, temperatures in K, resistances in ohm.
"""
from __future__ import annotations

import math

RHO_IACS_20C = 0.017241e-6          # ohm m (NBS Handbook 100: 0.017 241 ohm mm^2/m at 20 degC)
ALPHA_20C = 0.00393                 # 1/K at 20 degC (NBS Handbook 100)
T20 = 293.15
K_COPPER = 390.0                    # W/m/K, typical electrodeposited copper [engineering value]
MU0 = 4e-7 * math.pi


def resistivity(t_k: float = T20, rho_factor: float = 1.0) -> float:
    """Copper resistivity at temperature ``t_k`` (linear in T, IACS, NBS HB 100)."""
    return RHO_IACS_20C * rho_factor * (1.0 + ALPHA_20C * (t_k - T20))


def sheet_resistance(thickness_m: float, t_k: float = T20, rho_factor: float = 1.0) -> float:
    """Ohm per square of a copper layer."""
    if thickness_m <= 0:
        raise ValueError("thickness must be positive")
    return resistivity(t_k, rho_factor) / thickness_m


def trace_resistance(length_m: float, width_m: float, thickness_m: float, t_k: float = T20,
                     rho_factor: float = 1.0) -> float:
    """DC resistance of a rectangular trace, R = rho L / (w t)."""
    if width_m <= 0 or thickness_m <= 0:
        raise ValueError("width and thickness must be positive")
    return resistivity(t_k, rho_factor) * length_m / (width_m * thickness_m)


def via_barrel_area(hole_m: float, plating_m: float, hole: str = "finished") -> float:
    """Copper cross-section of a plated barrel.

    ``hole="finished"`` (default): ``hole_m`` is the finished hole, as KiCad's via "drill"
    field and the S6 Ch. 13 problem 13.3 use it; the copper ring runs from d/2 to d/2 + t,
    A = pi t (d + t). ``hole="drilled"``: ``hole_m`` is the drilled hole and plating grows
    inwards, A = pi t (d - t).
    """
    if plating_m <= 0:
        raise ValueError("plating must be positive")
    if hole == "finished":
        return math.pi * plating_m * (hole_m + plating_m)
    if hole == "drilled":
        if 2 * plating_m >= hole_m:
            raise ValueError("plating must be less than half the drilled diameter")
        return math.pi * plating_m * (hole_m - plating_m)
    raise ValueError("hole must be 'finished' or 'drilled'")


def via_resistance(hole_m: float, plating_m: float, length_m: float, t_k: float = T20,
                   rho_factor: float = 1.0, hole: str = "finished") -> float:
    """DC resistance of one plated via barrel (pads and plane connections not included)."""
    return resistivity(t_k, rho_factor) * length_m / via_barrel_area(hole_m, plating_m, hole)


def via_thermal_resistance(hole_m: float, plating_m: float, length_m: float,
                           k_cu: float = K_COPPER, fill_k: float = 0.0,
                           hole: str = "finished") -> float:
    """Thermal resistance (K/W) of one via barrel along its axis, optionally filled.

    R = L / (k_cu A_cu + k_fill A_fill). Conduction only; the board around it is ignored,
    which is conservative for a via field under a part.
    """
    a_cu = via_barrel_area(hole_m, plating_m, hole)
    inner = hole_m if hole == "finished" else hole_m - 2 * plating_m
    a_fill = math.pi / 4.0 * inner ** 2
    return length_m / (k_cu * a_cu + fill_k * a_fill)


def vias_needed(current_a: float, max_drop_v: float, hole_m: float, plating_m: float,
                length_m: float, t_k: float = T20, hole: str = "finished") -> int:
    """Smallest number of vias in parallel that keeps the barrel drop at or below the limit."""
    r = via_resistance(hole_m, plating_m, length_m, t_k, hole=hole)
    return max(1, math.ceil(current_a * r / max_drop_v - 1e-12))


def skin_depth(freq_hz: float, t_k: float = T20) -> float:
    """Skin depth delta = sqrt(rho / (pi f mu0)) (non-magnetic copper)."""
    return math.sqrt(resistivity(t_k) / (math.pi * freq_hz * MU0))


def drop_and_loss(current_a: float, resistance_ohm: float) -> tuple[float, float]:
    """(voltage drop V, dissipated power W)."""
    return current_a * resistance_ohm, current_a ** 2 * resistance_ohm
