"""Blow-down model and finite-burn losses against independent numerical routes."""
import math

import numpy as np
import pytest
import yaml

from dvbud_testutil import MU, finite_burn_cowell
from c2o_dvbud.blowdown import (BlowdownSystem, adiabatic_end_pressure, isothermal_end_pressure,
                                tank_volume_for)
from c2o_dvbud.finite_burn import loss, perigee_lowering_loss_fraction, sinc_half, sma_loss_fraction
from c2o_dvbud.rocket import capability
from c2o_core.constants import R_EARTH_EQ

PROP = {"sc_dry_mass_kg": 12.0, "propellant_mass_kg": 0.400, "propellant_density_kg_m3": 1240.0,
        "tank_volume_cm3": 560.0, "tank_pressure_bol_bar": 22.0, "tank_pressure_eol_bar": 9.33,
        "isp_bol_s": 220.0, "isp_eol_s": 196.0, "thrust_bol_n": 0.33, "propellant": "LMP-103S/ADN"}


@pytest.fixture
def system():
    return BlowdownSystem.from_prop_yaml(PROP)


def _time_step(sys_, m_p, dv_target=None, dt=0.002):
    """Explicit midpoint stepping of dm/dt = -F/(Isp g0), dv/dt = F/m (the second route)."""
    dv = t = imp = 0.0
    while m_p > 1e-9:
        p, isp, f = sys_.state(m_p)
        mdot = f / (isp * 9.80665)
        mh = m_p - 0.5 * dt * mdot
        _, isp_h, f_h = sys_.state(mh)
        step_dv = f_h / (sys_.m_dry + mh) * dt
        if dv_target is not None and dv + step_dv >= dv_target:
            frac = (dv_target - dv) / step_dv
            return m_p - frac * dt * f_h / (isp_h * 9.80665), t + frac * dt, dv_target, imp + frac * dt * f_h
        dv += step_dv
        imp += f_h * dt
        m_p -= dt * f_h / (isp_h * 9.80665)
        t += dt
    return 0.0, t, dv, imp


def test_blowdown_quadrature_against_time_stepping(system):
    m_end, t, dv, imp = _time_step(system, system.m_prop, dt=0.05)
    assert system.capability() == pytest.approx(dv, rel=1e-5)
    assert system.firing_time() == pytest.approx(t, rel=1e-4)
    assert system.total_impulse() == pytest.approx(imp, rel=1e-5)
    m2, t2, _, _ = _time_step(system, 0.255, dv_target=5.72, dt=0.005)
    b = system.burn(0.255, 5.72)
    assert b.m_p_after == pytest.approx(m2, rel=1e-6) and b.t == pytest.approx(t2, rel=1e-5)
    # Boyle and the configured end pressure
    assert system.p_end == pytest.approx(isothermal_end_pressure(22e5, system.v_ullage0, system.v_tank))
    assert system.p_end / 1e5 == pytest.approx(9.33, abs=0.005)
    assert tank_volume_for(system.v_prop0, system.blowdown_ratio) == pytest.approx(system.v_tank)
    ad = BlowdownSystem.from_prop_yaml(PROP, polytropic_n=1.4)
    assert ad.p_end == pytest.approx(adiabatic_end_pressure(22e5, ad.v_ullage0, ad.v_tank, 1.4))


def test_constant_isp_limit_is_rocket_equation():
    flat = BlowdownSystem.from_prop_yaml({**PROP, "isp_eol_s": 208.0, "isp_bol_s": 208.0})
    assert flat.capability() == pytest.approx(capability(12.0, 0.4, 208.0), rel=1e-10)
    b = flat.burn(0.4, 10.0)
    assert b.used == pytest.approx(12.4 * (1 - math.exp(-10.0 / (208 * 9.80665))), rel=1e-10)


def test_blowdown_eosat1_numbers(system):
    """S5 H2b, H2c, 10-7, 12-5, 13-7 (prop.yaml 65.8 m/s, 9.33 bar)."""
    assert system.capability() == pytest.approx(65.79, abs=0.005)
    assert system.capability(floor=0.005) == pytest.approx(64.99, abs=0.005)
    # hand check of the floor loss: Isp_EOL g0 ln((m_d + 5 g)/m_d) = 0.80 m/s (S5 10-7)
    floor_loss = system.capability() - system.capability(0.005)
    assert floor_loss == pytest.approx(196 * 9.80665 * math.log(12.005 / 12.0), rel=0.01)
    assert system.total_impulse() == pytest.approx(803, abs=0.5)
    assert system.firing_time() == pytest.approx(4055, abs=0.5)
    assert system.mass_averaged_isp() == pytest.approx(204.6, abs=0.05)
    # capability lies between the EOL and BOL Isp bounds
    assert capability(12, 0.4, 196) < system.capability() < capability(12, 0.4, 220)


