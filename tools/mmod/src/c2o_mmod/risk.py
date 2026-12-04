"""Impacts, probability of no penetration and the face-by-face MMOD sum.

The method is the one books/D3 Ch. 15 sets out (section 15.6.2): for each surface and
each arrival direction compute the critical diameter with the normal velocity
component, take the cumulative flux above it, multiply by the direction weight,
the area and the exposure, and sum over directions and surfaces; then
P_NP = exp(-N) (Poisson).

Directions, in the local frame of the NOMINAL attitude (x = velocity, y = orbit
normal, z = zenith):

* debris arrive in the local horizontal plane, azimuth uniform within +-W of the
  velocity vector (W = 90 deg by default, D3's assumption), or with the azimuth
  distribution of an imported ORDEM BFLY_SC.OUT table;
* meteoroids are isotropic over the sky not blocked by Earth (cone of half-angle eta
  about nadir), scaled by the focusing factor.

SI throughout: areas in m^2, time in s, fluxes in m^-2 s^-1.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from typing import Sequence

import numpy as np

from . import ble, debris, meteoroid

COS_MIN = 1e-3          # grazing directions below this cosine collect nothing (as D3)


def expected_impacts(flux_m2_s: float, area_m2: float, time_s: float) -> float:
    """N = F A T."""
    return flux_m2_s * area_m2 * time_s


def p_no_impact(n: float) -> float:
    """Zeroth Poisson term, exp(-N)."""
    return math.exp(-n)


def p_at_least_one(n: float) -> float:
    return -math.expm1(-n)


def poisson(k: int, n: float) -> float:
    """Probability of exactly k events for mean n."""
    return n ** k * math.exp(-n) / math.factorial(k)


# ------------------------------------------------------------------ geometry
@dataclass(frozen=True)
class Surface:
    """A flat face of the body (one side exposed) in the local frame of the attitude."""
    name: str
    area_m2: float
    normal: tuple[float, float, float]


@dataclass(frozen=True)
class Wings:
    """Sun-tracking arrays: total one-side area of all panels, both sides exposed,
    normal rotating once per orbit in the plane perpendicular to ``axis``."""
    area_m2: float
    axis: tuple[float, float, float] = (0.0, 1.0, 0.0)
    name: str = "wings"


def azimuth_grid(half_width_rad: float = math.pi / 2, n: int = 3601) -> np.ndarray:
    """Arrival azimuths (inclusive grid, as D3's np.linspace(-pi/2, pi/2, 3601))."""
    return np.linspace(-half_width_rad, half_width_rad, n)


def debris_face_factor(normal: Sequence[float], half_width_rad: float = math.pi / 2,
                       n: int = 3601) -> float:
    """Mean cos(alpha) collected by a face per unit stream-normal flux (grid mean)."""
    al = azimuth_grid(half_width_rad, n)
    nv = np.asarray(normal, float)
    c = np.cos(al) * nv[0] + np.sin(al) * nv[1]
    return float(np.mean(np.clip(c, 0.0, None)))


def debris_face_factor_closed(normal: Sequence[float], half_width_rad: float = math.pi / 2) -> float:
    """Closed form of :func:`debris_face_factor` for a face in or across the horizontal plane:
    (1/2W) int_{-W}^{W} max(0, nx cos a + ny sin a) da."""
    nx, ny = float(normal[0]), float(normal[1])
    r = math.hypot(nx, ny)
    if r == 0:
        return 0.0
    phi = math.atan2(ny, nx)
    lo, hi = max(-half_width_rad, phi - math.pi / 2), min(half_width_rad, phi + math.pi / 2)
    if hi <= lo:
        return 0.0
    return r * (math.sin(hi - phi) - math.sin(lo - phi)) / (2 * half_width_rad)


def wing_debris_factor(half_width_rad: float = math.pi / 2) -> float:
    """Both sides of a plate whose normal turns uniformly in the x-z plane (Sun tracking
    about y): mean over drive angle and arrival azimuth of |cos(phi) cos(alpha)|
    = (2/pi) sin(W)/W; (2/pi)^2 = 0.405 for W = 90 deg (books/D3 R15.3)."""
    return (2.0 / math.pi) * math.sin(half_width_rad) / half_width_rad


def wing_debris_factor_grid(half_width_rad: float = math.pi / 2, n_az: int = 3601, n_rot: int = 3600) -> float:
    """Second route for :func:`wing_debris_factor`: grid means over drive angle and azimuth."""
    al = azimuth_grid(half_width_rad, n_az)
    ph = (np.arange(n_rot) + 0.5) * 2 * math.pi / n_rot
    return float(np.mean(np.abs(np.cos(ph))) * np.mean(np.abs(np.cos(al))))


# ------------------------------------------------------------------ environment
@dataclass
class Environment:
    """Orbit, populations and projectile assumptions for one risk evaluation."""
    alt_m: float
    i_rad: float
    year: float
    s_sfu: float
    debris_model: object = "nasa90"                # "nasa90", FluxTable or DirectionalTable
    debris_speed_m_s: float = 10e3
    debris_density_kg_m3: float = 2800.0
    azimuth_half_width_rad: float = math.pi / 2
    n_az: int = 3601
    met_speed_m_s: float = 20e3
    met_density_kg_m3: float = 1000.0             # in the ballistic limit equation
    met_mass_density: object = "spenvis_piecewise"  # mass <-> diameter for the flux
    focusing: str = "spenvis"                     # "spenvis" or "ecss_table"
    k_motion: float | None = None                 # None: 1 (spenvis) or Table J-6 K (ecss_table)
    shielding_method: str = "closed"              # per-face unblocked fraction: "closed" or "grid" (D3)
    meteoroid_angle: str = "joint"                # "joint" (exact) or "separable" (D3 Ch. 15)
    n_theta: int = 400
    notes: list[str] = field(default_factory=list)

    # -- meteoroid factors
    @property
    def eta(self) -> float:
        return meteoroid.shielding_angle(self.alt_m)

    @property
    def xi_mean(self) -> float:
        return meteoroid.shielding_mean(self.alt_m)

    def met_enhancement(self) -> float:
        """Focusing (and spacecraft-motion) factor applied to the Grün flux."""
        if self.focusing == "spenvis":
            g = meteoroid.focusing_factor(self.alt_m)
            k = 1.0 if self.k_motion is None else self.k_motion
        elif self.focusing == "ecss_table":
            f = meteoroid.ecss_table_factors(self.alt_m)
            g, k = f["G_bar"], (f["K"] if self.k_motion is None else self.k_motion)
        else:
            raise ValueError("focusing is 'spenvis' or 'ecss_table'")
        return g * k

    def met_flux(self, d_m):
        """Grün flux above diameter d (no Earth correction)."""
        return meteoroid.grun_flux_diameter(d_m, self.met_mass_density)

    # -- debris
    @property
    def screening(self) -> bool:
        return isinstance(self.debris_model, str) and self.debris_model == "nasa90"

    def debris_stream_normal(self, d_m):
        m = self.debris_model
        if isinstance(m, str):
            if m != "nasa90":
                raise ValueError(f"unknown debris model {m!r}")
            return debris.nasa90_stream_normal(d_m, self.alt_m, self.i_rad, self.year, self.s_sfu)
        if isinstance(m, debris.FluxTable):
            return m.stream_normal(d_m)
        if isinstance(m, debris.DirectionalTable):
            tot = m.total()
            pos = tot > 0
            out = np.exp(np.interp(np.log(d_m), np.log(m.thresholds_m[pos]), np.log(tot[pos])))
            return float(out) if np.ndim(d_m) == 0 else out
        raise TypeError("debris_model must be 'nasa90', a FluxTable or a DirectionalTable")


# ------------------------------------------------------------------ per-surface sums
def surface_debris(surface: Surface, wall: ble.Wall, env: Environment, time_s: float,
                   mode: str = "perforation") -> float:
    """Expected debris events of ``mode`` on one face over ``time_s``."""
    nv = np.asarray(surface.normal, float)
    if isinstance(env.debris_model, debris.DirectionalTable):
        t = env.debris_model
        # ORDEM azimuth is positive to starboard; +y (orbit normal) is port, hence -sin
        cosang = np.cos(t.az_mid_rad) * nv[0] - np.sin(t.az_mid_rad) * nv[1]
        ok = cosang > COS_MIN
        if not ok.any():
            return 0.0
        dc = np.full(len(cosang), t.thresholds_m[-1])
        dc[ok] = ble.critical_diameter(wall, env.debris_density_kg_m3, env.debris_speed_m_s, cosang[ok], mode)
        dc = np.clip(dc, t.thresholds_m[0], t.thresholds_m[-1])
        f = t.at(dc)
        return float(np.sum(f * t.width_rad * np.where(ok, cosang, 0.0))) * surface.area_m2 * time_s
    al = azimuth_grid(env.azimuth_half_width_rad, env.n_az)
    cosang = np.clip(np.cos(al) * nv[0] + np.sin(al) * nv[1], 0.0, None)
    ok = cosang > COS_MIN
    if not ok.any():
        return 0.0
    fx = np.zeros_like(al)
    dc = ble.critical_diameter(wall, env.debris_density_kg_m3, env.debris_speed_m_s, cosang[ok], mode)
    fx[ok] = env.debris_stream_normal(dc)
    return float(np.mean(fx * cosang)) * surface.area_m2 * time_s


def surface_unblocked(surface: Surface, env: Environment) -> float:
    return meteoroid.unblocked_fraction(surface.normal, env.eta, env.shielding_method)


def surface_meteoroid(surface: Surface, wall: ble.Wall, env: Environment, time_s: float,
                      mode: str = "perforation") -> float:
    """Expected meteoroid events of ``mode`` on one face over ``time_s``.

    The flux arrives isotropically from the unblocked sky with cos(theta) sin(theta)
    weight on the face (theta from the normal). ``env.meteoroid_angle``:

    * ``"joint"`` integrates the critical diameter and the Earth blocking together
      over (theta, phi): exact for the stated model;
    * ``"separable"`` multiplies the angle-averaged flux of the whole hemisphere by the
      face's unblocked fraction, as books/D3 ``ch15_mmod.py`` does. It is exact for a
      zenith face and approximate elsewhere (blocked directions on a side face are
      grazing ones, which carry less than the average flux)."""
    nth = env.n_theta
    th = (np.arange(nth) + 0.5) * (math.pi / 2) / nth
    cth = np.clip(np.cos(th), COS_MIN, None)
    dcm = ble.critical_diameter(wall, env.met_density_kg_m3, env.met_speed_m_s, cth, mode)
    fm = env.met_flux(dcm)
    w = np.cos(th) * np.sin(th)
    gain = env.met_enhancement() * surface.area_m2 * time_s
    if env.meteoroid_angle == "separable":
        return float(np.sum(fm * w) / np.sum(w)) * surface_unblocked(surface, env) * gain
    if env.meteoroid_angle != "joint":
        raise ValueError("meteoroid_angle is 'separable' or 'joint'")
    nph = 2 * nth
    ph = (np.arange(nph) + 0.5) * 2 * math.pi / nph
    n = np.asarray(surface.normal, float)
    n = n / np.linalg.norm(n)
    a = np.array([1.0, 0, 0]) if abs(n[0]) < 0.9 else np.array([0, 1.0, 0])
    u = np.cross(n, a)
    u /= np.linalg.norm(u)
    v = np.cross(n, u)
    TH, PH = np.meshgrid(th, ph, indexing="ij")
    z = np.cos(TH) * n[2] + np.sin(TH) * (np.cos(PH) * u[2] + np.sin(PH) * v[2])
    vis = z >= -math.cos(env.eta)
    W = np.cos(TH) * np.sin(TH)
    return float(np.sum(fm[:, None] * W * vis) / np.sum(W)) * gain


@dataclass
class BodyResult:
    thickness_m: float
    faces: dict[str, dict[str, float]]
    n_total: float
    pnp: float
    dcrit_debris_normal_m: float
    dcrit_met_normal_m: float

    @property
    def n_debris(self) -> float:
        return sum(v["debris"] for v in self.faces.values())

    @property
    def n_met(self) -> float:
        return sum(v["met"] for v in self.faces.values())


def body_risk(surfaces: Sequence[Surface], wall: ble.Wall, env: Environment, time_s: float,
              mode: str = "perforation") -> BodyResult:
    faces = {}
    for s in surfaces:
        faces[s.name] = {"debris": surface_debris(s, wall, env, time_s, mode),
                         "met": surface_meteoroid(s, wall, env, time_s, mode)}
    n = sum(v["debris"] + v["met"] for v in faces.values())
    return BodyResult(wall.thickness_m, faces, n, p_no_impact(n),
                      ble.critical_diameter(wall, env.debris_density_kg_m3, env.debris_speed_m_s, 1.0, mode),
                      ble.critical_diameter(wall, env.met_density_kg_m3, env.met_speed_m_s, 1.0, mode))


def thickness_for_pnp(surfaces: Sequence[Surface], wall: ble.Wall, env: Environment, time_s: float,
                      pnp: float, lo_m: float = 0.2e-3, hi_m: float = 6e-3, mode: str = "perforation") -> float:
    """Wall thickness giving the target probability of no penetration (Brent's method)."""
    from scipy.optimize import brentq
    target = -math.log(pnp)

    def f(t):
        return body_risk(surfaces, replace(wall, thickness_m=t), env, time_s, mode).n_total - target
    if f(lo_m) < 0 or f(hi_m) > 0:
        raise ValueError("target PNP not bracketed by the thickness range")
    return brentq(f, lo_m, hi_m, xtol=1e-9, rtol=1e-12)


def wing_impacts(wings: Wings, d_m: float, env: Environment, time_s: float) -> dict[str, float]:
    """Impacts by particles of diameter >= d on both sides of the tracking arrays."""
    fac = wing_debris_factor(env.azimuth_half_width_rad)
    nd = float(env.debris_stream_normal(d_m)) * fac * wings.area_m2 * time_s
    nm = float(env.met_flux(d_m)) * env.met_enhancement() * env.xi_mean * 2 * wings.area_m2 * time_s
    return {"debris": nd, "met": nm, "total": nd + nm}


def effective_debris_area(surfaces: Sequence[Surface], wings: Wings | None, env: Environment) -> float:
    """Mean area collecting the stream-normal debris flux: sum of face factors x areas."""
    a = sum(s.area_m2 * debris_face_factor(s.normal, env.azimuth_half_width_rad, env.n_az) for s in surfaces)
    if wings is not None:
        a += wings.area_m2 * wing_debris_factor(env.azimuth_half_width_rad)
    return a


def p_impact_debris(d_m: float, a_eff_m2: float, env: Environment, time_s: float) -> float:
    """Probability of at least one debris impact of diameter >= d on the whole spacecraft."""
    return p_at_least_one(float(env.debris_stream_normal(d_m)) * a_eff_m2 * time_s)
