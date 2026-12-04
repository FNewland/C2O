"""Environmental disturbance torques: worst-case closed forms and vector forms.

Closed forms (SI in, N m out):

* gravity gradient  T = (3 mu / 2 r^3) |I_max - I_min| sin 2theta   (NASA SP-8024)
* aerodynamic       T = 1/2 rho v^2 C_D A (c_p - c_g)               (NASA SP-8058)
* solar radiation   T = (S/c) A C_r (c_ps - c_g) cos i, C_r = 1 + q  (NASA SP-8027)
* magnetic          T = D B                                         (NASA SP-8018)

Note on the gravity-gradient factor. ``tools/TOOL_MAP.md`` (T8) writes the
gravity-gradient formula as 3 mu / R^3 |Iz - Iy| sin 2theta, and the
``aocs.yaml`` disturbances comment uses 3 mu / R^3 dI. Both drop the factor 1/2:
the torque on a body whose minimum-inertia axis is theta from nadir is
(3 mu / r^3) (I_a - I_b) sin theta cos theta = (3 mu / 2 r^3) dI sin 2theta. The
tool uses the second form; the vector form and a brute-force search over nadir
directions (:func:`gravity_gradient_search`) are the independent check
(books/S4 NUMBERS H3 finds the same 2.198e-7 N m).
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field

import numpy as np

from .env import MU, C_LIGHT, S_1AU, orbit_radius, orbital_speed


def _inertia(I) -> np.ndarray:
    a = np.asarray(I, float)
    if a.shape == (3,):
        a = np.diag(a)
    if a.shape != (3, 3):
        raise ValueError("inertia must be a 3x3 tensor or 3 principal moments")
    if not np.allclose(a, a.T, atol=1e-12):
        raise ValueError("inertia tensor must be symmetric")
    return a


def principal_moments(I) -> np.ndarray:
    return np.linalg.eigvalsh(_inertia(I))


# ------------------------------------------------------------------ gravity gradient
def gravity_gradient(r_m: float, delta_i: float, theta_rad: float = math.pi / 4,
                     mu: float = MU) -> float:
    """(3 mu / 2 r^3) |dI| |sin 2 theta|; the maximum over theta is at 45 deg."""
    return 1.5 * mu / r_m ** 3 * abs(delta_i) * abs(math.sin(2 * theta_rad))


def gravity_gradient_max(r_m: float, inertia, mu: float = MU) -> float:
    """Worst case over all attitudes: (3 mu / 2 r^3)(I_max - I_min)."""
    ev = principal_moments(inertia)
    return gravity_gradient(r_m, ev[2] - ev[0], math.pi / 4, mu)


def gravity_gradient_vector(nadir_body, inertia, r_m: float, mu: float = MU) -> np.ndarray:
    """T = (3 mu / r^3) n x (I n) with n the unit nadir vector in body axes."""
    n = np.asarray(nadir_body, float)
    n = n / np.linalg.norm(n)
    return 3.0 * mu / r_m ** 3 * np.cross(n, _inertia(inertia) @ n)


def gravity_gradient_search(r_m: float, inertia, n_dirs: int = 65341, mu: float = MU) -> float:
    """Independent route: max |T| of the vector form over a Fibonacci sphere of nadir directions."""
    I = _inertia(inertia)
    k = np.arange(n_dirs) + 0.5
    z = 1 - 2 * k / n_dirs
    phi = math.pi * (1 + 5 ** 0.5) * k
    s = np.sqrt(1 - z * z)
    n = np.stack([s * np.cos(phi), s * np.sin(phi), z], axis=1)
    t = np.cross(n, n @ I.T)
    return 3.0 * mu / r_m ** 3 * float(np.linalg.norm(t, axis=1).max())


# ------------------------------------------------------------------ aerodynamic
def aero_force(rho: float, v: float, cd: float, area: float) -> float:
    return 0.5 * rho * v * v * cd * area


def aero_torque(rho: float, v: float, cd: float, area: float, arm: float) -> float:
    """1/2 rho v^2 C_D A (c_p - c_g), N m."""
    return aero_force(rho, v, cd, area) * abs(arm)


def aero_torque_circular(alt_m: float, rho: float, cd: float, area: float, arm: float,
                         r_earth: float | None = None) -> float:
    """Aerodynamic torque with v the circular speed at altitude ``alt_m``."""
    r = orbit_radius(alt_m) if r_earth is None else r_earth + alt_m
    return aero_torque(rho, orbital_speed(r), cd, area, arm)


# ------------------------------------------------------------------ solar radiation pressure
def srp_force(area: float, cr: float | None = None, q: float | None = None,
              incidence_rad: float = 0.0, flux: float = S_1AU, c: float = C_LIGHT) -> float:
    """(S/c) A C_r cos i with C_r = 1 + q (give either ``cr`` or the reflectance ``q``)."""
    if (cr is None) == (q is None):
        raise ValueError("give exactly one of cr (= 1 + q) or q")
    cr = 1.0 + q if cr is None else cr
    return flux / c * area * cr * math.cos(incidence_rad)


def srp_torque(area: float, arm: float, cr: float | None = None, q: float | None = None,
               incidence_rad: float = 0.0, flux: float = S_1AU, c: float = C_LIGHT) -> float:
    """(S/c) A (1 + q) (c_ps - c_g) cos i, N m."""
    return srp_force(area, cr, q, incidence_rad, flux, c) * abs(arm)


# ------------------------------------------------------------------ magnetic
def magnetic_torque(dipole, b) -> float:
    """|D| |B| (worst case, D perpendicular to B), N m. Vectors are reduced to norms."""
    return float(np.linalg.norm(np.atleast_1d(dipole))) * float(np.linalg.norm(np.atleast_1d(b)))


def magnetic_torque_vector(dipole, b) -> np.ndarray:
    return np.cross(np.asarray(dipole, float), np.asarray(b, float))


# ------------------------------------------------------------------ worst-case set
@dataclass
class WorstCase:
    """Worst-case torques by source (N m), with their sum and RSS."""
    gravity_gradient: float
    aerodynamic: float
    solar_pressure: float
    magnetic: float
    inputs: dict = field(default_factory=dict)

    @property
    def sources(self) -> dict[str, float]:
        return {"gravity_gradient": self.gravity_gradient, "aerodynamic": self.aerodynamic,
                "solar_pressure": self.solar_pressure, "magnetic": self.magnetic}

    @property
    def total(self) -> float:
        return sum(self.sources.values())

    @property
    def rss(self) -> float:
        return math.sqrt(sum(v * v for v in self.sources.values()))

    @property
    def dominant(self) -> str:
        return max(self.sources, key=self.sources.get)

    def to_dict(self) -> dict:
        d = dict(self.sources)
        d.update(total=self.total, rss=self.rss, dominant=self.dominant)
        return d


def worst_case(r_m: float, inertia, rho: float, cd: float, drag_area: float, cp_offset: float,
               srp_area: float, srp_arm: float, cr: float, residual_dipole, b_field: float,
               flux: float = S_1AU, incidence_rad: float = 0.0, mu: float = MU) -> WorstCase:
    """The four worst-case torques at radius ``r_m`` (circular speed for the aero term)."""
    v = math.sqrt(mu / r_m)
    wc = WorstCase(gravity_gradient=gravity_gradient_max(r_m, inertia, mu),
                   aerodynamic=aero_torque(rho, v, cd, drag_area, cp_offset),
                   solar_pressure=srp_torque(srp_area, srp_arm, cr=cr, incidence_rad=incidence_rad,
                                             flux=flux),
                   magnetic=magnetic_torque(residual_dipole, b_field))
    wc.inputs = dict(r_m=r_m, v_m_s=v, rho=rho, cd=cd, drag_area=drag_area, cp_offset=cp_offset,
                     srp_area=srp_area, srp_arm=srp_arm, cr=cr, b_field=b_field, flux=flux)
    return wc


# ------------------------------------------------------------------ thrust misalignment
def thrust_misalignment(thrust: float, offset: float) -> float:
    """Torque F d from a thrust line offset d from the centre of mass, N m."""
    return thrust * offset


def thrust_angular_impulse(mass: float, delta_v: float, offset: float) -> float:
    """Angular impulse d m dv of a burn, N m s (independent of the thrust profile)."""
    return offset * mass * delta_v


def max_offset_for_momentum(h_allow: float, mass: float, delta_v: float) -> float:
    """Largest thrust offset whose burn fits in ``h_allow`` of wheel momentum, m."""
    return h_allow / (mass * delta_v)


__all__ = ["gravity_gradient", "gravity_gradient_max", "gravity_gradient_vector",
           "gravity_gradient_search", "aero_torque", "aero_torque_circular", "aero_force",
           "srp_torque", "srp_force", "magnetic_torque", "magnetic_torque_vector", "worst_case",
           "WorstCase", "principal_moments", "thrust_misalignment", "thrust_angular_impulse",
           "max_offset_for_momentum", "asdict"]
