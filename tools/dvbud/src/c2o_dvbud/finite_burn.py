"""Finite-burn loss estimate for a burn spread over an arc of a circular orbit.

A burn of duration t on an orbit of mean motion n covers the arc theta = n t. With the thrust
held fixed in inertial space along the mid-arc velocity ("inertial" law), the semi-major-axis
change is the impulsive one times sinc = sin(theta/2)/(theta/2) ~ 1 - theta^2/24. With the
thrust along the instantaneous velocity ("tracking" law) there is no loss in a. The change of
the eccentricity vector of any burn spread over the arc is reduced by the same sinc, so a
perigee-lowering burn moves the perigee by Delta r_p = -(2 a dv/v)(1 + sinc) instead of the
impulsive -4 a dv/v, and loses (1 - sinc)/2 ~ theta^2/48.

These are the closed forms of books/S5 Ch 9 (ch09_finite_burn.py); the tests check them
against a Cowell integration with thrust and mass flow (the book's numerical route).
"""
from __future__ import annotations

import math


def arc(t: float, n: float) -> float:
    """Arc swept during a burn of duration t, rad."""
    return n * t


def sinc_half(theta: float) -> float:
    """sin(theta/2)/(theta/2), 1 at theta = 0."""
    x = 0.5 * theta
    return 1.0 if x == 0 else math.sin(x) / x


def sma_loss_fraction(theta: float, law: str = "inertial") -> float:
    """Fraction of the impulsive Delta a that a finite burn does not deliver."""
    if law == "tracking":
        return 0.0
    if law == "inertial":
        return 1.0 - sinc_half(theta)
    raise ValueError("law is 'inertial' or 'tracking'")


def perigee_lowering_loss_fraction(theta: float) -> float:
    """Fraction of the impulsive perigee change lost by a burn spread over theta (any law
    that keeps the thrust tangential or inertially fixed at mid-arc): (1 - sinc)/2."""
    return 0.5 * (1.0 - sinc_half(theta))


def loss(dv: float, t: float, n: float, kind: str = "sma", law: str = "inertial") -> dict:
    """Finite-burn loss estimate of one burn.

    ``kind`` "sma" (orbit raise/lower: effect on a) or "perigee" (apsis change: effect on the
    opposite apsis). Returns the arc, the loss fraction and the dv-equivalent loss (the extra
    dv that would restore the impulsive effect, to first order).
    """
    theta = arc(t, n)
    frac = sma_loss_fraction(theta, law) if kind == "sma" else perigee_lowering_loss_fraction(theta)
    return {"arc_deg": math.degrees(theta), "loss_fraction": frac, "dv_equivalent": frac * dv,
            "theta2_estimate": theta ** 2 / (24.0 if kind == "sma" else 48.0) if (kind != "sma" or law == "inertial") else 0.0}
