"""Drag decay lifetime of circular and eccentric orbits, perigee and sail sizing.

Density models (``rho(alt_m, year) -> kg/m^3``, vectorised over altitude):

* :class:`Exponential` - the CIRA-72-based piecewise exponential table that the EOSAT-1
  configuration uses for its decay figures, with its scale factors (mean 1.0, solar minimum
  0.35, design 1.136). Shipped in ``data/exponential_cira72.yaml``.
* :class:`SpaceCDFMsis` - SpaceCDF's NRLMSIS 2.1 global-mean table at a constant F10.7 or along
  its NOAA cycle-25 + Hathaway cycle-26 scenario (imported, not copied; see ``spacecdf.py``).
* :class:`Constant` - one density, for hand checks.

Integrators (SciPy ``solve_ivp``, adaptive, with a stop event; no fixed time step):

* :func:`lifetime_circular`: da/dt = -rho(h) sqrt(mu a)/B (the configuration's method);
* :func:`lifetime_eccentric`: orbit-averaged Gauss equations for a and e under tangential drag
  in a non-rotating atmosphere (King-Hele type averaging over the eccentric anomaly), stopped
  when the perigee reaches the stop altitude;
* :func:`lifetime_spacecdf`: SpaceCDF's own ``decay_lifetime_years`` (circular, 150 km stop),
  so that the Phase A and Phase B numbers can be the same number.

Times are seconds inside; ``YEAR`` is the Julian year (365.25 d) the books use.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import numpy as np
import yaml
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from c2o_core.constants import MU_EARTH, R_EARTH_EQ

from . import spacecdf
from .manoeuvres import YEAR

DATA = Path(__file__).resolve().parent / "data"


# ------------------------------------------------------------------ density models
@lru_cache(maxsize=4)
def _exp_table(name: str = "exponential_cira72"):
    doc = yaml.safe_load((DATA / f"{name}.yaml").read_text(encoding="utf-8"))
    rows = np.array(doc["rows"], dtype=float)
    return rows[:, 0] * 1e3, rows[:, 1], rows[:, 2] * 1e3, dict(doc.get("scales", {})), doc


@dataclass(frozen=True)
class Exponential:
    """Piecewise exponential atmosphere times a scale factor (or a named scale)."""
    scale: float | str = 1.0
    table: str = "exponential_cira72"

    @property
    def factor(self) -> float:
        if isinstance(self.scale, str):
            return float(_exp_table(self.table)[3][self.scale])
        return float(self.scale)

    @property
    def label(self) -> str:
        return f"exponential CIRA-72 x {self.factor:g}"

    def rho(self, alt_m, year: float = 0.0):
        h0, r0, hs, _, _ = _exp_table(self.table)
        h = np.asarray(alt_m, dtype=float)
        i = np.clip(np.searchsorted(h0, h, side="right") - 1, 0, len(h0) - 1)
        out = self.factor * r0[i] * np.exp(-(h - h0[i]) / hs[i])
        return out if out.ndim else float(out)

    def scale_height(self, alt_m: float) -> float:
        h0, _, hs, _, _ = _exp_table(self.table)
        i = int(np.clip(np.searchsorted(h0, alt_m, side="right") - 1, 0, len(h0) - 1))
        return float(hs[i])


@dataclass(frozen=True)
class SpaceCDFMsis:
    """NRLMSIS 2.1 global mean (SpaceCDF table) at constant ``f107`` or along ``scenario``."""
    f107: float | None = None
    scenario: str | None = None

    def __post_init__(self):
        if (self.f107 is None) == (self.scenario is None):
            raise ValueError("give f107 or scenario")

    @property
    def label(self) -> str:
        return (f"NRLMSIS 2.1 global mean, F10.7 = {self.f107:g}" if self.f107 is not None
                else f"NRLMSIS 2.1 global mean, NOAA cycle 25 + cycle 26 {self.scenario}")

    def f107_at(self, year: float) -> float:
        return float(self.f107) if self.f107 is not None else spacecdf.f107_at(year, self.scenario)

    def rho(self, alt_m, year: float = 0.0):
        return spacecdf.density(np.asarray(alt_m, dtype=float) / 1e3, self.f107_at(year)) \
            if np.ndim(alt_m) else spacecdf.density(float(alt_m) / 1e3, self.f107_at(year))


@dataclass(frozen=True)
class IpsKennewell:
    """The simple thermospheric model of the IPS (Australian Space Weather Agency) decay note
    (Kennewell 1999): T = 900 + 2.5 (F10.7 - 70) + 1.5 Ap K, m = 27 - 0.012 (h - 200),
    H = T/m km, rho = 6e-10 exp(-(h - 175)/H) kg/m^3. Valid 180-500 km; used here only to
    reproduce that note's published worked example (a benchmark of the decay integrator)."""
    f107: float = 70.0
    ap: float = 0.0

    @property
    def label(self) -> str:
        return f"IPS/Kennewell model, F10.7 = {self.f107:g}, Ap = {self.ap:g}"

    def rho(self, alt_m, year: float = 0.0):
        h = np.asarray(alt_m, dtype=float) / 1e3
        t_exo = 900.0 + 2.5 * (self.f107 - 70.0) + 1.5 * self.ap
        hs = t_exo / (27.0 - 0.012 * (h - 200.0))
        out = 6e-10 * np.exp(-(h - 175.0) / hs)
        return out if out.ndim else float(out)


