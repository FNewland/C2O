"""Orbital lifetime under drag and the probabilistic lifetime of ESSB-ST-U-007 6.2.

Physics (the configuration's method, prop.yaml, and books/L2 ``00_baseline_check.py``):

* circular decay  da/dt = -rho(h) sqrt(mu a) / B, B = m / (C_D A), integrated until the
  altitude falls below the re-entry altitude (120 km in prop.yaml);
* eccentric decay by the orbit-averaged Gauss equations for a and e under tangential drag
  a_T = -rho v^2 / (2 B), averaged over the eccentric anomaly with dM = (1 - e cos E) dE,
  stopped when the perigee falls below the re-entry altitude;
* second routes: trapezoid quadrature t = integral B / (rho sqrt(mu a)) da (circular), and the
  closed form for one exponential layer t = H B / (rho0 sqrt(mu a0)) (1 - exp(-dh/H)) with
  sqrt(a) frozen at a0 (D1 7.3.3), good to about 0.5 %.

A density is a callable ``density(h_m, t_yr) -> kg/m^3`` (``t_yr`` from the start of decay);
:func:`density_fn` builds one from a model name (see :mod:`.atmosphere`).

The probabilistic lifetime (ESSB-ST-U-007 6.2 f-g, ESSB-HB-U-002 5.1.5) varies the start epoch
over a solar cycle (yearly start phases) for at least two density models and compares the
50th percentile with the limit when e < 0.3. The cycle is F10.7 = mean - amplitude
cos(2 pi (t + phase) / period) (books/L2 Chapter 5: 135, 65, 11 yr, i.e. 70 to 200 sfu).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Callable, Iterable

import numpy as np
from scipy.integrate import solve_ivp

from ._core import MU, RE, YEAR
from . import atmosphere as atm
from . import spacecdf

Density = Callable[[np.ndarray, float], np.ndarray]
H_STOP_DEFAULT = 120e3


# ----------------------------------------------------------------------------- densities
@dataclass(frozen=True)
class SolarCycle:
    """Fixed-amplitude sinusoidal F10.7 cycle (sfu), minimum at phase 0."""
    mean: float = 135.0
    amplitude: float = 65.0
    period_yr: float = 11.0

    def f107(self, t_yr: float, phase_yr: float = 0.0) -> float:
        return self.mean - self.amplitude * math.cos(2 * math.pi * (t_yr + phase_yr) / self.period_yr)


def density_fn(model: str, *, scale: float | None = None, f107: float | None = None,
               cycle: SolarCycle | None = None, phase_yr: float = 0.0,
               scenario: str = "nominal", start_year: float | None = None) -> Density:
    """Build ``density(h_m, t_yr)`` for a model name.

    ``cira72``: needs ``scale`` (1.0 mean table, 0.35 solar minimum). ``cira72_f107`` and
    ``nrlmsis_table``: a constant ``f107`` or a ``cycle`` with ``phase_yr``. ``spacecdf``:
    SpaceCDF's density with its dated F10.7 (``start_year``, cycle-26 ``scenario``), or a
    constant ``f107``.
    """
    if model == "cira72":
        s = 1.0 if scale is None else float(scale)
        return lambda h, t: atm.cira72(h, s)
    if model in ("cira72_f107", "nrlmsis_table"):
        base = atm.cira72_f107 if model == "cira72_f107" else atm.nrlmsis_table
        if f107 is not None:
            f = float(f107)
            return lambda h, t: base(h, f)
        if cycle is None:
            raise ValueError(f"{model}: give f107 or a solar cycle")
        return lambda h, t: base(h, cycle.f107(t, phase_yr))
    if model == "spacecdf":
        if f107 is not None:
            f = float(f107)
            return lambda h, t: atm.spacecdf_density(h, f)
        if start_year is None:
            raise ValueError("spacecdf: give f107 or start_year")
        d = spacecdf.disposal()
        y0 = float(start_year)
        return lambda h, t: atm.spacecdf_density(h, d.f107_at(y0 + t, scenario))
    raise ValueError(f"unknown density model {model!r}; known: {atm.MODELS}")


# ----------------------------------------------------------------------------- lifetimes
def lifetime_circular(h0_m: float, B: float, density: Density, h_stop: float = H_STOP_DEFAULT,
                      max_years: float = 300.0, re: float = RE) -> float:
    """Years for a circular orbit at ``h0_m`` to decay below ``h_stop`` (inf if beyond max)."""
    def f(t, y):
        a = max(y[0], re + 50e3)
        return [-float(density(np.array(a - re), t / YEAR)) * math.sqrt(MU * a) / B]

    def hit(t, y):
        return y[0] - (re + h_stop)
    hit.terminal, hit.direction = True, -1
    sol = solve_ivp(f, (0, max_years * YEAR), [re + h0_m], events=hit, rtol=1e-8, atol=1.0,
                    max_step=5 * 86400.0)
    return float(sol.t_events[0][0] / YEAR) if sol.t_events[0].size else float("inf")


def lifetime_quadrature(h0_m: float, B: float, density: Density, h_stop: float = H_STOP_DEFAULT,
                        n: int = 20000, re: float = RE) -> float:
    """Second route (time-independent density): t = integral B/(rho sqrt(mu a)) da, trapezoid."""
    a = np.linspace(re + h_stop, re + h0_m, n)
    integrand = B / (np.asarray(density(a - re, 0.0)) * np.sqrt(MU * a))
    return float(np.trapezoid(integrand, a)) / YEAR


def lifetime_exponential_closed_form(h0_m: float, h1_m: float, B: float, layer: atm.Exponential,
                                     re: float = RE) -> float:
    """t = H B / (rho(h0) sqrt(mu a0)) (1 - exp(-(h0 - h1)/H)), sqrt(a) frozen at a0 (years)."""
    a0 = re + h0_m
    rho0 = float(layer(h0_m))
    return layer.H * B / (rho0 * math.sqrt(MU * a0)) * (1 - math.exp(-(h0_m - h1_m) / layer.H)) / YEAR


def _avg_rates(a, e, B, density, t_yr, eg, re):
    if e < 1e-7:                               # circular: exact single-point rate
        return float(-np.asarray(density(np.array([a - re]), t_yr))[0] * math.sqrt(MU * a) / B), 0.0
    cosE = np.cos(eg)
    r = a * (1 - e * cosE)
    v2 = MU * (2.0 / r - 1.0 / a)
    v = np.sqrt(v2)
    aT = -np.asarray(density(r - re, t_yr)) * v2 / (2.0 * B)
    cosf = (cosE - e) / (1 - e * cosE)
    w = 1 - e * cosE                           # dM = (1 - e cos E) dE
    return float(np.mean(2 * a * a * v * aT / MU * w)), float(np.mean(2 * (e + cosf) * aT / v * w))


def lifetime_eccentric(ha_m: float, hp_m: float, B: float, density: Density,
                       h_stop: float = H_STOP_DEFAULT, n_grid: int = 720, rtol: float = 1e-7,
                       atol_a: float = 1.0, max_step_days: float = 2.0, max_years: float = 300.0,
                       re: float = RE) -> float:
    """Orbit-averaged Gauss integration from apogee/perigee altitudes until perigee < h_stop."""
    ra, rp = re + ha_m, re + hp_m
    a0, e0 = (ra + rp) / 2, (ra - rp) / (ra + rp)
    eg = np.linspace(0.0, 2 * np.pi, n_grid + 1)[:-1]

    def f(t, y):
        a, e = max(y[0], re + 50e3), min(max(y[1], 0.0), 0.5)
        da, de = _avg_rates(a, e, B, density, t / YEAR, eg, re)
        return [da, de if e > 1e-6 else min(de, 0.0)]

    def hit(t, y):
        return y[0] * (1 - max(y[1], 0.0)) - (re + h_stop)
    hit.terminal, hit.direction = True, -1
    sol = solve_ivp(f, (0, max_years * YEAR), [a0, e0], events=hit, rtol=rtol,
                    atol=[atol_a, 1e-9], max_step=max_step_days * 86400.0)
    return float(sol.t_events[0][0] / YEAR) if sol.t_events[0].size else float("inf")


def lifetime(ha_m: float, hp_m: float, B: float, density: Density, h_stop: float = H_STOP_DEFAULT,
             **kw) -> float:
    """Circular solver when apogee == perigee, orbit-averaged solver otherwise."""
    if abs(ha_m - hp_m) < 1e-6:
        return lifetime_circular(ha_m, B, density, h_stop, kw.get("max_years", 300.0))
    return lifetime_eccentric(ha_m, hp_m, B, density, h_stop, **kw)


def decay_history(ha_m: float, hp_m: float, B: float, density: Density, h_stop: float = H_STOP_DEFAULT,
                  n: int = 120, max_years: float = 300.0, n_grid: int = 180, re: float = RE) -> list[list[float]]:
    """[[years, perigee km, apogee km], ...] down to ``h_stop``, about ``n`` points (for plots).

    The same orbit-averaged equations as ``lifetime_eccentric`` (a coarser anomaly grid; the
    lifetimes in the results come from ``lifetime``, not from this curve)."""
    ra, rp = re + ha_m, re + hp_m
    a0, e0 = (ra + rp) / 2, (ra - rp) / (ra + rp)
    eg = np.linspace(0.0, 2 * np.pi, n_grid + 1)[:-1]

    def f(t, y):
        a, e = max(y[0], re + 50e3), min(max(y[1], 0.0), 0.5)
        da, de = _avg_rates(a, e, B, density, t / YEAR, eg, re)
        return [da, de if e > 1e-6 else min(de, 0.0)]

    def hit(t, y):
        return y[0] * (1 - max(y[1], 0.0)) - (re + h_stop)
    hit.terminal, hit.direction = True, -1
    sol = solve_ivp(f, (0, max_years * YEAR), [a0, e0], events=hit, rtol=1e-6, atol=[10.0, 1e-8],
                    max_step=30 * 86400.0, dense_output=True)
    t_end = float(sol.t_events[0][0]) if sol.t_events[0].size else float(sol.t[-1])
    out = []
    for t in np.linspace(0.0, t_end, n):
        a, e = sol.sol(t)
        e = max(float(e), 0.0)
        out.append([round(float(t) / YEAR, 5), round((a * (1 - e) - re) / 1e3, 3), round((a * (1 + e) - re) / 1e3, 3)])
    return out


def eccentricity(ha_m: float, hp_m: float, re: float = RE) -> float:
    return (ha_m - hp_m) / (2 * re + ha_m + hp_m)


# ----------------------------------------------------------------------------- probabilistic
def percentile(x: Iterable[float], p: float) -> float:
    """Linear-interpolation percentile (numpy default)."""
    return float(np.percentile(np.asarray(list(x), dtype=float), p))


def percentile_sorted(x: Iterable[float], p: float) -> float:
    """Second route: interpolation on the sorted sample written out by hand."""
    s = sorted(x)
    pos = (len(s) - 1) * p / 100.0
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(s) - 1)
    return float(s[lo] + (s[hi] - s[lo]) * (pos - lo))


@dataclass
class ProbabilisticLifetime:
    members: dict[str, list[float]]                # "<model>_B<mult>" -> one lifetime per phase
    core: list[float]                              # B multiplier 1.0, all models
    phases_yr: list[float]
    limit_yr: float
    percentiles: dict[str, float] = field(default_factory=dict)

    def as_dict(self) -> dict:
        return {"members_yr": self.members, "phases_yr": self.phases_yr, "core_n": len(self.core),
                "limit_yr": self.limit_yr, **self.percentiles}


def probabilistic_lifetime(ha_m: float, hp_m: float, B: float,
                           models: Iterable[str] = ("cira72_f107", "nrlmsis_table"),
                           phases_yr: Iterable[float] = range(11),
                           b_multipliers: Iterable[float] = (1.0,),
                           cycle: SolarCycle = SolarCycle(), limit_yr: float = 5.0,
                           h_stop: float = H_STOP_DEFAULT) -> ProbabilisticLifetime:
    """Ensemble over start phase, density model and B multiplier; percentiles of the core set.

    Numerics as books/L2 ``ch05_lifetime_compliance.py`` (360-point anomaly grid, rtol 1e-6,
    5-day maximum step), so its p50/p90 are reproduced to the printed digit.
    """
    phases = [float(p) for p in phases_yr]
    models = list(models)
    mults = [float(m) for m in b_multipliers]
    members: dict[str, list[float]] = {}
    for model in models:
        for bm in mults:
            members[f"{model}_B{bm:g}"] = [
                lifetime(ha_m, hp_m, B * bm, density_fn(model, cycle=cycle, phase_yr=ph), h_stop,
                         n_grid=360, rtol=1e-6, atol_a=10.0, max_step_days=5.0, max_years=200.0)
                for ph in phases]
    core = sum((members[f"{m}_B1"] for m in models if f"{m}_B1" in members), [])
    if not core:
        core = sum(members.values(), [])
    full = sum(members.values(), [])
    pr = {"p50_yr": percentile(core, 50), "p50_check_sorted_yr": percentile_sorted(core, 50),
          "p90_yr": percentile(core, 90), "min_yr": float(min(core)), "max_yr": float(max(core)),
          "share_over_limit": float(sum(x > limit_yr for x in core) / len(core)),
          "full_n": len(full), "full_p50_yr": percentile(full, 50), "full_p90_yr": percentile(full, 90),
          "eccentricity": eccentricity(ha_m, hp_m)}
    for m in models:
        if f"{m}_B1" in members:
            pr[f"p50_{m}_yr"] = percentile(members[f"{m}_B1"], 50)
    return ProbabilisticLifetime(members, core, phases, limit_yr, pr)


# ----------------------------------------------------------------------------- SpaceCDF route
def spacecdf_lifetime(h0_m: float, start_year: float, mass_kg: float, area_m2: float,
                      scenario: str = "nominal", cd: float = 2.2, stop_km: float = 150.0) -> float:
    """SpaceCDF ``decay_lifetime_years`` (NRLMSIS 2.1 table, dated F10.7, Euler steps)."""
    return float(spacecdf.disposal().decay_lifetime_years(
        h0_m / 1e3, float(start_year), float(mass_kg), float(area_m2), scenario, float(cd), stop_km))


def canx7_lifetime(altitude: float, start_year: float, mass_kg: float, sail_area_m2: float,
                   scenario: str = "nominal") -> float:
    """Benchmark helper: SpaceCDF route with its drag-sail effective-area rule (0.38 A + 0.05 m2)."""
    d = spacecdf.disposal()
    area = d.SAIL_EFFECTIVE_FRACTION * sail_area_m2 + d.BUS_AREA_WITH_SAIL_M2
    return spacecdf_lifetime(altitude, start_year, mass_kg, area, scenario)
