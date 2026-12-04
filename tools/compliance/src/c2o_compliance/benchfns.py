"""Functions called by the benchmark files (``method: c2o_compliance.benchfns:<name>``).

Each takes SI inputs (as parsed by c2o_core.bench) and returns one number in the unit the
benchmark states.
"""
from __future__ import annotations

import math

from ._core import YEAR
from . import atmosphere as atm
from . import casualty as cas
from . import collision as col
from . import disposal as dsp
from . import lifetime as lt


def exponential_numeric_over_closed_form(h0_m, h1_m, B, rho_base, h_base_m, H_m):
    """Numerical lifetime over the closed form, one exponential layer (1.0 when they agree)."""
    layer = atm.Exponential(rho_base, h_base_m, H_m)
    num = lt.lifetime_circular(h0_m, B, lambda h, t: layer(h), h_stop=h1_m)
    return num / lt.lifetime_exponential_closed_form(h0_m, h1_m, B, layer)


def canx7_years(altitude_m, start_year, mass_kg, sail_area_m2):
    return lt.canx7_lifetime(altitude_m, start_year, mass_kg, sail_area_m2)


def cira72_lifetime_years(apogee_m, perigee_m, B, scale, reentry_m):
    return lt.lifetime(apogee_m, perigee_m, B, lt.density_fn("cira72", scale=scale), reentry_m)


def casualty_expectation_band(dca_m2, inclination_deg):
    dens, _ = cas.population_density("spacecdf_band", inclination_deg)
    return cas.casualty_expectation(dca_m2, dens)


def casualty_area_of(areas_m2):
    return sum(cas.fragment_casualty_area(a) for a in areas_m2)


def ti_tank_casualty_area(volume_m3, wall_m, material_density):
    r = (3 * volume_m3 / (4 * math.pi)) ** (1 / 3)
    m = material_density * 4 * math.pi * r * r * wall_m
    area, _ = cas.mean_projected_area("sphere_shell", radius=r)
    frag = cas.Fragment("tank", m, area)
    return frag.evaluate()["casualty_area_m2"]


def poisson_probability(flux_per_m2_yr, area_m2, duration_s):
    return col.probability(col.expected_impacts(flux_per_m2_yr, area_m2, duration_s / YEAR))


def catalogued_flux_per_km2_yr(spatial_density_per_km3, v_rel_m_s):
    return col.flux_from_spatial_density(spatial_density_per_km3, v_rel_m_s) * 1e6


def pc_ops_from_esa_curve(p_ref, am_ref_m2_kg, m_ref_kg, cd, area_m2, duration_s, altitude_m):
    """books/L2 C4: flux calibrated on ESA's 6U curve, applied to EOSAT-1's tumbling area."""
    B_ref = 1.0 / (cd * am_ref_m2_kg)
    t_ref = lt.lifetime_circular(altitude_m, B_ref, lt.density_fn("cira72", scale=1.0))
    flux = col.flux_from_reference(p_ref, am_ref_m2_kg * m_ref_kg, t_ref)
    return col.probability(col.expected_impacts(flux, area_m2, duration_s / YEAR))


def disposal_dv(altitude_m, perigee_m):
    return dsp.perigee_lowering_dv(altitude_m, perigee_m)