@dataclass(frozen=True)
class Constant:
    value: float

    @property
    def label(self) -> str:
        return f"constant {self.value:.4g} kg/m3"

    def rho(self, alt_m, year: float = 0.0):
        return np.full_like(np.asarray(alt_m, dtype=float), self.value) if np.ndim(alt_m) else self.value


def model_from_spec(spec: dict):
    """``{model: exponential, scale: 0.35 | solar_minimum}``, ``{model: msis, f107: 70}``,
    ``{model: msis, scenario: weak}`` or ``{model: constant, rho_kg_m3: 6.45e-13}``."""
    kind = spec.get("model", "exponential")
    if kind == "exponential":
        return Exponential(spec.get("scale", 1.0))
    if kind == "msis":
        return SpaceCDFMsis(spec.get("f107"), spec.get("scenario"))
    if kind == "constant":
        return Constant(float(spec["rho_kg_m3"]))
    if kind == "ips":
        return IpsKennewell(float(spec.get("f107", 70.0)), float(spec.get("ap", 0.0)))
    raise ValueError(f"unknown density model {kind!r}")


# ------------------------------------------------------------------ integrators
@dataclass
class Decay:
    """Result of one decay integration."""
    lifetime: float                      # s (capped at max_time)
    capped: bool
    t: np.ndarray = field(repr=False, default_factory=lambda: np.zeros(0))
    perigee_alt: np.ndarray = field(repr=False, default_factory=lambda: np.zeros(0))
    apogee_alt: np.ndarray = field(repr=False, default_factory=lambda: np.zeros(0))

    @property
    def years(self) -> float:
        return self.lifetime / YEAR


def lifetime_circular(alt0: float, ballistic_coefficient: float, model, start_year: float = 0.0,
                      stop_alt: float = 120e3, max_time: float = 200 * YEAR, r_body: float = R_EARTH_EQ,
                      mu: float = MU_EARTH, rtol: float = 1e-8, history: bool = False) -> Decay:
    """Circular-orbit decay da/dt = -rho sqrt(mu a)/B from alt0 down to stop_alt."""
    B = ballistic_coefficient

    def f(t, y):
        return [-model.rho(y[0] - r_body, start_year + t / YEAR) * math.sqrt(mu * y[0]) / B]

    def ev(t, y):
        return y[0] - r_body - stop_alt
    ev.terminal, ev.direction = True, -1
    sol = solve_ivp(f, (0.0, max_time), [r_body + alt0], events=ev, rtol=rtol, atol=1e-3,
                    max_step=YEAR / 12, dense_output=False)
    capped = sol.t_events[0].size == 0
    life = max_time if capped else float(sol.t_events[0][0])
    if history:
        h = sol.y[0] - r_body
        return Decay(life, capped, sol.t, h, h)
    return Decay(life, capped)


@lru_cache(maxsize=8)
def _anomaly_grid(n_pts: int) -> np.ndarray:
    return np.cos(np.linspace(0.0, 2.0 * math.pi, n_pts, endpoint=False))


def gauss_rates(a: float, e: float, ballistic_coefficient: float, rho_of_alt, r_body: float = R_EARTH_EQ,
                mu: float = MU_EARTH, n_pts: int = 90) -> tuple[float, float]:
    """Orbit-averaged da/dt, de/dt under tangential drag (non-rotating atmosphere).

    a_t = -rho v^2/(2B); da/dt = 2 a^2 v a_t/mu; de/dt = 2 (e + cos nu) a_t / v; averaged over
    mean anomaly with dM = (1 - e cos E) dE on an even grid in E (spectrally accurate).
    """
    cosE = _anomaly_grid(n_pts)
    w = 1.0 - e * cosE
    r = a * w
    v2 = mu * (2.0 / r - 1.0 / a)
    v = np.sqrt(v2)
    at = np.asarray(rho_of_alt(r - r_body)) * v2 * (-0.5 / ballistic_coefficient)
    da = 2.0 * a * a / mu * np.dot(v * at, w) / n_pts
    de = 2.0 * np.dot((e * w + cosE - e) * at / v, np.ones_like(w)) / n_pts   # (e + cos nu) w = e w + cosE - e
    return float(da), float(de)


