"""Propulsion model unit tests (iodine gridded-ion thruster, 2026-12).

Standalone PropBasicModel driven with controlled shared parameters: state
machine with the ignition phase, every arm interlock (distinct rejection
codes), constant-thrust physics against the rocket equation, the iodine
vapour law and hot-reservoir loss, attitude-error cross-coupling,
sub-stepping at extreme dt, failures (neutraliser, grid short, leak,
thrust degradation) and a bit-identical state round-trip mid-arc.
Design note: docs/compliance/EOSAT1_IODINE_BASELINE.md.
"""
from __future__ import annotations

import math
from pathlib import Path

import pytest
import yaml

from smo_simulator.models.prop_basic import (
    PropBasicModel, ST_SAFED, ST_ARMED, ST_FIRING, ST_INHIBIT, ST_IGNITION,
    AB_ATT_ERR, AB_GROUND, AB_BEAM, AB_ECLIPSE, AB_LOW_FLOW,
    NEUT_FAILED, NEUT_ON, NEUT_OFF, G0,
)

CONFIG_DIR = Path(__file__).resolve().parents[2] / "configs" / "eosat1"


class FakeOrbitState:
    def __init__(self):
        import numpy as np
        self.in_eclipse = False
        self.pos_eci = np.array([6828.0, 0.0, 0.0])
        self.vel_eci = np.array([0.0, 7.64, 0.0])
        from datetime import datetime, timezone
        self.utc = datetime(2026, 3, 10, tzinfo=timezone.utc)


GOOD_PARAMS = {
    0x0409: 90.0,    # iodine reservoir temperature
    0x020F: 4,       # AOCS NOMINAL
    0x0217: 0.10,    # att error
    0x0101: 90.0,    # SoC
    0x0129: 6,       # phase NOMINAL
    0x014A: 1,       # prop line ON
}


def make_model() -> PropBasicModel:
    cfg = yaml.safe_load((CONFIG_DIR / "subsystems" / "prop.yaml").read_text())
    m = PropBasicModel()
    m.configure(cfg)
    return m


def tick(m, sp=None, dt=1.0, n=1, eclipse=False):
    os_ = FakeOrbitState()
    os_.in_eclipse = eclipse
    params = dict(GOOD_PARAMS)
    if sp:
        params.update(sp)
    for _ in range(n):
        m.tick(dt, os_, params)
    return params


def load_and_arm(m, dv=0.078, direction=0, mode=1):
    tick(m)
    r = m.handle_command({"command": "set_burn", "dv_m_s": dv,
                          "direction": direction, "mode": mode})
    assert r["success"], r
    r = m.handle_command({"command": "arm", "arm_code": 0xA5C3})
    assert r["success"], r
    return m


def fire_to_end(m, dt=10.0, limit=400):
    for _ in range(limit):
        tick(m, dt=dt)
        if m._state.state not in (ST_FIRING, ST_IGNITION):
            break


class TestConfig:

    def test_hardware_sheet(self):
        m = make_model()
        assert m._state.m_prop_kg == pytest.approx(0.378)
        assert m._f_n[0] == pytest.approx(0.8e-3)
        assert m._isp_s[0] == pytest.approx(1165.0)
        assert m._p_fire_w[0] == pytest.approx(60.0)

    def test_outside_usml_xv_e_11(self):
        """USML XV(e)(11)(iv): > 300 mN AND > 1500 s, or > 15 kW."""
        cfg = yaml.safe_load((CONFIG_DIR / "subsystems" / "prop.yaml").read_text())
        thrust_mn = max(cfg["thrust_n"], cfg["thrust_low_n"]) * 1e3
        power_w = max(cfg["firing_power_w"], cfg["firing_power_low_w"])
        assert not (thrust_mn > 300.0 and cfg["isp_s"] > 1500.0)
        assert power_w <= 15000.0

    def test_reservoir_heater_matches_tcs(self):
        prop = yaml.safe_load((CONFIG_DIR / "subsystems" / "prop.yaml").read_text())
        tcs = yaml.safe_load((CONFIG_DIR / "subsystems" / "tcs.yaml").read_text())
        htr = {h["name"]: h for h in tcs["heaters"]}["thruster"]
        assert htr["power_w"] == pytest.approx(prop["reservoir_heater_w"])


