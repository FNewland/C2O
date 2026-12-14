"""Physics corrections of the logic audit (2026-12-14), each against an independent hand value."""
from __future__ import annotations

import math

import pytest

from spacecdf_common.physics.debris import compute_debris_compliance
from spacecdf_common.physics.link_budget import frequency_band_name
from spacecdf_common.physics.orbit import (MU_EARTH, R_EARTH, compute_orbit_params, delta_v_station_keeping)


def _eclipse_fraction(alt_km: float, beta_deg: float) -> float:
    """Cylindrical shadow, circular orbit: acos( sqrt(h² + 2 R h) / (a cos β) ) / π."""
    r, h = R_EARTH / 1e3, alt_km
    a = r + h
    if abs(beta_deg) >= math.degrees(math.asin(r / a)):
        return 0.0
    return math.acos(math.sqrt(h * h + 2 * r * h) / (a * math.cos(math.radians(beta_deg)))) / math.pi


@pytest.mark.parametrize("beta", [0.0, 16.3, 26.3, 45.0, 60.0, 65.0])
def test_eclipse_fraction_follows_the_beta_angle(beta):
    got = compute_orbit_params(590.0, 97.75, beta_angle_deg=beta).eclipse_fraction
    assert got == pytest.approx(_eclipse_fraction(590.0, beta), abs=1e-4)
    assert got > 0                     # the Earth's angular radius at 590 km is 66.2°: still eclipsed


def test_no_eclipse_only_above_the_earth_angular_radius():
    assert compute_orbit_params(590.0, 97.75, beta_angle_deg=70.0).eclipse_fraction == 0.0
    # 34 to 35 minutes at beta 16 to 26 degrees (the teaching mission's year)
    p = compute_orbit_params(590.0, 97.75, beta_angle_deg=16.3)
    assert p.eclipse_duration_min == pytest.approx(34.9, abs=0.3)


def test_drag_make_up_delta_v_uses_a_realistic_density():
    """500 km, A/m 0.01 m²/kg, Cd 2.2, density 5e-13 kg/m³: about 10 m/s per year (was 0.13)."""
    v = math.sqrt(MU_EARTH / (R_EARTH + 500e3))
    by_hand = 0.5 * 5.0e-13 * v * v * 2.2 * 0.01 * 365.25 * 86400
    got = delta_v_station_keeping(500.0, 1.0)
    assert got == pytest.approx(by_hand, rel=0.02)
    assert 5.0 < got < 20.0
    # continuous across a band edge (the old table jumped by a factor of 7 at 300 km)
    lo, hi = delta_v_station_keeping(299.9, 1.0), delta_v_station_keeping(300.1, 1.0)
    assert lo / hi == pytest.approx(1.0, abs=0.35)


def test_casualty_expectation_units():
    """Ec = casualty area (m²) × people per m². A 4 kg CubeSat: (0.008 + 0.36) m² × 15e-6 = 5.5e-6."""
    r = compute_debris_compliance(altitude_km=500.0, inclination_deg=97.4, dry_mass_kg=4.0)
    assert r.casualty_risk == pytest.approx((4.0 * 0.2 * 0.01 + 0.36) * 15e-6, rel=1e-6)
    assert r.casualty_compliant is True


@pytest.mark.parametrize("ghz,band", [(0.146, "VHF"), (0.4015, "UHF"), (0.915, "UHF"), (1.6, "L"), (2.2, "S"),
                                      (5.8, "C"), (8.2, "X"), (26.0, "K")])
def test_band_letters(ghz, band):
    assert frequency_band_name(ghz) == band


def test_thermal_transient_keeps_the_eclipse_of_a_low_inclination_orbit():
    from spacecdf_server.services.thermal_transient import _eclipse_fraction as ecl
    assert ecl(500.0, 0.0) == pytest.approx(ecl(500.0, 97.4)) == pytest.approx(0.378, abs=0.005)


def test_gate_power_closure_adds_the_system_margin_to_the_power_with_maturity_margins():
    """The gate, the Budget tab and the textbook quote one figure: 4.56 W with maturity margins,
    5.47 W with the 20 % system margin (the gate used 4.17 W x 1.2 = 5.00 W)."""
    from spacecdf_server.services.gate_evaluator import _rollup_power
    ctx = {"margin_gate": "mdr",
           "rollup": {"power": {"orbit_average_w": 4.168, "orbit_average_with_maturity_w": 4.562}}}
    base, total, pct = _rollup_power(ctx)
    assert pct == 20.0 and base == pytest.approx(4.562) and total == pytest.approx(5.474, abs=1e-3)
    # an older roll-up without the maturity figure still answers
    ctx["rollup"]["power"].pop("orbit_average_with_maturity_w")
    assert _rollup_power(ctx)[1] == pytest.approx(4.168 * 1.2)
