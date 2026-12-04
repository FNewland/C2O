"""Decay integrators, density models and the inversions (perigee, sail area)."""
import math

import numpy as np
import pytest

from c2o_dvbud import lifetime as L
from c2o_dvbud import spacecdf
from c2o_dvbud.manoeuvres import YEAR
from c2o_core.constants import MU_EARTH, R_EARTH_EQ


def test_exponential_table_and_scales():
    m = L.Exponential("mean")
    assert m.rho(513e3) == pytest.approx(5.68e-13, rel=1e-3)                         # S5 Ch 5
    assert L.Exponential("design").rho(513e3) == pytest.approx(6.45e-13, rel=1e-3)   # prop.yaml
    assert L.Exponential("solar_minimum").factor == 0.35
    assert m.scale_height(513e3) == pytest.approx(63.822e3)
    h = np.array([300e3, 513e3, 800e3])
    assert np.allclose(m.rho(h), [m.rho(x) for x in h])
    # near-continuity at band edges (the table is consistent to < 1 %)
    for edge in (300e3, 400e3, 500e3, 600e3):
        assert m.rho(edge - 1.0) == pytest.approx(m.rho(edge), rel=0.01)


def test_circular_decay_against_closed_form():
    """Constant density scale height H and a held fixed in sqrt(mu a): the integral of
    da = -rho0 exp(-(h-h0)/H) sqrt(mu a)/B dt is t = B H (exp((h0-h_f)/H)... ) in closed form."""
    H, rho0, B, h0, hf = 60e3, 1e-12, 50.0, 500e3, 300e3

    class Iso:
        def rho(self, alt, year=0.0):
            return rho0 * np.exp(-(np.asarray(alt) - h0) / H)
    # with sqrt(mu a) varying the exact integral is a quadrature in h; do that independently
    hs = np.linspace(hf, h0, 200001)
    integrand = B / (rho0 * np.exp(-(hs - h0) / H) * np.sqrt(MU_EARTH * (R_EARTH_EQ + hs)))
    t_quad = np.trapezoid(integrand, hs)
    d = L.lifetime_circular(h0, B, Iso(), stop_alt=hf, rtol=1e-10)
    assert d.lifetime == pytest.approx(t_quad, rel=1e-6)
    # and the B H/(rho0 sqrt(mu a)) estimate is the limit for a long fall
    assert L.lifetime_scale_height(h0, B, rho0, H) == pytest.approx(t_quad, rel=0.05)


def test_eccentric_circular_limit():
    m = L.Exponential(1.0)
    c = L.lifetime_circular(513e3, 77.9, m).lifetime
    e = L.lifetime_eccentric(513e3 - 1.0, 513e3 + 1.0, 77.9, m).lifetime
    assert e == pytest.approx(c, rel=1e-5)
    assert L.lifetime(513e3, 77.9, m).lifetime == pytest.approx(c)
    assert L.lifetime(390e3, 77.9, m, apogee_alt=513e3).lifetime < c
    # history and a perigee already below the stop altitude
    d = L.lifetime_eccentric(390e3, 513e3, 77.9, m, history=True)
    assert d.perigee_alt[-1] == pytest.approx(120e3, abs=1e3) and d.apogee_alt[0] == pytest.approx(513e3)
    assert L.lifetime_eccentric(100e3, 513e3, 77.9, m).lifetime == 0.0


def test_eosat1_lifetimes_configuration_method():
    """prop.yaml: 5.0 / 14.2 yr natural, 1.5 / 4.2 yr after disposal; brief 03 at 450 km 1.67 / 4.8."""
    mean, smin = L.Exponential("mean"), L.Exponential("solar_minimum")
    assert L.lifetime_circular(513e3, 77.9, mean).years == pytest.approx(4.95, abs=0.005)
    assert L.lifetime_circular(513e3, 77.9, smin).years == pytest.approx(14.15, abs=0.005)
    assert L.lifetime_circular(450e3, 77.9, mean).years == pytest.approx(1.67, abs=0.005)
    assert L.lifetime_circular(450e3, 77.9, smin).years == pytest.approx(4.76, abs=0.005)
    assert L.lifetime_eccentric(390e3, 513e3, 77.9, mean).years == pytest.approx(1.46, abs=0.005)
    assert L.lifetime_eccentric(390e3, 513e3, 77.9, smin).years == pytest.approx(4.17, abs=0.005)
    # lifetime is proportional to B for a fixed density profile (S5 Ch 10 assumption, exact here)
    assert L.lifetime_circular(513e3, 2 * 77.9, mean).lifetime == pytest.approx(
        2 * L.lifetime_circular(513e3, 77.9, mean).lifetime, rel=1e-5)


