"""Rest-to-rest slews about one axis.

* bang-bang (torque limited): t = 2 sqrt(theta I / T), peak rate sqrt(theta T / I),
  peak momentum I omega_peak;
* torque for a given time: T = 4 theta I / t^2 (the same relation solved for T);
* rate limited (trapezoid): if theta >= I omega_max^2 / T the slew coasts at omega_max and
  t = theta / omega_max + I omega_max / T; otherwise it is bang-bang;
* the momentum the wheels must hold during the slew is I omega_peak (books/S4 WE6.3).

:func:`simulate` integrates the double integrator with the same switching law (second route).
"""
from __future__ import annotations

import math
from dataclasses import dataclass


def bang_bang_time(theta: float, inertia: float, torque: float) -> float:
    return 2.0 * math.sqrt(abs(theta) * inertia / torque)


def bang_bang_torque(theta: float, inertia: float, t: float) -> float:
    return 4.0 * abs(theta) * inertia / t ** 2


@dataclass
class Slew:
    theta: float
    inertia: float
    torque: float
    rate_max: float | None
    time_s: float
    peak_rate: float
    peak_momentum: float
    accel_time_s: float
    rate_limited: bool

    def to_dict(self) -> dict:
        return {"theta_deg": math.degrees(self.theta), "inertia_kgm2": self.inertia,
                "torque_Nm": self.torque, "rate_max_deg_s": None if self.rate_max is None else
                math.degrees(self.rate_max), "time_s": self.time_s,
                "peak_rate_deg_s": math.degrees(self.peak_rate), "peak_momentum_Nms": self.peak_momentum,
                "accel_time_s": self.accel_time_s, "rate_limited": self.rate_limited}


def slew(theta: float, inertia: float, torque: float, rate_max: float | None = None) -> Slew:
    """Rest-to-rest slew, bang-bang or trapezoidal when ``rate_max`` binds."""
    th = abs(theta)
    w_bb = math.sqrt(th * torque / inertia)
    if rate_max is None or w_bb <= rate_max:
        t = bang_bang_time(th, inertia, torque)
        return Slew(theta, inertia, torque, rate_max, t, w_bb, inertia * w_bb, t / 2, False)
    ta = inertia * rate_max / torque
    t = th / rate_max + ta
    return Slew(theta, inertia, torque, rate_max, t, rate_max, inertia * rate_max, ta, True)


def slew_table(thetas, inertia: float, torques, rate_max: float | None = None) -> list[dict]:
    """Slew time against torque (and angle): the table TOOL_MAP asks for."""
    return [slew(th, inertia, T, rate_max).to_dict() for th in thetas for T in torques]


def simulate(theta: float, inertia: float, torque: float, rate_max: float | None = None,
             rtol: float = 1e-10) -> float:
    """Numerical rest-to-rest time of the same law, s (second route to :func:`slew`).

    Integrates theta'' = u T / I with scipy ``solve_ivp`` and event detection: accelerate
    (u = +1) until the rate limit (then coast, u = 0) or the braking surface
    theta_togo = w^2 / (2 a) is reached, then brake (u = -1) until w = 0.
    """
    from scipy.integrate import solve_ivp
    th, a = abs(theta), torque / inertia
    t0, y = 0.0, [0.0, 0.0]

    def brake_surface(t, y):
        return (th - y[0]) - y[1] ** 2 / (2 * a)
    brake_surface.terminal, brake_surface.direction = True, -1

    def at_limit(t, y):
        return y[1] - (rate_max if rate_max is not None else math.inf)
    at_limit.terminal, at_limit.direction = True, 1

    def stopped(t, y):
        return y[1]
    stopped.terminal, stopped.direction = True, -1

    big = 10 * (2 * math.sqrt(th / a) + (th / rate_max if rate_max else 0.0)) + 1.0
    s1 = solve_ivp(lambda t, y: [y[1], a], (t0, big), y, events=[brake_surface, at_limit], rtol=rtol, atol=1e-14)
    t0, y = s1.t[-1], s1.y[:, -1]
    if s1.t_events[1].size:            # rate limit reached first: coast to the braking surface
        s2 = solve_ivp(lambda t, y: [y[1], 0.0], (t0, t0 + big), y, events=[brake_surface], rtol=rtol, atol=1e-14)
        t0, y = s2.t[-1], s2.y[:, -1]
    s3 = solve_ivp(lambda t, y: [y[1], -a], (t0, t0 + big), y, events=[stopped], rtol=rtol, atol=1e-14)
    return float(s3.t[-1])


__all__ = ["bang_bang_time", "bang_bang_torque", "slew", "Slew", "slew_table", "simulate"]
