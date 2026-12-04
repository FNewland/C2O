"""Collision exposure: flux, cross-section, Poisson law, SpaceCDF ISED check as a second route."""
import math

import pytest

from c2o_compliance import collision as col
from c2o_compliance import lifetime as lt


def test_poisson_and_inverse():
    assert col.probability(1.0) == pytest.approx(1 - math.exp(-1))
    assert col.probability(1e-6) == pytest.approx(1e-6, rel=1e-6)           # small-N limit
    f = col.flux_from_reference(1.2e-4, 0.112, 2.5793)
    assert col.probability(col.expected_impacts(f, 0.112, 2.5793)) == pytest.approx(1.2e-4, rel=1e-12)
    assert f == pytest.approx(1.2e-4 / (0.112 * 2.5793), rel=1e-4)         # L2 linear route


def test_flux_and_cross_section():
    f = col.flux_from_spatial_density(5e-8, 7600.0)
    assert round(f * 1e6, 2) == 11.99                                        # L2 C2a, per km2 per yr
    assert round(col.cross_section(0.214, 1.0), 2) == 2.14                   # L2 C2h
    assert col.hard_body_area(0.5) * 1e-6 * f * 1e6 == pytest.approx(9.42e-6, rel=2e-3)   # L2 C2b


def test_flux_second_route_discos_ratio():
    """L2 C4: DISCOS ratio x catalogued flux within 5 % of the ESA-curve calibration."""
    t6 = lt.lifetime_circular(513e3, 1 / (2.2 * 0.0112), lt.density_fn("cira72", scale=1.0))
    f_esa = col.flux_from_reference(1.2e-4, 0.112, t6)
    ratio = (68450 + 1.5e6) / 47450
    f_discos = col.flux_from_spatial_density(5e-8 * ratio, 7600.0)
    assert round(f_esa, 6) == pytest.approx(4.15e-4, abs=1e-6)
    assert round(f_discos, 6) == pytest.approx(3.96e-4, abs=1e-6)
    assert abs(f_discos / f_esa - 1) < 0.05


def test_spacecdf_assess_disposal_pc_large(spacecdf_ok):
    d = lt.spacecdf.disposal()
    out = d.assess_disposal(altitude_km=513.0, mass_kg=12.0, operations_years=2.0, bus_area_m2=0.07)
    p = col.probability(col.expected_impacts(col.spacecdf_flux_large(513e3), 0.07, 2.0))
    assert p == pytest.approx(out.collision_probability_large, rel=1e-3)
    check = next(c for c in out.checks if c["id"] == "ISED-DM-03")
    assert check["pass"] == (p < 1e-3)


def test_phase_evaluate():
    d = col.Phase("x", 1e-3, 2.0, 5.0, "collision_probability_small_ops").evaluate()
    assert d["expected_impacts"] == pytest.approx(0.01)
    assert d["probability"] == pytest.approx(1 - math.exp(-0.01))
