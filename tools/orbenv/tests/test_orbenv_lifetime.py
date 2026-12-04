import math
from datetime import datetime, timedelta, timezone

import pytest

from c2o_orbenv import atmosphere as atm, lifetime as lt, solar

R_EFF = 6871.9e3 - 505.8e3
RHO = atm.density_function("table")


@pytest.mark.parametrize("f,h0,B", [(70, 513e3, 77.9), (140, 505.8e3, 77.9), (200, 505.8e3, 21.0),
                                    (140, 400e3, 50.0)])
def test_rk4_vs_quadrature(f, h0, B):
    """Second route at constant activity: integral of B dh / (sqrt(mu a) rho)."""
    rk = lt.decay_circular(h0, B, solar.constant(f), RHO, R_EFF).years
    q = lt.lifetime_quadrature(h0, B, lambda h: RHO(h, f), R_EFF)
    assert rk == pytest.approx(q, rel=1e-4)


def test_exponential_closed_form():
    """Exponential atmosphere and a = const in sqrt(mu a): t = H B / (rho0 sqrt(mu a)) (e^{(h0-h1)/H}-1)/e^{...}."""
    H, rho0, h0, B = 60e3, 5e-13, 500e3, 80.0
    a_fix = 6.87e6
    rho = lambda h, _f: rho0 * math.exp(-(h - h0) / H)  # noqa: E731
    # make sqrt(mu (r_ref + h)) constant by a huge r_ref and rescaling B accordingly
    r_ref = 1e15
    Bs = B * math.sqrt(r_ref / a_fix)
    rk = lt.decay_circular(h0, Bs, solar.constant(0), rho, r_ref, h_end_m=300e3, dh_step_m=200.0).years
    exact = H * B / (rho0 * math.sqrt(lt.MU * a_fix)) * (1 - math.exp(-(h0 - 300e3) / H)) / lt.YEAR_S
    assert rk == pytest.approx(exact, rel=1e-3)
    assert lt.closed_form_lifetime(H, B, rho0, a_fix) == pytest.approx(
        exact / (1 - math.exp(-(h0 - 300e3) / H)), rel=1e-12)


def test_step_size_converged():
    a = lt.decay_circular(513e3, 77.9, solar.constant(140), RHO, R_EFF, dh_step_m=500).years
    b = lt.decay_circular(513e3, 77.9, solar.constant(140), RHO, R_EFF, dh_step_m=100).years
    assert a == pytest.approx(b, rel=1e-5)


def test_monotonic():
    lives = [lt.decay_circular(505.8e3, 77.9, solar.constant(f), RHO, R_EFF).years for f in (70, 140, 200)]
    assert lives[0] > lives[1] > lives[2]
    assert (lt.decay_circular(505.8e3, 21.0, solar.constant(140), RHO, R_EFF).years
            == pytest.approx(lives[1] * 21.0 / 77.9, rel=1e-3))        # life scales with B


def test_makeup_two_routes():
    rho, a, B = 4.69e-13, 6871.9e3, 77.9
    v_circ = math.sqrt(lt.MU / a)
    dv = lt.makeup_dv_per_year(rho, v_circ, B)
    assert dv == pytest.approx(lt.dv_from_decay(lt.decay_rate(rho, a, B) * lt.YEAR_S, a), rel=1e-9)
    v_rel = 7685.27
    assert lt.makeup_dv_per_year(rho, v_rel, B) == pytest.approx(dv * (v_rel / v_circ) ** 2, rel=1e-12)


def test_altitude_for_lifetime_inverts():
    h = lt.altitude_for_lifetime(5.0, 77.9, solar.constant(140), RHO, R_EFF)
    assert lt.decay_circular(h, 77.9, solar.constant(140), RHO, R_EFF).years == pytest.approx(5.0, rel=1e-6)


@pytest.mark.skipif(not lt.spacecdf_available(), reason="spacecdf-common not installed")
def test_spacecdf_limiting_case():
    """TOOL_MAP section 0: the tool's RK4 at SpaceCDF's Phase A limiting case (SpaceCDF density,
    SpaceCDF F10.7 scenario, R = WGS-84 + h, stop at 150 km) gives SpaceCDF's lifetime."""
    for h, m, A, y in ((513e3, 12.4, 0.07235, 2026.6), (681.5e3, 3.75, 1.57, 2017.34), (450e3, 4.0, 0.03, 2030.0)):
        t0 = datetime(int(y), 1, 1, tzinfo=timezone.utc) + timedelta(days=(y - int(y)) * 365.25)
        sc = lt.spacecdf_lifetime(h, solar.decimal_year(t0), m, A, "nominal")
        rk = lt.decay_circular(h, lt.ballistic_coefficient(m, 2.2, A), solar.spacecdf_series("nominal"),
                               atm.density_function("spacecdf"), lt.RE, t0=t0, h_end_m=150e3).years
        assert rk == pytest.approx(sc, rel=5e-3), (h, rk, sc)


def test_swpc_series_rules():
    pred = solar.swpc_series("predicted_f10.7")
    assert pred(datetime(2026, 8, 20, tzinfo=timezone.utc)) == solar.swpc_monthly()[(2026, 8)]
    # after the prediction: Cycle 24 observed 22 years earlier
    assert pred(datetime(2033, 3, 1, tzinfo=timezone.utc)) == solar.observed_monthly()[(2011, 3)]
    weak = solar.swpc_series("predicted_f10.7", after=70)
    assert weak(datetime(2040, 1, 1, tzinfo=timezone.utc)) == 70.0
    # before the prediction: observed monthly mean
    assert pred(datetime(2017, 6, 1, tzinfo=timezone.utc)) == solar.observed_monthly()[(2017, 6)]
    hi = solar.swpc_series("high75_f10.7"); lo = solar.swpc_series("low75_f10.7")
    t = datetime(2027, 6, 1, tzinfo=timezone.utc)
    assert lo(t) < pred(t) < hi(t)
    with pytest.raises(KeyError):
        solar.swpc_monthly("median")
