import math

import pytest

from c2o_fpga_flow import seu

DAY = 86400.0


def test_upset_rate_forms():
    sigma, flux = 1.6e-12, 2.0e4            # m2 per bit, per m2 per s
    assert seu.device_upset_rate(sigma, 1e8, flux) == pytest.approx(seu.upset_rate_per_bit(sigma, flux) * 1e8)
    assert seu.cross_section_per_bit(6.6e-3, 432128) == pytest.approx(1.527e-8, rel=1e-3)
    assert seu.essential_upset_rate(1e8, 0.1, 1.25e-9 / DAY) * DAY == pytest.approx(0.0125)
    with pytest.raises(ValueError):
        seu.essential_upset_rate(1e8, 1.5, 1e-9)


def test_tmr_law_against_monte_carlo():
    le, T, G, H = 1e-3, 50.0, 4, 2e4
    an = seu.p_tmr_defeat(le, T, G, H)
    mc = seu.mc_tmr(le, T, G, H, 20_000, 1111)
    se = math.sqrt(an * (1 - an) / 20_000)
    assert abs(mc - an) < 4 * se          # first-order law holds while L T / 3G << 1
    assert seu.mc_tmr(le, T, G, H, 2000, 5) == seu.mc_tmr(le, T, G, H, 2000, 5)   # seeded


def test_simplex_unavailability_against_monte_carlo():
    le, T = 1e-3, 20.0                        # L T = 0.02
    an = seu.simplex_unavailability(le, T)
    mc = seu.mc_simplex_unavailability(le, T, 5e7, 3)
    assert mc == pytest.approx(an, rel=0.03)


def test_limiting_cases_and_inversions():
    le = 0.0125 / DAY
    assert seu.tmr_failure_rate(le, 0.0) == 0.0
    assert seu.tmr_failure_rate(le, 60, 100) == pytest.approx(seu.tmr_failure_rate(le, 60, 1) / 100)
    for U in (1e-5, 1e-6):
        assert seu.simplex_unavailability(le, seu.period_for_unavailability(le, U)) == pytest.approx(U)
    life = 3 * 365.25 * DAY
    T = seu.period_for_tmr(le, 1e-3, life)
    assert seu.p_tmr_defeat(le, T, 1, life) == pytest.approx(1e-3, rel=1e-9)
    assert T / 3600 == pytest.approx(0.421, abs=0.001)          # S6 NUMBERS_ch11
    assert seu.readback_time(1e8, 32, 100e6) == pytest.approx(31.25e-3)
    assert seu.readback_time(1e8, 4, 50e6) == pytest.approx(0.5)
