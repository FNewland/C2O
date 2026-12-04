"""NASA-90, flux conventions, tables and the particle-in-a-box check."""
import math

import numpy as np
import pytest

from mmod_testutil import H_D3, I_D3, S_D3, YEAR_D3
from c2o_mmod import debris
from c2o_mmod._core import YEAR_S


def test_nasa90_d3_reference_sizes():
    """books/D3 R15.5: tumbling-plate flux at 0.01, 0.1, 1, 10 cm (m^-2 yr^-1)."""
    for d_cm, ref in [(0.01, 3.13157634653841), (0.1, 0.009909326923999524), (1.0, 4.276709933554122e-05),
                      (10.0, 4.77950448317209e-06)]:
        got = debris.nasa90_flux(d_cm / 100, H_D3, I_D3, YEAR_D3, S_D3) * YEAR_S
        assert got == pytest.approx(ref, rel=1e-12)


def test_nasa90_h_function_tm4527_form():
    """Second route for H(d): TM-4527 eq. 7-7 writes [10^exp(-(log d - 0.78)^2 / 0.637^2)]^(1/2)."""
    d = np.logspace(-4, 2, 61)
    tm = (10 ** np.exp(-(np.log10(d) - 0.78) ** 2 / 0.637 ** 2)) ** 0.5
    f = np.array([debris.nasa90_flux(x / 100, 500e3, math.radians(60), 1988.0, 140.0) for x in d])
    # with Psi(60) = 1.09, t = 1988 (g1 = g2 = 1), the bracket is F1 + F2
    phi1 = 10 ** (500 / 200 - 140 / 140 - 1.5)
    br = 1.22e-5 * d ** -2.5 + 8.1e10 * (d + 700) ** -6
    assert np.allclose(f * YEAR_S, tm * phi1 / (1 + phi1) * 1.09 * br, rtol=2e-3)   # 0.637^2 = 0.40577 vs 0.406


def test_nasa90_growth_and_inclination():
    assert debris.growth_factors(1988.0) == (1.0, 1.0)
    g1, g2 = debris.growth_factors(2027.0)
    assert g1 == pytest.approx(1.02 ** 23 * 1.04 ** 16) and g2 == pytest.approx(1 + 0.05 * 39)
    assert debris.psi(math.radians(97.39)) == pytest.approx(1.37 + (1.78 - 1.37) * 0.739, rel=1e-12)
    assert debris.psi(math.radians(10)) == 0.91 and debris.psi(math.radians(150)) == 1.18
    with pytest.raises(ValueError):
        debris.nasa90_flux(1e-3, 2500e3, 1.0, 2027, 140)


def test_tumbling_plate_mean_projected_area_is_quarter():
    """Second route for the factor 4: Monte Carlo mean of max(0, n.u) over random plate orientations."""
    rng = np.random.default_rng(7)
    n = rng.normal(size=(400000, 3))
    n /= np.linalg.norm(n, axis=1)[:, None]
    assert np.mean(np.clip(n[:, 0], 0, None)) == pytest.approx(0.25, abs=2e-3)
    assert debris.nasa90_stream_normal(1e-3, H_D3, I_D3, YEAR_D3, S_D3) == pytest.approx(
        4 * debris.nasa90_flux(1e-3, H_D3, I_D3, YEAR_D3, S_D3))


def test_particle_in_box_esa_ser2025():
    """books/D3 Table C.5 M3: 1.2e6 objects > 1 cm in 200-2000 km at 10 km/s vs NASA-90 at 1 cm."""
    re_ = 6378.137e3
    pib = debris.particle_in_box_flux(1.2e6, re_ + 200e3, re_ + 2000e3, 10e3) * YEAR_S
    nasa = debris.nasa90_stream_normal(1e-2, H_D3, I_D3, YEAR_D3, S_D3) * YEAR_S
    assert pib == pytest.approx(0.00029793685891456296, rel=1e-9)
    assert nasa == pytest.approx(0.0001710683973421649, rel=1e-9)
    assert round(pib / nasa, 2) == 1.74
    assert debris.spatial_density_flux(1.0, 1e3) == pytest.approx(1e-6)


def test_flux_table_interpolation():
    t = debris.FluxTable.from_nasa90(H_D3, I_D3, YEAR_D3, S_D3)
    for d in (2e-5, 3.7e-4, 1e-2, 0.3):
        assert t.stream_normal(d) == pytest.approx(debris.nasa90_stream_normal(d, H_D3, I_D3, YEAR_D3, S_D3),
                                                   rel=2e-3)
    assert t.tumbling(1e-3) == pytest.approx(t.stream_normal(1e-3) / 4)
    with pytest.raises(ValueError):
        t.stream_normal(5.0)
    tt = debris.FluxTable([1e-3, 1e-2], [4.0, 1.0], "tumbling")
    assert tt.stream_normal(1e-3) == pytest.approx(16.0)
    with pytest.raises(ValueError):
        debris.FluxTable([1e-2, 1e-3], [1, 2])
    with pytest.raises(ValueError):
        debris.FluxTable([1e-3, 1e-2], [1, 2], "omni")


def test_nasa90_vs_master2005_spread():
    """NASA-90 against MASTER-2005 (ECSS Table J-3, 800 km, 98 deg, May 2005): recorded, not a pass/fail
    benchmark. At 1 cm the two agree within 15 %; at 0.1 mm NASA-90 is 13 times lower."""
    s2004 = 106.0          # [ASSUMPTION] approximate 13-month mean F10.7 for 2004
    r1 = debris.nasa90_flux(1e-2, 800e3, math.radians(98), 2005.33, s2004) * YEAR_S / 3.53e-5
    r01 = debris.nasa90_flux(1e-4, 800e3, math.radians(98), 2005.33, s2004) * YEAR_S / 38.8
    assert 0.8 < r1 < 1.5 and r01 < 0.1
