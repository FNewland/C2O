"""Wire physics and derating, each against a second route."""
import math

import pytest

from harness_testutil import NIST
from c2o_harness import wire


@pytest.mark.parametrize("awg", sorted(NIST))
def test_astm_diameter_resistance_and_mass_against_nist_tables(awg):
    d_mm, ohm_km, kg_km = NIST[awg]
    assert wire.awg_diameter_m(awg) * 1e3 == pytest.approx(d_mm, abs=6e-4)
    # second route: rho L / A with NIST's own printed diameter
    a = math.pi * (d_mm * 1e-3) ** 2 / 4
    assert wire.resistance_per_m(awg) == pytest.approx(1.7241e-8 / a, rel=2e-3)
    assert wire.resistance_per_m(awg) * 1e3 == pytest.approx(ohm_km, rel=4e-3)
    assert wire.conductor_mass_per_m(awg) * 1e3 == pytest.approx(kg_km, rel=4e-3)


def test_unrounded_law_matches_the_books():
    """books/S3 N10.8: 212.9 / 133.9 / 84.2 / 53.0 mohm/m at 20 C with the unrounded law."""
    got = [wire.resistance_per_m(n, rounded=False) * 1e3 for n in (28, 26, 24, 22)]
    assert [round(x, 1) for x in got] == [212.9, 133.9, 84.2, 53.0]
    # and 246.4 / 155.0 / 97.5 / 61.3 at 60 C
    hot = [wire.resistance_per_m(n, 333.15, rounded=False) * 1e3 for n in (28, 26, 24, 22)]
    assert [round(x, 1) for x in hot] == [246.4, 155.0, 97.5, 61.3]


def test_temperature_coefficient_is_linear():
    r20, r75 = wire.resistance_per_m(24, 293.15), wire.resistance_per_m(24, 348.15)
    assert r75 / r20 == pytest.approx(1 + 0.00393 * 55, rel=1e-12)


def _balance_temperature(i, r20, d, t_env, eps=0.75, ct=0.00396):
    """Independent route: bisection on the heat balance I^2 R(T) = eps sigma pi D (T^4 - Te^4)."""
    lo, hi = t_env, t_env + 1000.0
    for _ in range(200):
        t = 0.5 * (lo + hi)
        f = i * i * r20 * (1 + ct * (t - 293.15)) - eps * 5.67e-8 * math.pi * d * (t ** 4 - t_env ** 4)
        lo, hi = (t, hi) if f > 0 else (lo, t)
    return 0.5 * (lo + hi)


@pytest.mark.parametrize("awg", [28, 26, 24, 22, 20, 16, 12])
def test_ecss_single_wire_current_is_the_heat_balance_root(awg):
    i = wire.ecss_annex_c_current(awg, 343.15, 423.15)
    r_mohm, d_mm = {28: (242, .6), 26: (148, .7), 24: (105, .8), 22: (50.9, 1.0), 20: (32.2, 1.2),
                    16: (14.3, 1.77), 12: (6.03, 2.68)}[awg]
    assert _balance_temperature(i, r_mohm * 1e-3, d_mm * 1e-3, 343.15) == pytest.approx(423.15, abs=1e-6)


def test_ecss_limiting_cases():
    # no temperature rise allowed -> no current; hotter wire limit -> more current
    assert wire.ecss_single_wire_A(0.1, 1e-3, 343.15, 343.15) == 0.0
    assert wire.ecss_annex_c_current(24, 343.15, 423.15) > wire.ecss_annex_c_current(24, 343.15, 373.15)


def test_msfc_bundle_rule_by_hand():
    assert wire.msfc_bundle_factor(1) == 1.0
    assert wire.msfc_bundle_factor(10) == pytest.approx(19 / 28)
    assert wire.msfc_bundle_factor(14) == pytest.approx(15 / 28)
    assert wire.msfc_bundle_factor(15) == 0.5 == (29 - 15) / 28        # both branches agree at 15
    assert wire.msfc_bundle_factor(40) == 0.5
    d = wire.derated_current(24, 18, "msfc", 150)
    assert d.current_A == pytest.approx(4.7 * 0.65 * 0.5)               # books/D4: 1.53 A
    with pytest.raises(ValueError):
        wire.derated_current(24, 1, "msfc", 105)                        # not used in vacuum
    with pytest.raises(KeyError):
        wire.derated_current(28, 1, "msfc", 200)                        # not in the MSFC table


def test_ecss_bundle_table_is_monotone_and_conservative_between_counts():
    ks = [wire.ecss_bundle_k(n) for n in range(1, 301)]
    assert all(a >= b for a, b in zip(ks, ks[1:]))
    assert wire.ecss_bundle_k(10) == 0.57 and wire.ecss_bundle_k(11) == 0.49 == wire.ecss_bundle_k(15)
    assert wire.ecss_partial_l(0.2) == 1.2 and wire.ecss_partial_l(0.4) == 1.1 and wire.ecss_partial_l(0.9) == 1.0
    d = wire.derated_current(24, 25, "ecss", 200)
    assert d.current_A == pytest.approx(wire.ecss_annex_c_current(24, 343.15, 423.15) * 0.40)


def test_voltage_rules():
    ok, _ = wire.wire_voltage_ok(34.0, 600, "ecss")
    assert ok and not wire.wire_voltage_ok(400, 600, "ecss")[0]
    assert wire.wire_voltage_ok(34.0, 600, "msfc", 68.0)[0] and not wire.wire_voltage_ok(34.0, 600, "msfc", 67.9)[0]
