"""Drag decay of a circular orbit, lifetime, decay rate and drag make-up delta-v.

Circular orbit, drag along the velocity, ballistic coefficient B = m / (C_D A)::

    da/dt = -sqrt(mu a) rho(h) / B,      a = r_ref + h

integrated by RK4 on h with an adaptive step limited to ``dh_step`` of height per
step (between 600 s and 5 d), the method of books/D3 ``analysis/ch14_lifetime.py``
``decay_circular`` (``dh_step`` = 0.5 km there; 0.2 km in the baseline H3). The
reference radius ``r_ref`` maps geodetic height to semi-major axis: D3 uses
r_ref = a - h_mean = 6366.1 km for EOSAT-1 (TLE a = 6871.9 km, mean WGS-84 height
505.8 km); the CIRA-72 reproduction of ``prop.yaml`` and SpaceCDF use the WGS-84
equatorial radius.

Second routes in this module: :func:`lifetime_quadrature` (constant activity:
t = integral B dh / (sqrt(mu a) rho), by adaptive quadrature) and
:func:`closed_form_lifetime` (exponential atmosphere, tau = H B / (rho sqrt(mu a))).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

from ._core import constants as C

MU = float(C.MU_EARTH)
RE = float(C.R_EARTH_EQ)
YEAR_S = 365.25 * 86400.0


@dataclass
class DecayResult:
    years: float
    history: list[tuple[float, float]] = field(default_factory=list)   # (years, height m)
    reentered: bool = True

    def to_dict(self) -> dict:
        return {"lifetime_yr": self.years, "reentered": self.reentered,
                "history": [[t, h / 1e3] for t, h in self.history]}


def decay_circular(h0_m: float, B: float, f107_fn, rho_fn, r_ref_m: float = RE,
                   t0: datetime | None = None, h_end_m: float = 120e3, max_years: float = 200.0,
                   dh_step_m: float = 500.0, dt_min_s: float = 600.0,
                   dt_max_s: float = 5 * 86400.0) -> DecayResult:
    """Years for a circular orbit at ``h0_m`` to decay to ``h_end_m``.

    ``f107_fn(t)`` gives F10.7 at a UTC datetime, ``rho_fn(h_m, f107)`` the density.
    The F10.7 is held over each step (taken at the step start).
    """
    t0 = t0 or datetime(2026, 8, 20, 12, tzinfo=timezone.utc)
    t, h = 0.0, float(h0_m)
    hist = [(0.0, h)]
    while h > h_end_m and t < max_years * YEAR_S:
        f = f107_fn(t0 + timedelta(seconds=t))

        def dhdt(hh):
            return -math.sqrt(MU * (r_ref_m + hh)) * rho_fn(hh, f) / B

        k1 = dhdt(h)
        dt = min(dt_max_s, max(dt_min_s, dh_step_m / abs(k1)))
        k2 = dhdt(h + 0.5 * dt * k1)
        k3 = dhdt(h + 0.5 * dt * k2)
        k4 = dhdt(h + dt * k3)
        h += dt * (k1 + 2 * k2 + 2 * k3 + k4) / 6
        t += dt
        if t / YEAR_S - hist[-1][0] > 0.02 or h < 200e3:
            hist.append((t / YEAR_S, h))
    return DecayResult(t / YEAR_S, hist, h <= h_end_m)


def lifetime_quadrature(h0_m: float, B: float, rho_h, r_ref_m: float = RE,
                        h_end_m: float = 120e3) -> float:
    """Second route at constant activity: t = int_{h_end}^{h0} B / (sqrt(mu a) rho(h)) dh, years."""
    from scipy.integrate import quad
    f = lambda h: B / (math.sqrt(MU * (r_ref_m + h)) * rho_h(h))  # noqa: E731
    # integrate node to node (10 km) so the kinks of tabulated densities are segment ends
    edges = [h_end_m] + [k * 10e3 for k in range(int(h_end_m // 10e3) + 1, int(h0_m // 10e3) + 1)
                         if h_end_m < k * 10e3 < h0_m] + [h0_m]
    val = sum(quad(f, a, b, epsrel=1e-11, epsabs=0.0, limit=200)[0] for a, b in zip(edges, edges[1:]))
    return val / YEAR_S


def closed_form_lifetime(H_m: float, B: float, rho: float, a_m: float) -> float:
    """tau = H B / (rho sqrt(mu a)) in years (exponential atmosphere, D1 section 7.3.3)."""
    return H_m * B / (rho * math.sqrt(MU * a_m)) / YEAR_S


def decay_rate(rho: float, a_m: float, B: float) -> float:
    """-da/dt (m/s) for a circular orbit."""
    return math.sqrt(MU * a_m) * rho / B


def drag_acceleration(rho: float, v: float, B: float) -> float:
    """a_D = rho v^2 / (2 B) (m/s^2)."""
    return rho * v * v / (2 * B)


def makeup_dv_per_year(rho: float, v: float, B: float) -> float:
    """Delta-v per year to cancel drag on a circular orbit (m/s per year)."""
    return drag_acceleration(rho, v, B) * YEAR_S


def dv_from_decay(da_m: float, a_m: float) -> float:
    """Second route: delta-v that restores a circular orbit after a decay da, v da / (2 a)."""
    return math.sqrt(MU / a_m) * da_m / (2 * a_m)


def altitude_for_lifetime(target_years: float, B: float, f107_fn, rho_fn, r_ref_m: float = RE,
                          lo_m: float = 300e3, hi_m: float = 700e3, iterations: int = 30,
                          **kw) -> float:
    """Start height (m) whose decay lasts ``target_years`` (bisection, D3 ch14 ``h_for``)."""
    kw.setdefault("max_years", 400.0)
    for _ in range(iterations):
        mid = 0.5 * (lo_m + hi_m)
        if decay_circular(mid, B, f107_fn, rho_fn, r_ref_m, **kw).years > target_years:
            hi_m = mid
        else:
            lo_m = mid
    return 0.5 * (lo_m + hi_m)


def spacecdf_available() -> bool:
    try:
        from spacecdf_common.physics import disposal  # noqa: F401
        return True
    except ImportError:
        return False


def spacecdf_lifetime(h_m: float, start_year: float, mass_kg: float, area_m2: float,
                      scenario: str = "nominal", cd: float = 2.2, stop_m: float = 150e3) -> float:
    """SpaceCDF ``decay_lifetime_years`` (Phase A screening model, imported, not re-coded)."""
    from spacecdf_common.physics.disposal import decay_lifetime_years
    return float(decay_lifetime_years(h_m / 1e3, start_year, mass_kg, area_m2, scenario, cd,
                                      stop_m / 1e3))


def ballistic_coefficient(mass_kg: float, cd: float, area_m2: float) -> float:
    return mass_kg / (cd * area_m2)
