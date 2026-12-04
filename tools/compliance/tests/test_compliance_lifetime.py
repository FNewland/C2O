"""Lifetime solvers, density models, the probabilistic lifetime and the disposal delta-v."""
import math

import numpy as np
import pytest

from c2o_compliance import atmosphere as atm
from c2o_compliance import disposal as dsp
from c2o_compliance import lifetime as lt

B = 77.9
MEAN = lt.density_fn("cira72", scale=1.0)
SOLMIN = lt.density_fn("cira72", scale=0.35)


def test_three_routes_agree():
    """Circular ODE, trapezoid quadrature and the orbit-averaged solver at e = 0."""
    for dens in (MEAN, SOLMIN):
        t = lt.lifetime_circular(513e3, B, dens)
        assert lt.lifetime_quadrature(513e3, B, dens) == pytest.approx(t, rel=2e-4)
        assert lt.lifetime_eccentric(513e3, 513e3, B, dens) == pytest.approx(t, rel=2e-4)
    assert round(lt.lifetime_circular(513e3, B, MEAN), 2) == 4.95          # L2 H1a


def test_density_scaling_limit():
    """rho x k gives exactly lifetime / k (L2 H1b check 14.15/4.95 = 1/0.35)."""
    t1 = lt.lifetime_circular(513e3, B, MEAN)
    t2 = lt.lifetime_circular(513e3, B, SOLMIN)
    assert t2 / t1 == pytest.approx(1 / 0.35, rel=1e-5)
    # and 1/B scaling: halving B halves the lifetime
    assert lt.lifetime_circular(513e3, B / 2, MEAN) == pytest.approx(t1 / 2, rel=1e-5)


def test_eccentric_brackets():
    t = lt.lifetime_eccentric(513e3, 390e3, B, MEAN)
    lo = lt.lifetime_circular(390e3, B, MEAN)
    hi = lt.lifetime_circular(451.5e3, B, MEAN)
    assert lo < t < hi
    assert (round(lo, 2), round(t, 2), round(hi, 2)) == (0.54, 1.46, 1.71)    # L2 V2c
    assert lt.eccentricity(513e3, 390e3) == pytest.approx(123 / 13659.274, rel=1e-6)


def test_closed_form_exponential():
    layer = atm.Exponential(6.967e-13, 500e3, 63.822e3)
    num = lt.lifetime_circular(513e3, B, lambda h, t: layer(h), h_stop=450e3)
    cf = lt.lifetime_exponential_closed_form(513e3, 450e3, B, layer)
    assert (round(num, 4), round(cf, 4)) == (3.3247, 3.3183)                  # L2 Table C.2 (closed 3.3183)
    # with a near-zero altitude change sqrt(a) is constant and the closed form is exact
    num2 = lt.lifetime_circular(513e3, B, lambda h, t: layer(h), h_stop=512e3)
    assert num2 == pytest.approx(lt.lifetime_exponential_closed_form(513e3, 512e3, B, layer), rel=1e-4)


def test_activity_scaling_anchors():
    assert atm.k_activity(70) == pytest.approx(0.35)
    assert atm.k_activity(150) == pytest.approx(1.136)
    assert atm.k_activity(atm.f107_at_unit_scale()) == pytest.approx(1.0)
    assert round(atm.f107_at_unit_scale(), 1) == 141.3        # L2 NUMBERS ch05 prints 141.4
    assert lt.lifetime_circular(513e3, B, lt.density_fn("cira72_f107", f107=atm.f107_at_unit_scale())) == \
        pytest.approx(lt.lifetime_circular(513e3, B, MEAN), rel=1e-6)


def test_cira72_table_values():
    assert float(atm.cira72(500e3)) == pytest.approx(6.967e-13)
    assert float(atm.cira72(513e3)) == pytest.approx(6.967e-13 * math.exp(-13 / 63.822))
    assert float(atm.cira72(0.0)) == pytest.approx(1.225)


def test_nrlmsis_table_matches_spacecdf(spacecdf_ok):
    h = np.linspace(150e3, 720e3, 25)
    for f in (65, 70, 117.3, 140, 230):
        np.testing.assert_allclose(atm.nrlmsis_table(h, f), atm.spacecdf_density(h, f), rtol=1e-12)
    # continuous join at 150 km
    assert float(atm.nrlmsis_table(149.999e3, 140)) == pytest.approx(float(atm.nrlmsis_table(150e3, 140)), rel=1e-3)


def test_spacecdf_phase_a_limiting_case(spacecdf_ok):
    """TOOL_MAP section 0: the Phase B solver at SpaceCDF's Phase A case agrees with SpaceCDF."""
    d = lt.spacecdf.disposal()
    mass, area, y0 = 12.0, 0.08, 2026.64
    dens = lt.density_fn("spacecdf", start_year=y0, scenario="weak")
    ours = lt.lifetime_circular(513e3, mass / (2.2 * area), dens, h_stop=150e3, re=d.RE_M)
    theirs = lt.spacecdf_lifetime(513e3, y0, mass, area, "weak")
    assert ours == pytest.approx(theirs, rel=0.01)


def test_small_ensemble_percentiles(spacecdf_ok):
    p = lt.probabilistic_lifetime(513e3, 390e3, B, phases_yr=[0, 5.5])
    pr = p.percentiles
    assert len(p.core) == 4
    assert pr["p50_yr"] == pytest.approx(lt.percentile_sorted(p.core, 50))
    assert pr["p50_yr"] == pytest.approx(np.median(p.core))
    # a phase at solar minimum lives longer than one at maximum
    a = p.members["cira72_f107_B1"]
    assert a[0] > a[1]
    assert pr["min_yr"] <= pr["p50_yr"] <= pr["p90_yr"] <= pr["max_yr"]


def test_solar_cycle():
    c = lt.SolarCycle()
    assert c.f107(0) == pytest.approx(70.0)
    assert c.f107(5.5) == pytest.approx(200.0)
    assert c.f107(11) == pytest.approx(70.0)


def test_disposal_dv_routes():
    dv = dsp.perigee_lowering_dv(513e3, 390e3)
    lin = dsp.perigee_lowering_dv_linear(513e3, 390e3)
    assert round(dv, 2) == 34.32 and round(lin, 2) == 33.94          # L2 H2
    assert 0 < 1 - lin / dv < 0.012
    assert dsp.perigee_lowering_dv(513e3, 513e3) == pytest.approx(0.0, abs=1e-12)
    assert dsp.reserve_margin(37.8, 34.32) == pytest.approx(37.8 / 34.32 - 1)


def test_unknown_model_refused():
    with pytest.raises(ValueError, match="unknown density model"):
        lt.density_fn("msis00")
    with pytest.raises(ValueError, match="give f107"):
        lt.density_fn("nrlmsis_table")
