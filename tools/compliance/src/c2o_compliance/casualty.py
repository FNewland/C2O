"""Re-entry casualty area and casualty expectation from a list of surviving fragments.

Definitions (NASA-HDBK-8719.14 4.8.2.1; ESA ESSB-ST-U-004):

* a fragment counts when its impact kinetic energy is at least 15 J; impact speed is the
  sea-level terminal speed v_t = sqrt(2 m g / (rho_0 C_D A)), so KE = m^2 g / (rho_0 C_D A);
* casualty area of n identical fragments A_c = n (sqrt(0.36 m^2) + sqrt(A))^2, 0.36 m^2 being
  the cross-section of a standing person seen from above;
* casualty expectation E_c = A_c x population density under the ground track.

A fragment's area is its mean projected area S/4 (Cauchy's theorem for convex bodies, the
tumbling assumption of books/L2 Chapter 8). Shapes: ``sphere`` (solid, radius from mass and
density or given), ``sphere_shell`` (radius), ``disc`` (radius; thickness from mass and
density), ``cylinder`` (radius, length), ``box`` (three edges), or a given ``area``.

The demise analysis itself (which parts survive) is not done here: survivors come from the
user, from SpaceCDF's material rules (:func:`spacecdf_screen`) or from an imported DAS or
DRAMA/SARA result. Without a published comparison the survivor list is an engineering estimate.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from ._core import G0
from . import spacecdf

HUMAN_AREA_M2 = 0.36          # NASA-HDBK-8719.14 4.8.2.1; ESSB-ST-U-004
KE_THRESHOLD_J = 15.0         # ESSB-ST-U-004; NASA-STD-8719.14
RHO_SEA_LEVEL = 1.225         # kg/m^3, standard atmosphere
WORLD_POPULATION = 8.2e9      # books/L2 Chapter 8 [ASSUMPTION: world mean]
EARTH_SURFACE_KM2 = 5.10e8
WORLD_MEAN_DENSITY_KM2 = WORLD_POPULATION / EARTH_SURFACE_KM2   # 16.08 per km^2


def mean_projected_area(shape: str, *, mass: float | None = None, density: float | None = None,
                        radius: float | None = None, length: float | None = None,
                        edges: tuple[float, float, float] | None = None) -> tuple[float, dict]:
    """Mean projected area S/4 (m^2) of a convex body, and the derived geometry."""
    if shape == "sphere":
        r = radius if radius is not None else (3 * mass / (4 * math.pi * density)) ** (1 / 3)
        return math.pi * r * r, {"radius_m": r}
    if shape == "sphere_shell":
        return math.pi * radius * radius, {"radius_m": radius}
    if shape == "disc":
        t = mass / (density * math.pi * radius * radius)
        s = 2 * math.pi * radius ** 2 + 2 * math.pi * radius * t
        return s / 4, {"radius_m": radius, "thickness_m": t, "surface_m2": s}
    if shape == "cylinder":
        s = 2 * math.pi * radius ** 2 + 2 * math.pi * radius * length
        return s / 4, {"radius_m": radius, "length_m": length, "surface_m2": s}
    if shape == "box":
        a, b, c = edges
        s = 2 * (a * b + b * c + a * c)
        return s / 4, {"surface_m2": s}
    raise ValueError(f"unknown shape {shape!r}")


def impact_energy(mass: float, area: float, cd: float = 1.0, rho0: float = RHO_SEA_LEVEL) -> tuple[float, float]:
    """(terminal speed m/s, kinetic energy J) at sea level."""
    vt = math.sqrt(2 * mass * G0 / (rho0 * cd * area))
    return vt, 0.5 * mass * vt * vt


def fragment_casualty_area(area: float, n: int = 1, human_area: float = HUMAN_AREA_M2) -> float:
    return n * (math.sqrt(human_area) + math.sqrt(area)) ** 2


@dataclass
class Fragment:
    name: str
    mass: float                 # kg, each
    area: float                 # m^2, mean projected area, each
    n: int = 1
    cd: float = 1.0
    impact_energy_j: float | None = None    # given (imported tool) instead of the terminal-speed estimate
    geometry: dict = field(default_factory=dict)

    def evaluate(self, ke_threshold: float = KE_THRESHOLD_J, human_area: float = HUMAN_AREA_M2) -> dict:
        vt, ke = impact_energy(self.mass, self.area, self.cd)
        if self.impact_energy_j is not None:
            ke = float(self.impact_energy_j)
        counted = ke >= ke_threshold
        return {"name": self.name, "n": self.n, "mass_kg": self.mass, "area_m2": self.area,
                "impact_speed_m_s": vt, "impact_energy_j": ke, "counted": counted,
                "casualty_area_m2": fragment_casualty_area(self.area, self.n, human_area) if counted else 0.0,
                **{k: v for k, v in self.geometry.items()}}


def casualty_area(fragments: list[Fragment], ke_threshold: float = KE_THRESHOLD_J,
                  human_area: float = HUMAN_AREA_M2) -> tuple[float, list[dict]]:
    rows = [f.evaluate(ke_threshold, human_area) for f in fragments]
    return sum(r["casualty_area_m2"] for r in rows), rows


def casualty_expectation(area_m2: float, population_density_km2: float) -> float:
    return area_m2 * population_density_km2 * 1e-6


def population_density(model: str | float, inclination_deg: float | None = None) -> tuple[float, str]:
    """People per km^2 under the ground track and a text for the basis.

    ``world_mean``: 8.2e9 / 5.10e8 km^2 = 16.08 (books/L2 Chapter 8 assumption).
    ``spacecdf_band``: SpaceCDF's orbit-averaged 2030 density by inclination band (screening).
    A number is taken as given.
    """
    if isinstance(model, (int, float)) and not isinstance(model, bool):
        return float(model), "given"
    if model == "world_mean":
        return WORLD_MEAN_DENSITY_KM2, "world mean 8.2e9 people / 5.10e8 km2 [ASSUMPTION]"
    if model == "spacecdf_band":
        if inclination_deg is None:
            raise ValueError("spacecdf_band needs the inclination")
        inc = abs(float(inclination_deg))
        inc = 180.0 - inc if inc > 90 else inc
        bands = spacecdf.debris().POPULATION_DENSITY_KM2
        dens = next(d for lim, d in bands if inc <= lim)
        return float(dens), f"SpaceCDF 2030 band density for i = {inclination_deg:g} deg (screening)"
    raise ValueError(f"unknown population model {model!r}")


def spacecdf_screen(components: list[dict], inclination_deg: float) -> dict:
    """SpaceCDF ``reentry_casualty`` (material survival rules, DAS-like screening)."""
    return spacecdf.debris().reentry_casualty(components, inclination_deg)
