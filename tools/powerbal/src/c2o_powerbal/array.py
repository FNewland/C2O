"""Solar array: plane-of-array constant K, ageing, and generation by attitude.

Plane-of-array constant (TOOL_MAP T7, the loss stack of ``eps.yaml``)::

    K = S eta_cell I_d [1 + gamma (T - T_ref)] eta_MPPT eta_harn L_age

Generation of a face is ``K A max(0, n . s)``. For the nominal nadir attitude
of EOSAT-1 (ruling Q4: +Z zenith, -Z nadir, +X near the velocity, orbit
normal along body Y) the Sun in body axes is::

    s = (cos b sin phi, sin b, cos b cos phi),   phi = 0 at orbit noon,

and the spacecraft is sunlit while |phi| < phi_s = pi (1 - f_ecl). Wings on
a single-axis drive about Y see cos(beta) when tracking. The closed forms of
the orbit average (:func:`orbit_average`) are checked by quadrature
(:func:`orbit_average_numeric`) in the tests.
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field

import numpy as np

S_1AU = 1361.0  # W/m^2, c2o_core.constants.SOLAR_CONSTANT_1AU (Kopp and Lean 2011)

FACES = ("px", "mx", "py", "my", "pz", "mz")
# outward normals in body axes
NORMALS = {"px": (1, 0, 0), "mx": (-1, 0, 0), "py": (0, 1, 0), "my": (0, -1, 0),
           "pz": (0, 0, 1), "mz": (0, 0, -1)}
WING_LAWS = ("track", "fixed", "none")


@dataclass
class LossStack:
    """Array performance loss stack. Temperatures in K, coefficients per K."""
    cell_efficiency: float
    inherent_degradation: float = 1.0
    temp_coeff_per_k: float = 0.0
    temp_ref_k: float = 301.15
    array_temp_k: float = 301.15
    mppt_efficiency: float = 1.0
    harness_efficiency: float = 1.0
    annual_degradation: float = 0.0
    life_years: float = 0.0
    age_law: str = "linear"          # "linear" (eps_basic) or "compounded" (D1)
    solar_constant: float = S_1AU

    def temp_factor(self, temp_k: float | None = None) -> float:
        t = self.array_temp_k if temp_k is None else temp_k
        return 1.0 + self.temp_coeff_per_k * (t - self.temp_ref_k)

    def age_factor(self, years: float | None = None, law: str | None = None) -> float:
        return age_factor(self.annual_degradation, self.life_years if years is None else years,
                          law or self.age_law)

    def k_bol(self, temp_k: float | None = None) -> float:
        return (self.solar_constant * self.cell_efficiency * self.inherent_degradation
                * self.temp_factor(temp_k) * self.mppt_efficiency * self.harness_efficiency)

    def k(self, years: float | None = None, temp_k: float | None = None,
          extra_factor: float = 1.0) -> float:
        """K at ``years`` of ageing (default: end of life); ``extra_factor`` multiplies
        (for example a radiation remaining factor that replaces the age law)."""
        return self.k_bol(temp_k) * self.age_factor(years) * extra_factor

    def to_dict(self) -> dict:
        return asdict(self)


def age_factor(annual: float, years: float, law: str = "linear") -> float:
    """Array age factor: ``1 - a n`` (linear, as eps_basic) or ``(1 - a)^n`` (D1 L_d)."""
    if law == "linear":
        return 1.0 - annual * years
    if law == "compounded":
        return (1.0 - annual) ** years
    raise ValueError(f"age_law must be linear or compounded, not {law!r}")


@dataclass
class ArrayGeometry:
    """Cell areas (m^2) of the six body faces and of two wings on a drive about body Y."""
    faces: dict = field(default_factory=lambda: {f: 0.0 for f in FACES})
    wing_py: float = 0.0
    wing_my: float = 0.0
    wing_law: str = "track"           # track | fixed | none
    wing_angle_rad: float = 0.0       # fixed wings: normal (cos th, 0, sin th), cells on one face

    def __post_init__(self):
        self.faces = {f: float(self.faces.get(f, 0.0)) for f in FACES}
        if self.wing_law not in WING_LAWS:
            raise ValueError(f"wing_law must be one of {WING_LAWS}")

    @property
    def wing_area(self) -> float:
        return self.wing_py + self.wing_my

    @property
    def body_area(self) -> float:
        return sum(self.faces.values())

    def with_wing_area(self, total: float) -> "ArrayGeometry":
        g = ArrayGeometry(dict(self.faces), total / 2, total / 2, self.wing_law, self.wing_angle_rad)
        return g


def sun_body(beta_rad: float, phi_rad):
    """Sun unit vector in body axes for the nadir attitude (phi = 0 at orbit noon)."""
    cb, sb = math.cos(beta_rad), math.sin(beta_rad)
    phi = np.asarray(phi_rad, dtype=float)
    return np.stack([cb * np.sin(phi), sb * np.ones_like(phi), cb * np.cos(phi)], axis=-1)


def instantaneous(geom: ArrayGeometry, k: float, beta_rad: float, phi_rad,
                  f_ecl: float | None = None) -> dict:
    """Generation by component (W) at orbit angle(s) ``phi`` (0 in eclipse if f_ecl given)."""
    s = sun_body(beta_rad, phi_rad)
    lit = np.ones(s.shape[:-1])
    if f_ecl is not None:
        phi_s = math.pi * (1.0 - f_ecl)
        lit = (np.abs(np.asarray(phi_rad, dtype=float)) < phi_s).astype(float)
    out = {}
    for f in FACES:
        n = np.array(NORMALS[f], dtype=float)
        out[f] = k * geom.faces[f] * np.maximum(0.0, s @ n) * lit
    if geom.wing_law == "track":
        il = np.sqrt(np.maximum(0.0, 1.0 - s[..., 1] ** 2))
    elif geom.wing_law == "fixed":
        th = geom.wing_angle_rad
        il = np.maximum(0.0, math.cos(th) * s[..., 0] + math.sin(th) * s[..., 2])
    else:
        il = np.zeros(s.shape[:-1])
    out["wings"] = k * geom.wing_area * il * lit
    return out


def _wrap(phi):
    return (np.asarray(phi, dtype=float) + math.pi) % (2 * math.pi) - math.pi


def orbit_average(geom: ArrayGeometry, k: float, beta_rad: float, f_ecl: float) -> dict:
    """Closed-form orbit-average generation by component, W (tracking wings or none).

    +/-Y: area |sin b| (1 - f) on the face that sees the Sun; +Z: cos b 2 sin(min(phi_s, pi/2))/(2 pi);
    -Z: cos b 2 max(0, 1 - sin phi_s)/(2 pi) when phi_s > pi/2; +/-X: cos b (1 - cos phi_s)/(2 pi);
    tracked wings: cos b (1 - f).
    """
    if geom.wing_law == "fixed":
        return orbit_average_numeric(geom, k, beta_rad, f_ecl)
    a = geom.faces
    phi_s = math.pi * (1.0 - f_ecl)
    cb, sb = math.cos(beta_rad), math.sin(beta_rad)
    two_pi = 2 * math.pi
    out = {
        "py": k * a["py"] * max(0.0, sb) * (1 - f_ecl),
        "my": k * a["my"] * max(0.0, -sb) * (1 - f_ecl),
        "pz": k * a["pz"] * cb * 2 * math.sin(min(phi_s, math.pi / 2)) / two_pi,
        "mz": k * a["mz"] * cb * 2 * max(0.0, 1 - math.sin(phi_s)) / two_pi if phi_s > math.pi / 2 else 0.0,
        "px": k * a["px"] * cb * (1 - math.cos(phi_s)) / two_pi,
        "mx": k * a["mx"] * cb * (1 - math.cos(phi_s)) / two_pi,
        "wings": k * geom.wing_area * cb * (1 - f_ecl) if geom.wing_law == "track" else 0.0,
    }
    return out


def orbit_average_numeric(geom: ArrayGeometry, k: float, beta_rad: float, f_ecl: float,
                          n: int = 20000) -> dict:
    """Midpoint quadrature over the orbit angle (independent route; any wing law)."""
    phi = -math.pi + 2 * math.pi * (np.arange(n) + 0.5) / n
    inst = instantaneous(geom, k, beta_rad, phi, f_ecl)
    return {c: float(np.mean(v)) for c, v in inst.items()}


def total(d: dict) -> float:
    return float(sum(d.values()))


def sunlit_average(geom: ArrayGeometry, k: float, beta_rad: float, f_ecl: float) -> float:
    """Average generation over the sunlit arc, W."""
    return total(orbit_average(geom, k, beta_rad, f_ecl)) / (1.0 - f_ecl)


def peak(geom: ArrayGeometry, k: float, beta_rad: float, n: int = 36001) -> tuple[float, float]:
    """(peak instantaneous generation W, orbit angle rad from noon) ignoring eclipse."""
    phi = np.linspace(-math.pi, math.pi, n)
    p = sum(instantaneous(geom, k, beta_rad, phi).values())
    i = int(np.argmax(p))
    lo, hi = phi[max(i - 1, 0)], phi[min(i + 1, n - 1)]
    for _ in range(60):                      # golden-section refinement
        m1, m2 = lo + (hi - lo) * 0.382, lo + (hi - lo) * 0.618
        f1 = _at(geom, k, beta_rad, m1)
        f2 = _at(geom, k, beta_rad, m2)
        if f1 < f2:
            lo = m1
        else:
            hi = m2
    x = 0.5 * (lo + hi)
    return _at(geom, k, beta_rad, x), float(x)


def _at(geom, k, beta_rad, phi) -> float:
    return float(sum(v[0] for v in instantaneous(geom, k, beta_rad, np.array([phi])).values()))


def profile(geom: ArrayGeometry, k: float, beta_rad: float, f_ecl: float, period_s: float,
            dt_s: float) -> tuple[np.ndarray, np.ndarray]:
    """Generation over one orbit starting at orbit noon: (t s, P W)."""
    n = max(1, int(round(period_s / dt_s)))
    t = (np.arange(n) + 0.5) * period_s / n
    phi = _wrap(2 * math.pi * t / period_s)
    p = sum(instantaneous(geom, k, beta_rad, phi, f_ecl).values())
    return t, np.asarray(p)


def tumbling_average(body_area_m2: float, k: float, f_ecl: float, cos_beta: float = 1.0) -> float:
    """Random tumbling convex body: mean projected area = cell area / 4 (Cauchy).

    ``cos_beta`` reproduces the simulator's fallback law (which multiplies by |cos beta|);
    leave at 1 for the physical average.
    """
    return k * body_area_m2 / 4.0 * (1.0 - f_ecl) * cos_beta


def wing_area_for(p_needed_avg_w: float, geom: ArrayGeometry, k: float, beta_rad: float,
                  f_ecl: float) -> float:
    """Total tracked-wing area that makes the orbit-average generation equal ``p_needed_avg_w``."""
    body = total(orbit_average(geom.with_wing_area(0.0), k, beta_rad, f_ecl))
    return (p_needed_avg_w - body) / (k * math.cos(beta_rad) * (1.0 - f_ecl))