def test_ips_kennewell_benchmark_and_capping():
    d = L.lifetime_circular(300e3, 100.0, L.IpsKennewell(70, 0), stop_alt=180e3, r_body=6378e3)
    assert d.lifetime / 86400 == pytest.approx(46, rel=0.05)
    capped = L.lifetime_circular(900e3, 500.0, L.Exponential(1.0), max_time=10 * YEAR)
    assert capped.capped and capped.years == pytest.approx(10.0)
    assert L.model_from_spec({"model": "ips", "f107": 100}).f107 == 100
    assert isinstance(L.model_from_spec({"model": "constant", "rho_kg_m3": 1e-12}), L.Constant)
    with pytest.raises(ValueError):
        L.model_from_spec({"model": "msise"})
    with pytest.raises(ValueError):
        L.SpaceCDFMsis()


def test_spacecdf_density_reproduced(repo):
    pytest.importorskip("numpy")
    if not spacecdf.available():
        pytest.skip("spacecdf_common not available")
    d = spacecdf.disposal_module()
    for h in (120.0, 150.0, 333.3, 513.0, 720.0, 900.0):
        for f in (60.0, 70.0, 104.2, 150.5, 230.0, 300.0):
            assert spacecdf.density(h, f) == pytest.approx(d.density_kg_m3(h, f), rel=1e-12)
    arr = spacecdf.density(np.array([400.0, 513.0]), 140.0)
    assert arr.shape == (2,) and arr[1] == pytest.approx(d.density_kg_m3(513.0, 140.0), rel=1e-12)
    assert spacecdf.constants()["sail_effective_fraction"] == 0.38


def test_msis_lifetimes_and_inversions(repo):
    if not spacecdf.available():
        pytest.skip("spacecdf_common not available")
    f140 = L.SpaceCDFMsis(f107=140)
    assert L.lifetime_circular(513e3, 77.9, f140).years == pytest.approx(5.45, abs=0.005)       # S5 L3
    t0 = 2026 + 231.5 / 365.25
    assert L.lifetime_circular(513e3, 77.9, L.SpaceCDFMsis(scenario="nominal"), t0).years == \
        pytest.approx(9.60, abs=0.005)                                                         # S5 L4
    # the circular integrator with SpaceCDF density agrees with SpaceCDF's own routine (1-day steps)
    a = L.lifetime_circular(513e3, 12.25 / (2.2 * 0.83), L.SpaceCDFMsis(scenario="weak"), 2028.6338,
                            stop_alt=150e3).lifetime
    b = L.lifetime_spacecdf(513e3, 2028.6338, 12.25, 0.83, "weak", 2.2).lifetime
    assert a == pytest.approx(b, rel=5e-3)
    # perigee for 5 yr (S5 15-8, exp min 405.7 km); then its residual life is 5 yr
    smin = L.Exponential("solar_minimum")
    hp = L.perigee_for_lifetime(5 * YEAR, 513e3, 77.9, smin)
    assert hp / 1e3 == pytest.approx(405.7, abs=0.2)
    assert L.lifetime_eccentric(hp, 513e3, 77.9, smin).years == pytest.approx(5.0, abs=1e-3)
    assert L.perigee_for_lifetime(5 * YEAR, 513e3, 77.9, L.Exponential("mean")) == 513e3
    assert L.perigee_for_lifetime(0.01 * YEAR, 513e3, 77.9, smin) is None
    # sail area for 5 yr (S5 15-17: 0.26 m2 exp min, factor 0.5)
    s = L.sail_area_for_lifetime(5 * YEAR, 513e3, 12.25, 2.2, 0.070, 0.5, smin, stop_alt=150e3)
    assert s == pytest.approx(0.26, abs=0.005)
    assert L.sail_area_for_lifetime(50 * YEAR, 513e3, 12.25, 2.2, 0.070, 0.5, smin) == 0.0
    assert L.sail_area_for_lifetime(0.001 * YEAR, 513e3, 12.25, 2.2, 0.070, 0.5, smin, hi=1.0) is None


def test_canx7_calibration(repo):
    if not spacecdf.available():
        pytest.skip("spacecdf_common not available")
    from c2o_dvbud.benchfns import canx7_lifetime
    observed = (2022 + 3.5 / 12) - (2017 + 4.5 / 12)
    ours = canx7_lifetime(688e3, 2017.375, 3.6, 4.0) / YEAR
    theirs = canx7_lifetime(688e3, 2017.375, 3.6, 4.0, integrator="spacecdf") / YEAR
    assert ours == pytest.approx(observed, rel=0.05)
    assert ours == pytest.approx(theirs, rel=5e-3)
    # S5 15-18: factor 0.38 at 690 / 700 km with SpaceCDF's routine 4.76 / 4.91 yr
    assert canx7_lifetime(690e3, 2017.375, 3.6, 4.0, integrator="spacecdf") / YEAR == pytest.approx(4.76, abs=0.005)
    assert canx7_lifetime(700e3, 2017.375, 3.6, 4.0, integrator="spacecdf") / YEAR == pytest.approx(4.91, abs=0.005)
    assert math.isfinite(ours)