class TestStateMachine:

    def test_initial_state_safed(self):
        m = make_model()
        assert m._state.state == ST_SAFED

    def test_full_nominal_cycle_with_ignition(self):
        m = make_model()
        load_and_arm(m)
        assert m._state.state == ST_ARMED
        assert m.handle_command({"command": "execute"})["success"]
        assert m._state.state == ST_IGNITION
        tick(m, n=30)
        assert m._state.state == ST_IGNITION, "ignition lasts 60 s"
        tick(m, n=31)
        assert m._state.state == ST_FIRING
        fire_to_end(m)
        assert m._state.state == ST_ARMED
        assert m._state.burn_status == 3
        assert m.handle_command({"command": "disarm"})["success"]
        assert m._state.state == ST_SAFED

    def test_execute_without_arm_refused_with_code(self):
        m = make_model()
        tick(m)
        r = m.handle_command({"command": "execute"})
        assert not r["success"]
        assert r["error_code"] == 0x0B11

    def test_ground_abort_mid_arc(self):
        m = make_model()
        load_and_arm(m)
        m.handle_command({"command": "execute"})
        tick(m, n=200)
        assert m._state.state == ST_FIRING
        m.handle_command({"command": "abort"})
        s = m._state
        assert s.state == ST_SAFED
        assert s.burn_status == 4
        assert s.abort_reason == AB_GROUND
        assert s.pending_impulse is not None
        assert s.pending_impulse["dv_mag_m_s"] > 0.0

    def test_double_abort_latches_inhibit(self):
        m = make_model()
        for _ in range(2):
            load_and_arm(m)
            m.handle_command({"command": "execute"})
            tick(m, n=90)
            m.handle_command({"command": "abort"})
            m.consume_pending_impulse()
        assert m._state.state == ST_INHIBIT
        assert m._state.inhibit_latched
        m.handle_command({"command": "set_burn", "dv_m_s": 0.05})
        r = m.handle_command({"command": "arm", "arm_code": 0xA5C3})
        assert not r["success"] and r["error_code"] == 0x0B0A
        assert not m.handle_command({"command": "inhibit_clr", "key": 1})["success"]
        assert m.handle_command({"command": "inhibit_clr",
                                 "key": 0xA5C3})["success"]
        assert m._state.state == ST_SAFED

    def test_set_burn_cap(self):
        m = make_model()
        tick(m)
        r = m.handle_command({"command": "set_burn", "dv_m_s": 0.85})
        assert not r["success"] and r["error_code"] == 0x0B0C

    def test_thrust_mode_low(self):
        m = make_model()
        tick(m)
        assert m.handle_command({"command": "set_thrust_mode", "mode": 1})["success"]
        sp = tick(m)
        assert sp[0x0B09] == pytest.approx(0.35, rel=1e-6)
        assert not m.handle_command({"command": "set_thrust_mode",
                                     "mode": 3})["success"]


