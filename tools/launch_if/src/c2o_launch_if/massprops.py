"""Mass properties for the launch interface: CG, CG shifts, CG box use, tip-off.

All inputs and outputs are SI (kg, m, kg m^2, m/s, rad/s).

* :func:`composite_cg` - CG of point masses (negative masses for holes or for
  removed items), the moment-sum formula sum(m r) / sum(m).
* :func:`cg_after_removal` - CG after taking a mass away (dry CG from wet).
* :func:`cg_shift` - CG shift of moving one item: m d / M.
* :func:`box_use` - |cg_i| / box_i per axis, with an axis map from the spacecraft
  body frame to the dispenser frame.
* :func:`box_inertia` - principal inertia of a uniform box, the check on a
  configured stowed inertia.
* :func:`tipoff_rate` - upper bound on the tip-off rate when the whole ejection
  impulse acts through a CG offset: omega = I^-1 (e x m v z_hat). The closed
  form for a diagonal inertia, m v e / I, is the second route
  (:func:`tipoff_rate_closed_form`). This is an **engineering estimate**: no open
  published case was found to benchmark it (README, VALIDATION.md).
"""
from __future__ import annotations

import math
from typing import Iterable, Sequence

import numpy as np

AXES = ("x", "y", "z")


def composite_cg(parts: Iterable[tuple[float, Sequence[float]]]) -> tuple[float, tuple[float, float, float]]:
    """Total mass and CG of ``(mass, (x, y, z))`` parts. Negative masses are allowed."""
    m_tot, mom = 0.0, [0.0, 0.0, 0.0]
    for m, r in parts:
        m_tot += float(m)
        for i in range(3):
            mom[i] += float(m) * float(r[i])
    if m_tot == 0:
        raise ValueError("total mass is zero")
    return m_tot, tuple(c / m_tot for c in mom)


def cg_after_removal(mass: float, cg: Sequence[float], m_removed: float,
                     r_removed: Sequence[float]) -> tuple[float, tuple[float, float, float]]:
    """Mass and CG after removing ``m_removed`` located at ``r_removed``."""
    return composite_cg([(mass, cg), (-m_removed, r_removed)])


def cg_shift(m_moved: float, displacement: Sequence[float] | float, mass: float):
    """CG shift of moving ``m_moved`` by ``displacement`` inside a body of mass ``mass``."""
    if isinstance(displacement, (int, float)):
        return m_moved * float(displacement) / mass
    return tuple(m_moved * float(d) / mass for d in displacement)


def map_axes(vec: Sequence[float], axis_map: dict[str, str] | None) -> dict[str, float]:
    """Spacecraft components -> dispenser axes. ``axis_map`` maps a spacecraft axis
    (``x``) to the dispenser axis it lies along (``y``); identity when None."""
    amap = axis_map or {a: a for a in AXES}
    if sorted(amap) != list(AXES) or sorted(amap.values()) != list(AXES):
        raise ValueError(f"axis_map must be a permutation of x, y, z: {amap}")
    return {amap[a]: float(vec[i]) for i, a in enumerate(AXES)}


def box_use(cg: Sequence[float], box: dict[str, float],
            axis_map: dict[str, str] | None = None) -> dict[str, float]:
    """Fraction of the CG box used per spacecraft axis (|cg| / allowance)."""
    amap = axis_map or {a: a for a in AXES}
    return {a: abs(float(cg[i])) / float(box[amap[a]]) for i, a in enumerate(AXES)}


def box_inertia(mass: float, dims: Sequence[float]) -> tuple[float, float, float]:
    """Principal inertia of a uniform rectangular box about its centre."""
    a, b, c = (float(x) for x in dims)
    return (mass / 12 * (b * b + c * c), mass / 12 * (a * a + c * c), mass / 12 * (a * a + b * b))


def tipoff_rate(mass: float, velocity: float, offset: Sequence[float],
                inertia: Sequence[Sequence[float]], axis: int = 2) -> np.ndarray:
    """Body rate (rad/s) if the whole ejection impulse m v along ``axis`` acts through the
    CG offset ``offset`` (the vector from the CG to the line of the impulse, in m).

    Angular impulse L = e x (m v a_hat); omega = I^-1 L (full tensor solve).
    """
    a_hat = np.zeros(3)
    a_hat[axis] = 1.0
    e = np.asarray(offset, dtype=float).copy()
    e[axis] = 0.0                                    # an offset along the impulse makes no torque
    L = np.cross(e, mass * velocity * a_hat)
    return np.linalg.solve(np.asarray(inertia, dtype=float), L)


def tipoff_rate_closed_form(mass: float, velocity: float, offset_m: float, i_axis: float) -> float:
    """Second route for a diagonal inertia: |omega| = m v e / I about the axis normal to e."""
    return mass * velocity * offset_m / i_axis


def guided_fraction(rate_limit: float, unguided_rate: float) -> float:
    """Fraction of the impulse that may act after rail release for the rate to stay at the limit."""
    return rate_limit / unguided_rate if unguided_rate else math.inf


def angular_momentum(i_axis: float, rate: float) -> float:
    return i_axis * rate
