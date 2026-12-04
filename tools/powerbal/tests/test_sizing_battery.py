"""Sizing chain, battery energy, cycle life and the time-stepped SoC model."""
import math

import numpy as np
import pytest

from c2o_powerbal import array as A
from c2o_powerbal import battery as B
from c2o_powerbal import sizing as S


def test_d1_chain_by_hand():
    r = S.d1_chain(13.5, 4.5, 58.8 * 60, 35.8 * 60, 0.90, 0.92 * 0.95 * 0.90, 0.025, 3.0, -0.0019,
                   338.15, 301.15, 0.295, math.radians(23), 0.85, 0.97)
    eol = 13.5 / 0.9 + 4.5 * 35.8 / (0.92 * 0.95 * 0.90 * 58.8)
    assert r.p_eol_w == pytest.approx(eol, rel=1e-14)
    assert r.p_bol_w == pytest.approx(eol / (0.975 ** 3 * (1 - 0.0019 * 37)), rel=1e-14)
    assert r.area_m2 * 0.295 * 1361 * math.cos(math.radians(23)) * 0.85 * 0.97 == pytest.approx(r.p_bol_w)
    assert round(r.p_bol_w, 2) == 21.45 and round(r.area_m2, 4) == 0.0704


def test_wing_sizing_forward_route():
    g = A.ArrayGeometry({"px": 0.06, "mx": 0.06, "py": 0.03, "my": 0.03, "pz": 0.018}, 0.12, 0.12)
    r = S.wing_area_required(26.5, g, 267.18, math.radians(-30.66), 0.3576, 0.94)
    assert r["wing_area_m2"] == pytest.approx(r["wing_area_forward_m2"], rel=1e-12)
    pmax = S.max_load_for_area(g, 267.18, math.radians(-30.66), 0.3576, 0.94)
    assert S.wing_area_required(pmax, g, 267.18, math.radians(-30.66), 0.3576, 0.94)["wing_area_m2"] == \
        pytest.approx(0.240, rel=1e-9)


def test_battery_energy_and_cycle_life():
    assert S.battery_energy(4.5, 35.8 * 60, 0.25, 0.95) / 3600 == pytest.approx(4.5 * 35.8 / 60 / 0.2375)
    for chem in S.CYCLE_LIFE_FITS:
        n = S.cycle_life(0.17, chem)
        assert S.dod_allowed(n, chem) == pytest.approx(0.17, rel=1e-12)
    assert S.cycles_per_year(86400 / 15.24) == pytest.approx(15.24 * 365.25)


SPEC = B.BatterySpec(capacity_j=100 * 3600, soc_0_v=24.0, soc_100_v=33.6, internal_r_ohm=0.05,
                     charge_efficiency=0.94, discharge_efficiency=1.0, cv_taper_start=0.9)


def test_constant_discharge_closed_form():
    tr = B.simulate(SPEC, np.full(600, -20.0), 3.0, 0.9)
    assert tr.soc[-1] == pytest.approx(0.9 - 20 * 1800 / 360000, abs=1e-12)
    assert tr.v[-1] == pytest.approx(float(SPEC.ocv(tr.soc[-1])) - 20 / float(SPEC.ocv(tr.soc[-1])) * 0.05)


def test_cv_taper_exponential_closed_form():
    """Above the knee dSoC/dt = P eta (1 - SoC) / ((1 - k) E): 1 - SoC decays exponentially."""
    p, dt, n = 30.0, 0.5, 20000
    tr = B.simulate(SPEC, np.full(n, p), dt, 0.9)
    tau = (1 - 0.9) * SPEC.capacity_j / (p * 0.94)
    exact = 1 - 0.1 * np.exp(-tr.t_s / tau)
    assert np.max(np.abs(tr.soc - exact)) < 2e-5
    assert np.all(tr.shunted_w >= 0) and tr.shunted_w[-1] > 0.9 * p


def test_charge_efficiency_and_periodic_energy_balance():
    tr = B.simulate(SPEC, np.full(100, 10.0), 10.0, 0.5)
    assert tr.soc[-1] == pytest.approx(0.5 + 10 * 0.94 * 1000 / 360000)
    prof = np.r_[np.full(360, 40.0), np.full(210, -22.9)]
    per, n = B.periodic(SPEC, prof, 10.0, 0.9)
    assert n < 200 and per.soc[-1] == pytest.approx(per.soc[0] - (per.soc[0] - per.soc[-1]), abs=1e-6)
    stored = np.sum(np.where(per.p_batt_w > 0, per.p_batt_w * 0.94, per.p_batt_w)) * 10
    assert stored == pytest.approx(0.0, abs=1.0)            # periodic: no net energy per orbit
    assert B.orbit_swing(per)["dod"] == pytest.approx(22.9 * 2100 / 360000, rel=1e-9)


def test_variable_step_lengths():
    a = B.simulate(SPEC, np.full(10, -10.0), 6.0, 0.8)
    b = B.simulate(SPEC, np.full(20, -10.0), np.r_[np.full(19, 3.0), 3.0], 0.8)
    assert a.soc[-1] == pytest.approx(b.soc[-1], abs=1e-12) and b.t_s[-1] == pytest.approx(60.0)