def test_burn_sequence_and_exhaustion(system):
    burns = system.sequence([5.72] * 6, m_p=0.255)
    assert [round(b.t, 1) for b in (burns[0], burns[-1])] == [329.1, 449.5]          # S5 9-20, 9-21
    assert burns[-1].m_p_after == pytest.approx(0.0436, abs=5e-5)                    # S5 9-22
    assert sum(b.dv for b in burns) == pytest.approx(34.32, abs=1e-9)
    # dv is additive along the propellant: one 24.5 m/s burn = two halves
    one = system.burn(0.4, 24.5)
    two = system.sequence([12.25, 12.25])
    assert two[-1].m_p_after == pytest.approx(one.m_p_after, rel=1e-10)
    assert one.p_after / 1e5 == pytest.approx(14.7, abs=0.05)                         # prop.yaml
    over = system.burn(0.010, 5.0, floor=0.005)
    assert over.exhausted and over.m_p_after == 0.005
    with pytest.raises(ValueError):
        system.burn(0.1, -1.0)
    with pytest.raises(ValueError):
        BlowdownSystem.from_prop_yaml({**PROP, "tank_volume_cm3": 300.0}).v_ullage0


def test_sinc_forms():
    assert sinc_half(0.0) == 1.0
    th = 0.05
    assert sma_loss_fraction(th) == pytest.approx(th ** 2 / 24, rel=1e-3)
    assert perigee_lowering_loss_fraction(th) == pytest.approx(th ** 2 / 48, rel=1e-3)
    assert sma_loss_fraction(th, "tracking") == 0.0
    with pytest.raises(ValueError):
        sma_loss_fraction(th, "spiral")
    d = loss(1.0, 449.5, math.sqrt(MU / (R_EARTH_EQ + 513e3) ** 3), "perigee")
    assert d["loss_fraction"] == pytest.approx(0.0051, abs=1e-4)


@pytest.mark.parametrize("dt", [120.0, 480.0, 1800.0])
def test_finite_burn_closed_forms_against_cowell(dt):
    """S5 ch09_finite_burn.py method: inertial burn loses 1 - sinc in a, tracking burn nothing;
    a retrograde tracking burn loses (1 - sinc)/2 of the perigee change."""
    r0 = R_EARTH_EQ + 513e3
    n0 = math.sqrt(MU / r0 ** 3)
    sinc = sinc_half(n0 * dt)
    (a_f, _), (a_i, _), _ = finite_burn_cowell(r0, 0.33, 12.4, 220.0, dt, "inertial")
    eff = (a_f - r0) / (a_i - r0)
    assert 1 - eff == pytest.approx(sma_loss_fraction(n0 * dt), rel=0.02)
    (a_t, _), (a_ti, _), _ = finite_burn_cowell(r0, 0.33, 12.4, 220.0, dt, "tracking")
    assert abs(1 - (a_t - r0) / (a_ti - r0)) < 0.02 * (1 - sinc) + 1e-6
    (a_p, e_p), (a_pi, e_pi), _ = finite_burn_cowell(r0, 0.158, 12.13, 198.0, dt, "tracking", sign=-1.0)
    drp_f = a_p * (1 - np.linalg.norm(e_p)) - r0
    drp_i = a_pi * (1 - np.linalg.norm(e_pi)) - r0
    assert 1 - drp_f / drp_i == pytest.approx(perigee_lowering_loss_fraction(n0 * dt), rel=0.03)


def test_eosat1_from_loader_matches_yaml(repo):
    from c2o_core import eosat1
    cfg = eosat1.load(repo / "sim" / "configs" / "eosat1")
    # EOSAT-1 flies the iodine (constant-thrust) thruster since 2026-12.
    from c2o_dvbud.electric import ElectricSystem
    s, prov = ElectricSystem.from_eosat1(cfg)
    raw = yaml.safe_load((repo / "sim/configs/eosat1/subsystems/prop.yaml").read_text(encoding="utf-8"))
    assert s == ElectricSystem.from_prop_yaml(raw)
    assert "prop.yaml" in prov["thrust"]
    assert s.state(0.2) == (0.0, 1165.0, 0.0008)
    # constant thrust: closed forms
    b = s.burn(0.378, 0.078)
    assert b.t == pytest.approx(1165.0 * 9.80665 * b.used / 0.0008, rel=1e-9)
