"""Grün flux, mass-diameter conversion, focusing and Earth shielding."""
import math

import numpy as np
import pytest

from mmod_testutil import H_D3, TABLE_J5
from c2o_mmod import meteoroid
from c2o_mmod._core import YEAR_S


@pytest.mark.parametrize("m_g,d_cm,n", TABLE_J5)
def test_grun_reproduces_ecss_table_j5(m_g, d_cm, n):
    got = meteoroid.grun_flux(m_g * 1e-3) * YEAR_S
    assert got == pytest.approx(n, rel=0.005)          # table printed to 3 figures
    assert meteoroid.diameter_from_mass(m_g * 1e-3, 2500.0) * 100 == pytest.approx(d_cm, rel=0.006)


def test_grun_per_second_is_published_form_over_julian_year():
    m = np.logspace(-15, 0, 16) * 1e-3
    assert np.allclose(meteoroid.grun_flux(m) * 3.15576e7, meteoroid.grun_flux_per_year(m), rtol=1e-12)
    assert np.all(np.diff(meteoroid.grun_flux(m)) < 0)            # cumulative: decreasing


def test_mass_diameter_round_trip_and_piecewise_branch():
    for d in (1e-6, 5e-5, 4e-4, 5e-3):
        m = meteoroid.mass_from_diameter(d)
        rho = meteoroid.density_model("spenvis_piecewise")(m)
        assert (6 * m / (math.pi * rho)) ** (1 / 3) == pytest.approx(d, rel=1e-12)
    # between 2.67 and 3.37 mm no density of the piecewise model is self-consistent (the jump D3
    # 15.1.3 describes); the fallback takes the lowest density, as D3's met_mass_from_d does
    assert meteoroid.mass_from_diameter(3e-3) == pytest.approx(500.0 * math.pi / 6 * 3e-3 ** 3, rel=1e-12)
    # at a perforating size of 0.393 mm the density is 1.0 g/cm3 (D3 15.1.3: m ~ 3e-5 g)
    m = meteoroid.mass_from_diameter(0.39270616532855435e-3)
    assert m * 1e3 == pytest.approx(3.171e-5, rel=1e-3)               # D3 T15.met_mass_at_dc1p5_g


def test_focusing_shielding_d3_values():
    g = meteoroid.focusing_factor(H_D3)
    xi = meteoroid.shielding_mean(H_D3)
    eta = meteoroid.shielding_angle(H_D3)
    assert round(g, 3) == 1.941 and round(xi, 3) == 0.669 and round(math.degrees(eta), 1) == 70.2   # D3 R15.1
    assert meteoroid.sphere_visible_fraction(eta) == pytest.approx(xi, abs=1e-5)                    # D3 M1


def test_ecss_table_j6_interpolation_and_closed_forms():
    f = meteoroid.ecss_table_factors(400e3)
    assert (f["G_bar"], f["sf"], f["K"]) == pytest.approx((2.00, 0.63, 1.09))
    # the closed forms sit within 3 % (G) and 0.02 (sf) of the table at every LEO row
    for h, gb, sf in [(400, 2.00, 0.63), (800, 1.94, 0.70), (1000, 1.92, 0.72), (2000, 1.81, 0.79)]:
        assert meteoroid.focusing_factor(h * 1e3) == pytest.approx(gb, rel=0.03)
        assert meteoroid.shielding_mean(h * 1e3) == pytest.approx(sf, abs=0.03)
    with pytest.raises(ValueError):
        meteoroid.ecss_table_factors(50e3)


@pytest.mark.parametrize("normal", [(0, 0, 1), (0, 0, -1), (1, 0, 0), (0, 1, 0), (0.6, 0, 0.8), (0, -0.6, -0.8)])
def test_unblocked_fraction_view_factor_vs_grid(normal):
    eta = meteoroid.shielding_angle(H_D3)
    closed = meteoroid.unblocked_fraction(normal, eta, "closed")
    grid = meteoroid.unblocked_fraction(normal, eta, "grid")
    assert closed == pytest.approx(grid, abs=5e-4)


def test_unblocked_fraction_limits():
    eta = meteoroid.shielding_angle(H_D3)
    assert meteoroid.unblocked_fraction((0, 0, 1), eta) == pytest.approx(1.0)
    assert meteoroid.unblocked_fraction((0, 0, -1), eta) == pytest.approx(math.cos(eta) ** 2, rel=1e-12)
    # D3 R15.2 (grid): 1.000 / 0.711 / 0.115
    assert round(meteoroid.unblocked_fraction((1, 0, 0), eta, "grid"), 3) == 0.711
    assert round(meteoroid.unblocked_fraction((0, 0, -1), eta, "grid"), 3) == 0.115
    # the average over the six faces of a cube is the mean shielding factor only for a sphere: check
    # the sphere instead, by averaging the closed form over random normals
    rng = np.random.default_rng(1)
    v = rng.normal(size=(4000, 3))
    v /= np.linalg.norm(v, axis=1)[:, None]
    mean = np.mean([meteoroid.unblocked_fraction(n, eta) for n in v])
    assert mean == pytest.approx(meteoroid.shielding_mean(H_D3), abs=0.01)


def test_density_models():
    assert meteoroid.density_model("ecss_annex_j")(1e-9) == pytest.approx(2500.0)
    assert meteoroid.density_model(1000.0)(1e-3) == pytest.approx(1000.0)
    with pytest.raises(KeyError):
        meteoroid.density_model("lead")
    with pytest.raises(ValueError):
        meteoroid.shielding_angle(50e3)
