"""Atomic-oxygen flux, fluence and erosion.

Flux onto one side of a flat plate in a drifting Maxwellian gas (number density
n, bulk speed V relative to the plate, temperature T, molecular mass m)::

    Gamma = n c / (2 sqrt(pi)) [exp(-(s cos)^2) + sqrt(pi) s cos (1 + erf(s cos))]
    c = sqrt(2 k T / m),  s = V / c

with ``cos`` the cosine between the plate's outward normal and the direction the
gas comes from. The same closed form is Bourassa and Gillis (1992) Eq. 8 written
with the mean speed <c> = 2c/sqrt(pi). Limits: cold beam (s -> inf) n V max(cos, 0);
stationary gas (s -> 0) n <c>/4; side face (cos = 0) n c/(2 sqrt(pi)).

Fluence ``F = integral Gamma dt``; erosion depth ``d = E_y F`` with the erosion
yield E_y in cm^3/atom (``data/erosion_yields.yaml``). Internally SI: m^-3, m/s,
m^-2 s^-1, m^-2, m^3/atom, m. Book units (cm^-2 s^-1, atoms/cm^2, um) are
produced by the case runner for printing only.
"""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np
from scipy.special import erf

from . import datafiles
from ._core import constants as C
from .atmosphere import M_O

K_B = float(C.K_BOLTZMANN)
CM3 = 1e-6          # m^3 per cm^3


def most_probable_speed(T: float, m: float = M_O) -> float:
    """c = sqrt(2 k T / m), m/s."""
    return math.sqrt(2 * K_B * T / m)


def mean_speed(T: float, m: float = M_O) -> float:
    """<c> = sqrt(8 k T / (pi m)), m/s (Bourassa and Gillis 1992)."""
    return math.sqrt(8 * K_B * T / (math.pi * m))


def speed_ratio(V: float, T: float, m: float = M_O) -> float:
    return V / most_probable_speed(T, m)


def flux(n, V, T, cos_theta, m: float = M_O):
    """Drifting-Maxwellian number flux onto one side of a plate (m^-2 s^-1)."""
    n = np.asarray(n, float)
    c = np.sqrt(2 * K_B * np.asarray(T, float) / m)
    sc = (np.asarray(V, float) / c) * np.asarray(cos_theta, float)
    out = n * c / (2 * np.sqrt(np.pi)) * (np.exp(-sc ** 2) + np.sqrt(np.pi) * sc * (1 + erf(sc)))
    return float(out) if np.ndim(out) == 0 else out


def flux_cold_beam(n, V, cos_theta):
    """Hyperthermal limit: n V max(cos, 0)."""
    out = np.asarray(n, float) * np.asarray(V, float) * np.maximum(np.asarray(cos_theta, float), 0.0)
    return float(out) if np.ndim(out) == 0 else out


def flux_ratio(V: float, T: float, cos_theta: float, m: float = M_O) -> float:
    """Flux at ``cos_theta`` over the cold-beam ram flux n V."""
    return flux(1.0, V, T, cos_theta, m) / V


def side_face_ratio(V: float, T: float, m: float = M_O) -> float:
    """Flux on a surface parallel to the ram direction over the head-on flux."""
    return flux(1.0, V, T, 0.0, m) / flux(1.0, V, T, 1.0, m)


def tumbling_flux(n, V, T, m: float = M_O, npts: int = 2001):
    """Flux on one side of a plate averaged over random orientation: (1/2) int Gamma dcos.

    Cold-beam limit n V / 4 (a randomly oriented one-sided plate sees the beam
    projected on average onto a quarter of its area).
    """
    mu = np.linspace(-1.0, 1.0, npts)
    g = flux(1.0, V, T, mu, m)
    return np.asarray(n, float) * 0.5 * np.trapezoid(g, mu)


def mc_flux(n: float, V: float, T: float, cos_theta: float, m: float = M_O,
            samples: int = 2_000_000, seed: int = 3) -> float:
    """Monte Carlo check of :func:`flux` (sampled velocities in the plate frame)."""
    rng = np.random.default_rng(seed)
    sig = math.sqrt(K_B * T / m)
    vx = rng.normal(-V * cos_theta, sig, samples)
    return n * float(np.mean(np.clip(-vx, 0, None)))


# ------------------------------------------------------------------ yields and erosion
@lru_cache(maxsize=1)
def _yields() -> dict:
    return datafiles.read_yaml("erosion_yields")


def yield_sets() -> list[str]:
    return list(_yields()["sets"])


def erosion_yield(material: str, yield_set: str = "misse2") -> float:
    """E_y in m^3/atom for a material of a named set."""
    sets = _yields()["sets"]
    if yield_set not in sets:
        raise KeyError(f"erosion-yield set must be one of {sorted(sets)}")
    mats = sets[yield_set]["materials"]
    if material not in mats:
        raise KeyError(f"{material!r} not in set {yield_set!r}: {sorted(mats)}")
    return float(mats[material]["ey"]) * 1e-24 * CM3


def yield_entry(material: str, yield_set: str = "misse2") -> dict:
    return dict(_yields()["sets"][yield_set]["materials"][material])


def yield_source(yield_set: str) -> dict:
    s = _yields()["sets"][yield_set]
    return {k: s[k] for k in ("source", "url", "checked", "status") if k in s}


def erosion_depth(ey_m3: float, fluence_m2: float) -> float:
    """Recession d = E_y F (m)."""
    return ey_m3 * fluence_m2


def erosion_yield_from_mass_loss(dm_kg: float, area_m2: float, density_kg_m3: float,
                                 fluence_m2: float) -> float:
    """E_y = dM / (A rho F) (m^3/atom), the definition used for flight samples."""
    return dm_kg / (area_m2 * density_kg_m3 * fluence_m2)


def fluence_from_witness(depth_m: float, ey_m3: float) -> float:
    """AO fluence from the recession of a witness of known yield (Kapton H), F = d / E_y."""
    return depth_m / ey_m3


def time_to_erode(thickness_m: float, ey_m3: float, flux_m2_s: float) -> float:
    """Seconds to erode ``thickness_m`` at a constant flux."""
    return thickness_m / (ey_m3 * flux_m2_s)
