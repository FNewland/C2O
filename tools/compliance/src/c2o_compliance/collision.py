"""Collision exposure: flux x area x time and the Poisson probability of at least one impact.

* flux from a spatial density S (objects per km^3) and a mean relative speed v:
  F = S v (kinetic theory; books/L2 Chapter 9, O3 Chapter 5);
* collision cross-section of two bodies (sqrt(A1) + sqrt(A2))^2, or pi HBR^2 for a hard-body
  radius;
* expected impacts N = F A t (NASA-HDBK-8719.14 4.6.4.1 eq. 4-6-1, summed over phases) and
  P = 1 - exp(-N);
* a flux calibrated from a published cumulative probability of a reference object
  (F = -ln(1 - P_ref) / (A_ref T_ref)), the route books/L2 uses with ESA's small-satellite curve.

Fluxes are per m^2 per year; spatial densities per km^3; speeds in m/s. c2o_core.units has no
flux or number-density dimension yet, so case files give them as numbers in keys whose names
carry the unit (``flux_per_m2_yr``, ``spatial_density_per_km3``).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from ._core import YEAR
from . import spacecdf


def flux_from_spatial_density(s_per_km3: float, v_rel_m_s: float) -> float:
    """F = S v, per m^2 per year."""
    return s_per_km3 * (v_rel_m_s / 1e3) * YEAR * 1e-6


def cross_section(a1_m2: float, a2_m2: float = 0.0) -> float:
    return (math.sqrt(a1_m2) + math.sqrt(a2_m2)) ** 2


def hard_body_area(hbr_m: float) -> float:
    return math.pi * hbr_m * hbr_m


def expected_impacts(flux_per_m2_yr: float, area_m2: float, years: float) -> float:
    return flux_per_m2_yr * area_m2 * years


def probability(n_expected: float) -> float:
    """P(at least one) = 1 - exp(-N) (expm1 keeps small values exact)."""
    return -math.expm1(-n_expected)


def flux_from_reference(p_ref: float, area_ref_m2: float, years_ref: float) -> float:
    """Inverse Poisson: the flux that gives P_ref to an object of A_ref over T_ref."""
    return -math.log1p(-p_ref) / (area_ref_m2 * years_ref)


def spacecdf_flux_large(altitude_m: float) -> float:
    """SpaceCDF's screening flux of catalogued objects (>= 10 cm), per m^2 per year."""
    return float(spacecdf.disposal()._flux_large_per_m2_yr(altitude_m / 1e3))


@dataclass
class Phase:
    name: str
    flux: float            # per m^2 per year
    area: float            # m^2
    years: float
    measure: str = ""

    def evaluate(self) -> dict:
        n = expected_impacts(self.flux, self.area, self.years)
        return {"name": self.name, "measure": self.measure, "flux_per_m2_yr": self.flux,
                "area_m2": self.area, "years": self.years, "expected_impacts": n,
                "probability": probability(n), "probability_linear": n}