class TestArmInterlocks:
    """Each interlock refuses PROP_ARM with its own distinct code and its
    bit is visible in the 0x0B15 mask."""

    CASES = [
        ("cold_reservoir", {0x0409: 60.0}, 0x0B01),
        ("hot_reservoir", {0x0409: 111.0}, 0x0B02),
        ("aocs_mode", {0x020F: 2}, 0x0B04),
        ("att_error", {0x0217: 3.5}, 0x0B05),
        ("low_soc", {0x0101: 30.0}, 0x0B06),
        ("phase", {0x0129: 4}, 0x0B07),
    ]

    @pytest.mark.parametrize("name,perturb,code",
                             CASES, ids=[c[0] for c in CASES])
    def test_single_interlock_refuses(self, name, perturb, code):
        m = make_model()
        tick(m, sp=perturb)
        m.handle_command({"command": "set_burn", "dv_m_s": 0.05})
        tick(m, sp=perturb)
        r = m.handle_command({"command": "arm", "arm_code": 0xA5C3})
        assert not r["success"], f"{name}: arm must be refused"
        assert r["error_code"] == code, f"{name}: wrong code {r}"
        assert m._state.state == ST_SAFED

    def test_eclipse_interlock(self):
        m = make_model()
        tick(m, eclipse=True)
        m.handle_command({"command": "set_burn", "dv_m_s": 0.05})
        tick(m, eclipse=True)
        r = m.handle_command({"command": "arm", "arm_code": 0xA5C3})
        assert not r["success"] and r["error_code"] == 0x0B08

    def test_failed_neutraliser_blocks_arm_until_other_selected(self):
        m = make_model()
        m.inject_failure("neutraliser_failed", branch=0)
        tick(m)
        m.handle_command({"command": "set_burn", "dv_m_s": 0.05})
        tick(m)
        r = m.handle_command({"command": "arm", "arm_code": 0xA5C3})
        assert not r["success"] and r["error_code"] == 0x0B09
        assert not m.handle_command({"command": "neut_select",
                                     "branch": 0})["success"]
        assert m.handle_command({"command": "neut_select", "branch": 1})["success"]
        tick(m)
        assert m.handle_command({"command": "arm", "arm_code": 0xA5C3})["success"]

    def test_no_burn_loaded(self):
        m = make_model()
        tick(m)
        r = m.handle_command({"command": "arm", "arm_code": 0xA5C3})
        assert not r["success"] and r["error_code"] == 0x0B0B

    def test_stale_burn_outside_arm_window(self):
        m = make_model()
        tick(m)
        m.handle_command({"command": "set_burn", "dv_m_s": 0.05})
        tick(m, dt=60.0, n=6)
        r = m.handle_command({"command": "arm", "arm_code": 0xA5C3})
        assert not r["success"] and r["error_code"] == 0x0B0B

    def test_bad_arm_code(self):
        m = make_model()
        tick(m)
        m.handle_command({"command": "set_burn", "dv_m_s": 0.05})
        r = m.handle_command({"command": "arm", "arm_code": 0x1234})
        assert not r["success"] and r["error_code"] == 0x0B0F

    def test_cold_reservoir_named_in_mask(self):
        m = make_model()
        tick(m, sp={0x0409: 20.0})
        assert int(m._state.arm_inhibit_mask) & 0x001


