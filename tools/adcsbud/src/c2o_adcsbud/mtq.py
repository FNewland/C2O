"""Magnetorquer sizing and momentum dumping.

* authority: |m| |B| over the field range seen on the orbit (T = m x B, so only the
  component of the stored momentum perpendicular to B can be removed at an instant);
* dipole needed to balance a disturbance torque: D = T / B (SMAD-style sizing, with a
  margin factor the user chooses);
* dipole needed to remove a secular momentum per orbit: D = H_orbit / (P B eta), eta the
  fraction of the orbit the rods can act usefully (SpaceCDF Phase A uses eta = 0.1);
* instantaneous dump time H / (m B): a lower bound only (books/S4 H5);
* cross-product desaturation gain k against the field sweep rate 2n (books/S4 H5, B3).
"""
from __future__ import annotations

import math


def torque_range(m_max: float, b_min: float, b_max: float) -> tuple[float, float]:
    """(min, max) magnetorquer torque m B over the field range, N m."""
    return m_max * b_min, m_max * b_max


def dipole_needed(torque: float, b: float, margin: float = 1.0) -> float:
    """Dipole that balances ``torque`` in a field ``b``: D = margin T / B, A m^2."""
    return margin * torque / b


def dipole_for_momentum(h_per_orbit: float, period: float, b: float, efficiency: float = 1.0) -> float:
    """Dipole that removes ``h_per_orbit`` within one orbit: H / (P B eta), A m^2."""
    return h_per_orbit / (period * b * efficiency)


def dump_time_lower_bound(h: float, m_max: float, b: float) -> float:
    """Time to remove ``h`` if the whole rod torque m B acted along h, s (a lower bound)."""
    return h / (m_max * b)


def desat_gain_ratio(k_per_s: float, n_rad_s: float) -> float:
    """Cross-product law gain k against the field sweep rate 2n (1 = matched)."""
    return k_per_s / (2.0 * n_rad_s)


__all__ = ["torque_range", "dipole_needed", "dipole_for_momentum", "dump_time_lower_bound",
           "desat_gain_ratio"]