def lifetime_eccentric(perigee_alt: float, apogee_alt: float, ballistic_coefficient: float, model,
                       start_year: float = 0.0, stop_alt: float = 120e3, max_time: float = 200 * YEAR,
                       r_body: float = R_EARTH_EQ, mu: float = MU_EARTH, n_pts: int = 90,
                       rtol: float = 1e-8, history: bool = False) -> Decay:
    """Orbit-averaged decay of a and e until the perigee altitude reaches stop_alt."""
    rp, ra = r_body + perigee_alt, r_body + apogee_alt
    y0 = [0.5 * (rp + ra), (ra - rp) / (ra + rp)]

    def f(t, y):
        a, e = y[0], min(max(y[1], 0.0), 0.9)
        yr = start_year + t / YEAR
        da, de = gauss_rates(a, e, ballistic_coefficient, lambda h: model.rho(h, yr), r_body, mu, n_pts)
        return [da, de if (e > 0 or de > 0) else 0.0]

    def ev(t, y):
        return y[0] * (1.0 - max(y[1], 0.0)) - r_body - stop_alt
    ev.terminal, ev.direction = True, -1
    if ev(0.0, y0) <= 0:
        return Decay(0.0, False)
    sol = solve_ivp(f, (0.0, max_time), y0, events=ev, rtol=rtol, atol=[1e-3, 1e-12],
                    max_step=YEAR / 12)
    capped = sol.t_events[0].size == 0
    life = max_time if capped else float(sol.t_events[0][0])
    if history:
        a, e = sol.y[0], np.maximum(sol.y[1], 0.0)
        return Decay(life, capped, sol.t, a * (1 - e) - r_body, a * (1 + e) - r_body)
    return Decay(life, capped)


def lifetime_spacecdf(alt0: float, start_year: float, mass: float, area: float, scenario: str = "nominal",
                      cd: float | None = None, stop_alt: float = 150e3) -> Decay:
    """SpaceCDF's own circular decay routine (1-day steps above 300 km), for the Phase A match."""
    yrs = spacecdf.decay_lifetime_years(alt0 / 1e3, start_year, mass, area, scenario, cd, stop_alt / 1e3)
    return Decay(yrs * YEAR, yrs >= 200.0)


def lifetime(alt_or_perigee: float, ballistic_coefficient: float, model, apogee_alt: float | None = None,
             start_year: float = 0.0, stop_alt: float = 120e3, integrator: str = "auto", **kw) -> Decay:
    """Dispatch: circular when apogee is None or equals the perigee (unless "eccentric" asked)."""
    circ = apogee_alt is None or abs(apogee_alt - alt_or_perigee) < 1e-6
    if integrator == "circular" or (integrator == "auto" and circ):
        return lifetime_circular(alt_or_perigee, ballistic_coefficient, model, start_year, stop_alt, **kw)
    return lifetime_eccentric(alt_or_perigee, apogee_alt if apogee_alt is not None else alt_or_perigee,
                              ballistic_coefficient, model, start_year, stop_alt, **kw)


def lifetime_scale_height(alt0: float, ballistic_coefficient: float, rho0: float, scale_height: float,
                          r_body: float = R_EARTH_EQ, mu: float = MU_EARTH) -> float:
    """Closed form for a constant scale height: t ~ B H/(rho0 sqrt(mu a)), s (an upper estimate
    when H falls with altitude, as it does below 500 km)."""
    return ballistic_coefficient * scale_height / (rho0 * math.sqrt(mu * (r_body + alt0)))


# ------------------------------------------------------------------ sizing by inversion
def perigee_for_lifetime(target: float, alt: float, ballistic_coefficient: float, model,
                         start_year: float = 0.0, stop_alt: float = 120e3, lo: float = 200e3,
                         xtol: float = 1.0) -> float | None:
    """Highest perigee altitude (m) from which a orbit alt x perigee re-enters within target (s).

    Returns alt itself if the circular orbit already meets the target, and None if even the
    lowest perigee searched (lo) does not.
    """
    def g(hp):
        return lifetime_eccentric(hp, alt, ballistic_coefficient, model, start_year, stop_alt).lifetime - target
    if g(alt) <= 0:
        return alt
    if g(lo) > 0:
        return None
    return float(brentq(g, lo, alt, xtol=xtol))


def sail_area_for_lifetime(target: float, alt: float, mass: float, cd: float, body_area: float,
                           factor: float, model=None, start_year: float = 0.0, stop_alt: float = 150e3,
                           scenario: str | None = None, hi: float = 20.0, xtol: float = 1e-4) -> float | None:
    """Deployed sail area (m^2) for which a circular orbit at alt re-enters within target.

    Effective drag area = body_area + factor x sail area. With ``scenario`` the SpaceCDF routine
    is used (its 150 km stop); otherwise :func:`lifetime_circular` with ``model``.
    """
    def life(a_sail):
        area = body_area + factor * a_sail
        if scenario is not None:
            return lifetime_spacecdf(alt, start_year, mass, area, scenario, cd, stop_alt).lifetime
        return lifetime_circular(alt, mass / (cd * area), model, start_year, stop_alt).lifetime
    if life(0.0) <= target:
        return 0.0
    if life(hi) > target:
        return None
    return float(brentq(lambda s: life(s) - target, 0.0, hi, xtol=xtol))