class TestArcPhysics:

    def test_one_arc_against_rocket_equation(self):
        """0.078 m/s N1 arc: ~1200 s of firing at 0.8 mN on 12.378 kg, and
        the dv matches Tsiolkovsky on the iodine the firing used."""
        m = make_model()
        load_and_arm(m, dv=0.078, mode=1)
        m.handle_command({"command": "execute"})
        tick(m, n=60)                      # ignition
        m0 = m._state.m_prop_kg
        fire_to_end(m, dt=1.0, limit=2000)
        s = m._state
        assert s.burn_status == 3
        assert s.burn_dv_achieved_m_s == pytest.approx(0.078, abs=1e-5)
        assert s.burn_elapsed_s == pytest.approx(0.078 * 12.378 / 0.8e-3, rel=0.01)
        used = m0 - s.m_prop_kg
        dv_pred = 1165.0 * G0 * math.log((12.0 + m0) / (12.0 + m0 - used))
        assert s.burn_dv_achieved_m_s == pytest.approx(dv_pred, rel=0.01)
        assert used * 1e6 == pytest.approx(1200 * 0.07, rel=0.05)   # ~84 mg

    def test_dv_remaining_at_bol(self):
        """~354 m/s on the full load less the 19 g residual."""
        m = make_model()
        tick(m, sp={0x0409: 15.0})
        exp = 1165.0 * G0 * math.log(12.378 / 12.019)
        assert m.dv_remaining_m_s() == pytest.approx(exp, rel=0.01)
        assert 320.0 < m.dv_remaining_m_s() < 345.0

    def test_vapour_pressure_law(self):
        m = make_model()
        assert m.vapour_kpa(80.0) == pytest.approx(1.95, abs=0.05)
        assert m.vapour_kpa(100.0) == pytest.approx(5.99, abs=0.1)
        assert m.vapour_kpa(20.0) < 0.05

    def test_hot_reservoir_leaks_cold_does_not(self):
        m = make_model()
        sp = tick(m, sp={0x0409: 15.0}, dt=60.0, n=60)
        assert sp[0x0B16] < 0.001
        m0 = m._state.m_prop_kg
        sp = tick(m, sp={0x0409: 90.0}, dt=60.0, n=60)        # 1 h hot idle
        lost_mg = (m0 - m._state.m_prop_kg) * 1e6
        assert sp[0x0B16] == pytest.approx(0.0686, rel=0.05)
        assert lost_mg == pytest.approx(0.0686 * 3600, rel=0.05)

    def test_attitude_error_costs_cos_theta(self):
        m = make_model()
        m.handle_command({"command": "set_limits", "att_err_max_deg": 45.0})
        tick(m, sp={0x0217: 30.0})
        m.handle_command({"command": "set_burn", "dv_m_s": 0.05, "mode": 1})
        tick(m, sp={0x0217: 30.0})
        m._state.state = ST_FIRING      # bypass the arm gate to test physics
        m._state.burn_status = 2
        for _ in range(200):
            tick(m, sp={0x0217: 30.0}, dt=10.0)
            if m._state.state != ST_FIRING:
                break
        imp = m._state.pending_impulse
        assert imp is not None
        import numpy as np
        dv = np.array(imp["dv_eci_km_s"]) * 1e3
        v_hat = np.array([0.0, 1.0, 0.0])
        along = float(abs(np.dot(dv, v_hat)))
        lateral = float(np.linalg.norm(dv - np.dot(dv, v_hat) * v_hat))
        assert along == pytest.approx(0.05 * 0.866, rel=0.01)
        assert lateral == pytest.approx(0.05 * 0.5, rel=0.01)

    def test_abort_on_attitude_error_mid_arc(self):
        m = make_model()
        load_and_arm(m)
        m.handle_command({"command": "execute"})
        tick(m, n=100)
        assert m._state.state == ST_FIRING
        tick(m, sp={0x0217: 5.0})
        s = m._state
        assert s.state == ST_SAFED and s.abort_reason == AB_ATT_ERR
        assert s.pending_impulse is not None

    def test_eclipse_entry_aborts(self):
        m = make_model()
        load_and_arm(m)
        m.handle_command({"command": "execute"})
        tick(m, n=100)
        tick(m, eclipse=True)
        assert m._state.state == ST_SAFED
        assert m._state.abort_reason == AB_ECLIPSE

    def test_cold_reservoir_aborts_firing(self):
        m = make_model()
        load_and_arm(m)
        m.handle_command({"command": "execute"})
        tick(m, n=100)
        tick(m, sp={0x0409: 70.0})
        assert m._state.abort_reason == AB_LOW_FLOW

    def test_giant_dt_substeps_keep_dv_accurate(self):
        m = make_model()
        load_and_arm(m, dv=0.078, mode=1)
        m.handle_command({"command": "execute"})
        tick(m, dt=1000.0, n=2)
        s = m._state
        assert s.state == ST_ARMED
        assert s.burn_dv_achieved_m_s == pytest.approx(0.078, rel=0.005)

    def test_retrograde_flips_the_impulse(self):
        m = make_model()
        load_and_arm(m, dv=0.02, direction=1, mode=1)
        m.handle_command({"command": "execute"})
        fire_to_end(m)
        import numpy as np
        dv = np.array(m._state.pending_impulse["dv_eci_km_s"]) * 1e3
        assert dv[1] < 0, "retrograde arc must oppose +Y velocity"

    def test_power_draw_by_state(self):
        m = make_model()
        sp = tick(m, sp={0x041B: 0})
        assert sp[0x0B1B] == pytest.approx(2.0)
        sp = tick(m, sp={0x041B: 1})
        assert sp[0x0B1B] == pytest.approx(22.0)
        load_and_arm(m)
        m.handle_command({"command": "execute"})
        sp = tick(m, sp={0x041B: 0})
        assert sp[0x0B1B] == pytest.approx(35.0)
        sp = tick(m, sp={0x041B: 0}, n=61)
        assert sp[0x0B1B] == pytest.approx(60.0)
        assert sp[0x0B20] > 10.0 and sp[0x0B21] == pytest.approx(1100.0)
        sp = tick(m, sp={0x014A: 0})
        assert sp[0x0B1B] == 0.0


