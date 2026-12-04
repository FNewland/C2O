"""Orbital heat loads on the network's external surfaces.

Body frame of a nadir-pointing spacecraft (the convention of books/S2
``00_baseline_check.py``): +Z zenith, -Z nadir, orbit normal along +Y, phase u
measured from orbit noon. Sun vector in the body frame::

    s = (-cos b sin u, sin b, cos b cos u)

Per surface (TOOL_MAP T6)::

    Q_sun = alpha A S max(0, n.s) * lit
    Q_alb = alpha A S a F_E max(0, r.s)        (sub-satellite cosine albedo)
    Q_IR  = eps A q_OLR F_E

with F_E the flat-plate Earth view factor (``c2o_core.orbit.albedo_view_factor_plate``).
Wings rotate about +Y and track the Sun's projection on the X-Z plane (front =
cells). A cell face hands part of the absorbed sunlight to the EPS as
electricity: ``Q_el = K (S/S_ref) A_cell max(0, n.s) lit`` with the array constant
K from the eps.yaml loss stack (the simulator's convention: the full maximum-power
point is removed).

Shadow: cylindrical Earth shadow, or a given eclipse fraction centred on orbit
midnight. ``attitude="tumble"`` uses orientation averages (1/4 for the Sun,
(1 - cos rho)/2 for the Earth), as the simulator does with the AOCS off.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Mapping

import numpy as np
import yaml

from ._core import c2o_core  # noqa: F401
from c2o_core.orbit import albedo_view_factor_plate, earth_view_factor_tumbling

from .network import Network

DATA = Path(__file__).resolve().parent / "data"


@dataclass(frozen=True)
class Environment:
    S: float          # solar flux W/m^2
    albedo: float
    olr: float        # outgoing long-wave radiation W/m^2
    name: str = ""
    source: str = ""

    def scaled(self, dS: float = 0.0, d_albedo: float = 0.0, d_olr: float = 0.0) -> "Environment":
        return Environment(self.S + dS, self.albedo + d_albedo, self.olr + d_olr, self.name, self.source)


def presets() -> dict[str, Environment]:
    doc = yaml.safe_load((DATA / "environments.yaml").read_text(encoding="utf-8"))
    return {k: Environment(float(v["solar_flux_w_m2"]), float(v["albedo"]), float(v["olr_w_m2"]), k,
                           f"{v['source']} [{v['status']}]") for k, v in doc["environments"].items()}


def preset(name: str) -> Environment:
    p = presets()
    if name not in p:
        raise KeyError(f"no environment preset {name!r}; known: {sorted(p)}")
    return p[name]


def constants() -> dict:
    return yaml.safe_load((DATA / "constants.yaml").read_text(encoding="utf-8"))


@dataclass(frozen=True)
class Orbit:
    """Circular orbit geometry for the heat-load model."""
    altitude: float          # m
    r_earth: float           # m
    period: float            # s
    beta: float              # rad
    n_phase: int = 720
    eclipse_fraction: float | None = None   # override of the cylindrical shadow

    @property
    def h_ratio(self) -> float:
        """R/(R+h) = sin(rho)."""
        return self.r_earth / (self.r_earth + self.altitude)

    @property
    def H(self) -> float:
        return 1.0 / self.h_ratio

    def phase(self) -> np.ndarray:
        return np.linspace(0, 2 * math.pi, self.n_phase, endpoint=False)

    def times(self) -> np.ndarray:
        return self.phase() / (2 * math.pi) * self.period

    def sun_body(self) -> np.ndarray:
        u, b = self.phase(), self.beta
        return np.stack([-math.cos(b) * np.sin(u), np.full_like(u, math.sin(b)), math.cos(b) * np.cos(u)], axis=1)

    def lit(self) -> np.ndarray:
        u = self.phase()
        if self.eclipse_fraction is not None:
            return (np.abs(u - math.pi) > math.pi * self.eclipse_fraction).astype(float)
        rdots = math.cos(self.beta) * np.cos(u)
        return (~((rdots < 0) & (np.sqrt(np.clip(1 - rdots ** 2, 0, None)) < self.h_ratio))).astype(float)

    def albedo_cos(self) -> np.ndarray:
        return np.clip(math.cos(self.beta) * np.cos(self.phase()), 0, None)

    def cylindrical_eclipse_fraction(self) -> float:
        """Closed form (D1 eq. V.5): (1/pi) acos(sqrt(h^2 + 2 R h) / ((R+h) cos beta))."""
        R, h = self.r_earth, self.altitude
        if abs(self.beta) >= math.asin(R / (R + h)):
            return 0.0
        return math.acos(math.sqrt(h * h + 2 * R * h) / ((R + h) * math.cos(self.beta))) / math.pi


@dataclass(frozen=True)
class ArrayModel:
    """Electrical power taken out of the absorbed heat of cell faces."""
    K: float                              # W per m^2 of cell at normal incidence and S_ref
    cell_areas: Mapping[str, float]       # array_face -> m^2
    s_ref: float = 1361.0
    scale: float = 1.0                    # 1 = full maximum-power point removed (simulator convention)

    @classmethod
    def from_eps(cls, eps: Mapping, scale: float = 1.0) -> "ArrayModel":
        """K from the eps.yaml loss stack (the S2 / simulator form)."""
        c = constants()["array"]
        s_ref, mppt = float(c["reference_flux_w_m2"]["value"]), float(c["mppt_efficiency"]["value"])
        al = eps["array_losses"]
        K = (s_ref * float(eps["cell_efficiency"]) * float(al["inherent_degradation"])
             * (1 + float(al["temp_coeff_per_c"]) * (float(al["array_temp_sunlit_c"]) - float(al["temp_ref_c"])))
             * mppt * float(al["harness_efficiency"]))
        areas = {k[:-len("_area_m2")]: float(v) for k, v in eps["solar_panels"].items() if k.endswith("_area_m2")}
        return cls(K, areas, s_ref, scale)

    @classmethod
    def from_eosat1(cls, cfg=None, scale: float = 1.0) -> "ArrayModel":
        if cfg is None:
            from c2o_core import eosat1
            cfg = eosat1.load()
        return cls.from_eps(cfg.raw("subsystems/eps.yaml"), scale)


def orbit_from_eosat1(cfg=None, beta: float | None = None, n_phase: int = 720,
                      r_earth: float | None = None, eclipse_fraction: float | None = None) -> Orbit:
    """EOSAT-1 orbit: altitude and Earth radius from orbit.yaml, period from the TLE mean motion."""
    if cfg is None:
        from c2o_core import eosat1
        cfg = eosat1.load()
    o = cfg.raw("orbit.yaml")
    period = 86400.0 / float(o["tle_line2"][52:63])
    return Orbit(float(o["altitude_km"]) * 1e3, (r_earth if r_earth is not None else float(o["earth_radius_km"]) * 1e3),
                 period, 0.0 if beta is None else beta, n_phase, eclipse_fraction)


@dataclass
class OrbitLoads:
    t: np.ndarray                 # s, n_phase
    q_abs: np.ndarray             # W, n_phase x n_nodes (after electrical extraction)
    q_el: np.ndarray              # W, electrical power taken out
    lit: np.ndarray
    orbit: Orbit
    env: Environment
    attitude: str
    parts: dict = field(default_factory=dict)   # (node, side) -> dict(sun, alb, ir) arrays

    @property
    def mean(self) -> np.ndarray:
        return self.q_abs.mean(0)

    def per_node_mean(self, net: Network) -> dict[str, float]:
        m = self.mean
        return {nm: float(m[i]) for i, nm in enumerate(net.names)}


def orbit_loads(net: Network, orbit: Orbit, env: Environment, attitude: str = "nadir",
                array: ArrayModel | None = None, wings: bool = True) -> OrbitLoads:
    """Absorbed solar + albedo + Earth IR per node along one orbit, minus electrical extraction."""
    if attitude not in ("nadir", "tumble"):
        raise ValueError("attitude must be 'nadir' or 'tumble'")
    u = orbit.phase()
    sun = orbit.sun_body()
    lit = orbit.lit()
    acos = orbit.albedo_cos()
    hr = orbit.h_ratio
    nadir = np.array([0.0, 0.0, -1.0])
    proj = np.stack([sun[:, 0], np.zeros_like(u), sun[:, 2]], axis=1)
    norm = np.linalg.norm(proj, axis=1)
    norm[norm == 0] = 1.0
    wing_n = proj / norm[:, None]
    F_tumble = earth_view_factor_tumbling(hr)
    q = np.zeros((orbit.n_phase, net.n))
    el = np.zeros_like(q)
    parts = {}
    ix = net.idx
    for s in net.surfaces:
        if s.wing is not None and not wings:
            continue
        i = ix[s.node]
        if attitude == "tumble":
            cos_s = np.full_like(u, 0.25)
            F = np.full_like(u, F_tumble)
        elif s.wing is not None:
            nv = wing_n if s.side == "front" else -wing_n
            cos_s = np.clip(np.sum(nv * sun, axis=1), 0, None)
            F = np.array([albedo_view_factor_plate(float(v @ nadir), hr) for v in nv])
        else:
            nv = np.asarray(s.normal, float)
            nv = nv / np.linalg.norm(nv)
            cos_s = np.clip(sun @ nv, 0, None)
            F = np.full_like(u, albedo_view_factor_plate(float(nv @ nadir), hr))
        q_sun = s.alpha * env.S * s.area * cos_s * lit
        q_alb = s.alpha * env.S * env.albedo * F * s.area * acos
        q_ir = s.eps * env.olr * F * s.area
        q[:, i] += q_sun + q_alb + q_ir
        parts[(s.node, s.side)] = {"sun": q_sun, "alb": q_alb, "ir": q_ir}
        if array is not None and s.array_face and s.side == "front":
            if s.array_face not in array.cell_areas:
                raise KeyError(f"array face {s.array_face!r} has no cell area")
            el[:, i] += array.scale * array.K * (env.S / array.s_ref) * array.cell_areas[s.array_face] * cos_s * lit
    return OrbitLoads(orbit.times(), q - el, el, lit, orbit, env, attitude, parts)


__all__ = ["Environment", "presets", "preset", "constants", "Orbit", "ArrayModel", "orbit_from_eosat1",
           "OrbitLoads", "orbit_loads"]