class TestFailuresAndTelemetry:

    def test_leak_depletes_and_publishes(self):
        m = make_model()
        m.inject_failure("leak", rate_mg_s=5.0)
        sp = tick(m, sp={0x0409: 15.0}, dt=60.0, n=10)
        assert sp[0x0B16] == pytest.approx(5.0, rel=0.01)
        assert m._state.m_prop_kg < 0.378 - 0.0029
        m.clear_failure("leak")
        assert m._state.leak_rate_mg_s == 0.0

    def test_thrust_degraded_scales_estimate_and_isp(self):
        m = make_model()
        m.inject_failure("thrust_degraded", magnitude=0.55)
        sp = tick(m)
        assert sp[0x0B09] == pytest.approx(0.55 * 0.8, rel=0.01)
        assert sp[0x0B0A] == pytest.approx(0.55 * 1165.0, rel=0.01)

    def test_neutraliser_failure_mid_arc_aborts(self):
        m = make_model()
        load_and_arm(m)
        m.handle_command({"command": "execute"})
        sp = tick(m, n=100)
        assert sp[0x0B1E] == NEUT_ON and sp[0x0B1F] == NEUT_OFF
        m.inject_failure("neutraliser_failed", branch=0)
        sp = tick(m)
        assert m._state.abort_reason == AB_BEAM
        assert sp[0x0B1E] == NEUT_FAILED

    def test_grid_short_trips_at_beam_start(self):
        m = make_model()
        m.inject_failure("grid_short")
        load_and_arm(m)
        m.handle_command({"command": "execute"})
        tick(m, n=61)
        assert m._state.state == ST_SAFED
        assert m._state.abort_reason == AB_BEAM
        assert m._state.pending_impulse is None, "no beam, no dv"
        m.clear_failure("grid_short")
        assert not m._state.grid_short

    def test_all_block_params_published(self):
        m = make_model()
        sp = tick(m)
        retired = {0x0B01, 0x0B05, 0x0B06, 0x0B07, 0x0B08}
        for pid in range(0x0B00, 0x0B22):
            if pid in retired:
                assert pid not in sp, f"retired 0x{pid:04X} still published"
            else:
                assert pid in sp, f"0x{pid:04X} not published"

    def test_state_round_trip_mid_arc_bit_identical(self):
        m = make_model()
        load_and_arm(m, dv=0.05, mode=1)
        m.handle_command({"command": "execute"})
        tick(m, n=100)
        assert m._state.state == ST_FIRING
        snap = m.get_state()
        m2 = make_model()
        m2.set_state(snap)
        assert m2.get_state() == snap
        for _ in range(100):
            tick(m, dt=10.0); tick(m2, dt=10.0)
            assert m2._state.burn_dv_mag_m_s == m._state.burn_dv_mag_m_s
            if m._state.state != ST_FIRING:
                break
        assert m2._state.state == m._state.state
        assert m2._state.m_prop_kg == m._state.m_prop_kg
