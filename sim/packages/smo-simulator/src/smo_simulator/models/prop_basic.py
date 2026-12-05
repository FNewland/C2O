"""SMO Simulator — Propulsion Model (iodine gridded-ion thruster, 2026-12).

NPT30-I2-class iodine electric thruster: solid iodine in a heated porous
reservoir, an RF gridded-ion discharge and two filament neutralisers, one
thruster on -X firing along +X body. Replaces the LMP-103S blowdown module
(docs/compliance/EOSAT1_IODINE_BASELINE.md). The system exists for
DEBRIS-AVOIDANCE, limited orbit maintenance (drag make-up) and the
END-OF-LIFE perigee lowering (ruling Q3 as amended: 513 -> 390 km perigee),
all flown as low-thrust arcs of about 20 min, one per orbit.

Physics:
    reservoir temperature  T_res = tcs.temp_thruster (0x0409), heated by the
                           TCS thruster circuit (HEATER_THRUSTER, 20 W)
    iodine vapour          P_vap = exp(A - B/T_res)  [kPa]
    firing (thrust-locked) F = F_mode * perf_factor, mdot = F_mode/(Isp g0)
    hot idle loss          mdot_idle = F_mode/(Isp g0) * P_vap/P_nom
                           (no discharge, no valve: a warm reservoir leaks)
    dv                    += (F/m) dt   (sub-stepped at <= 1 s while FIRING)

Attitude coupling: along-track dv is dv*cos(theta) with theta =
aocs.att_error (0x0217); dv*sin(theta) goes along the orbit normal. The
thrust offset (5 mm) publishes a disturbance torque (0x0B17).

Orbit coupling: a 20-min arc turns the velocity by ~76 deg, so one impulse
along the end-of-arc velocity would be wrong. The dv is accumulated as an
ECI vector along the velocity of each tick and handed to the engine in
segments of at most SEGMENT_S (300 s, ~19 deg of arc), each applied as an
impulse at its own mid-point.

State machine:
    SAFED(0) -PROP_ARM-> ARMED(1) -PROP_EXECUTE-> IGNITION(4) -60 s->
    FIRING(2) -cut-off-> ARMED
    any abort -> SAFED; a second abort latches INHIBIT(3), cleared only by
    PROP_INHIBIT_CLR from the ground.

Out of scope (configs/eosat1/subsystems/prop.yaml, docs/PROPULSION_GUIDE.md):
discharge plasma physics, grid erosion against time (taught through
thrust_degraded), thrust-vector steering, plume deposition, RF EMC,
closed-loop orbit control, conjunction screening.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from smo_common.models.subsystem import SubsystemModel
from smo_simulator.failure_spec import (
    FailureSpec, ParamSpec, T_FLOAT, enum, number,
)

G0 = 9.80665

# States (0x0B00)
ST_SAFED, ST_ARMED, ST_FIRING, ST_INHIBIT, ST_IGNITION = 0, 1, 2, 3, 4

# Abort reasons (0x0B14)
AB_NONE, AB_ATT_ERR, AB_LOW_FLOW, AB_OVERTEMP, AB_LOW_SOC, AB_ECLIPSE, \
    AB_GROUND, AB_TIMEOUT, AB_BEAM = range(9)

# Arm-inhibit bitmask bits (0x0B15)
INH_RES_COLD = 1 << 0
INH_RES_HOT = 1 << 1
INH_PROPELLANT = 1 << 2
INH_AOCS_MODE = 1 << 3
INH_ATT_ERR = 1 << 4
INH_SOC = 1 << 5
INH_PHASE = 1 << 6
INH_ECLIPSE = 1 << 7
INH_NEUT = 1 << 8
INH_LATCHED = 1 << 9
INH_NO_BURN = 1 << 10

# Distinct S1(8) execution-failure codes, one per interlock.
_INTERLOCK_CODES = {
    INH_RES_COLD: (0x0B01, "iodine reservoir below the arm temperature"),
    INH_RES_HOT: (0x0B02, "iodine reservoir above its maximum temperature"),
    INH_PROPELLANT: (0x0B03, "insufficient usable iodine"),
    INH_AOCS_MODE: (0x0B04, "AOCS not in a burn-capable mode (NOMINAL/FINE/INERTIAL)"),
    INH_ATT_ERR: (0x0B05, "attitude error above the arm limit"),
    INH_SOC: (0x0B06, "battery SoC below the arm limit"),
    INH_PHASE: (0x0B07, "spacecraft not in NOMINAL phase"),
    INH_ECLIPSE: (0x0B08, "firing not permitted in eclipse"),
    INH_NEUT: (0x0B09, "selected neutraliser failed (PROP_NEUT_SELECT the other)"),
    INH_LATCHED: (0x0B0A, "propulsion inhibit latched (PROP_INHIBIT_CLR required)"),
    INH_NO_BURN: (0x0B0B, "no burn loaded (PROP_SET_BURN within the arm window)"),
}

# Shared parameters read from other subsystems
_P_RESERVOIR = 0x0409    # tcs.temp_thruster (iodine reservoir)
_P_HTR_RES = 0x041B      # tcs.htr_thruster (reservoir heater state)
_P_AOCS_MODE = 0x020F
_P_ATT_ERROR = 0x0217
_P_BAT_SOC = 0x0101
_P_SC_PHASE = 0x0129
_P_PROP_LINE = 0x014A    # eps.pl_prop (EPS propulsion power line)

# Neutraliser state enum (0x0B1E/0x0B1F)
NEUT_OFF, NEUT_ON, NEUT_FAILED = 0, 1, 2

# Thrust modes (PROP_SET_THRUST_MODE)
MODE_N1, MODE_LOW = 0, 1

# Longest stretch of an arc handed to the orbit as one impulse (s).
SEGMENT_S = 300.0


@dataclass
class PropState:
    state: int = ST_SAFED
    m_prop_kg: float = 0.378
    tank_temp_c: float = 15.0      # iodine reservoir (mirror of 0x0409)
    vapour_kpa: float = 0.0
    neut_select: int = 0           # 0 = A, 1 = B
    neut_a_failed: bool = False
    neut_b_failed: bool = False
    grid_short: bool = False
    thrust_mode: int = MODE_N1
    line_on: bool = True
    inhibit_latched: bool = False
    ground_inhibit: bool = False
    dv_accum_m_s: float = 0.0      # lifetime accumulated delta-V
    burn_count: int = 0
    total_on_time_s: float = 0.0
    start_count: int = 0
    abort_reason: int = AB_NONE
    abort_count: int = 0
    arm_inhibit_mask: int = 0
    leak_rate_mg_s: float = 0.0    # injected iodine loss (failure)
    idle_loss_mg_s: float = 0.0    # hot-reservoir vapour loss (physics)
    perf_factor: float = 1.0       # thrust degradation knob (1.0 nominal)
    # Loaded burn (PROP_SET_BURN)
    burn_dv_cmd_m_s: float = 0.0
    burn_direction: int = 0        # 0=prograde, 1=retrograde
    burn_mode: int = 1             # 0=timed, 1=closed-loop dv cut-off
    burn_t_start_cuc: int = 0
    burn_time_cmd_s: float = 0.0   # predicted firing duration at load time
    burn_loaded: bool = False
    burn_loaded_met_s: float = -1.0e9
    # Ignition sequence
    ignition_elapsed_s: float = 0.0
    # Active burn integration
    burn_elapsed_s: float = 0.0
    burn_dv_at_m_s: float = 0.0    # along-track component (cos theta)
    burn_dv_lat_m_s: float = 0.0   # lateral component (sin theta)
    burn_dv_mag_m_s: float = 0.0   # |dv| this burn
    # Current orbit-impulse segment (ECI m/s, its |dv| and duration)
    seg_dv_eci: list = field(default_factory=lambda: [0.0, 0.0, 0.0])
    seg_dv_mag_m_s: float = 0.0
    seg_t_s: float = 0.0
    burn_status: int = 0           # 0 idle 1 armed 2 firing 3 complete 4 aborted
    burn_dv_achieved_m_s: float = 0.0
    burn_start_utc: str = ""
    # Onboard abort thresholds (PROP_SET_LIMITS)
    lim_att_err_max_deg: float = 2.0
    lim_res_min_c: float = 75.0
    lim_res_max_c: float = 110.0
    lim_t_burn_max_s: float = 1800.0
    # Cached cross-subsystem reads (round-trips so a restored mid-burn
    # breakpoint aborts/continues identically)
    met_s: float = 0.0
    in_eclipse: bool = False
    last_att_error_deg: float = 0.0
    # Edge/latch trackers
    _prev_low_prop: bool = False
    _prev_depleted: bool = False
    _prev_res_cold: bool = False
    _prev_res_hot: bool = False
    _prev_leak: bool = False
    # Pending orbit impulse (consumed by the engine after the tick)
    pending_impulse: dict | None = None


class PropBasicModel(SubsystemModel):
    """Iodine gridded-ion thruster (debris avoidance, drag make-up, disposal)."""

    def __init__(self):
        self._state = PropState()
        import random as _random
        self.rng = _random.Random(20260731)  # engine overrides via derive_rng
        self._engine = None
        self._param_ids: dict[str, int] = {}
        # Hardware sheet defaults (configs/eosat1/subsystems/prop.yaml wins)
        self._sc_dry_mass_kg = 12.0
        self._m_prop0_kg = 0.378
        self._m_residual_kg = 0.019
        self._f_n = {MODE_N1: 0.0008, MODE_LOW: 0.00035}
        self._isp_s = {MODE_N1: 1165.0, MODE_LOW: 1165.0}
        self._p_fire_w = {MODE_N1: 60.0, MODE_LOW: 50.0}
        self._thrust_offset_m = 0.005
        self._ignition_time_s = 60.0
        self._ignition_power_w = 35.0
        self._ppu_standby_w = 2.0
        self._grid_v = 1100.0
        self._beam_ma = 12.0
        self._vap_a = 21.576
        self._vap_b = 7383.0
        self._vap_nom_kpa = 3.47
        self._reservoir_heater_w = 20.0
        self._arm_code = 0xA5C3
        self._arm_window_s = 300.0
        self._max_burn_dv = 0.5
        self.max_speed_during_burn = 10.0
        # Interlock thresholds
        self._ilk = {
            "reservoir_min_c": 80.0,
            "reservoir_max_c": 110.0,
            "prop_min_g": 19.0,
            "aocs_modes": [4, 5, 9],
            "att_err_max_deg": 2.0,
            "soc_min_pct": 45.0,
            "min_phase": 6,
            "allow_eclipse_burn": False,
        }

    # ── SubsystemModel interface ─────────────────────────────────────

    @property
    def name(self) -> str:
        return "prop"

    def configure(self, config: dict[str, Any]) -> None:
        g = config.get
        self._sc_dry_mass_kg = float(g("sc_dry_mass_kg", self._sc_dry_mass_kg))
        self._m_prop0_kg = float(g("propellant_mass_kg", self._m_prop0_kg))
        self._m_residual_kg = float(g("residual_propellant_kg", self._m_residual_kg))
        self._f_n[MODE_N1] = float(g("thrust_n", self._f_n[MODE_N1]))
        self._isp_s[MODE_N1] = float(g("isp_s", self._isp_s[MODE_N1]))
        self._p_fire_w[MODE_N1] = float(g("firing_power_w", self._p_fire_w[MODE_N1]))
        self._f_n[MODE_LOW] = float(g("thrust_low_n", self._f_n[MODE_LOW]))
        self._isp_s[MODE_LOW] = float(g("isp_low_s", self._isp_s[MODE_LOW]))
        self._p_fire_w[MODE_LOW] = float(g("firing_power_low_w", self._p_fire_w[MODE_LOW]))
        self._thrust_offset_m = float(g("thrust_offset_mm", 5.0)) * 1e-3
        self._ignition_time_s = float(g("ignition_time_s", self._ignition_time_s))
        self._ignition_power_w = float(g("ignition_power_w", self._ignition_power_w))
        self._ppu_standby_w = float(g("ppu_standby_power_w", self._ppu_standby_w))
        self._grid_v = float(g("grid_voltage_v", self._grid_v))
        self._beam_ma = float(g("beam_current_ma", self._beam_ma))
        self._vap_a = float(g("vapour_a", self._vap_a))
        self._vap_b = float(g("vapour_b_k", self._vap_b))
        self._vap_nom_kpa = float(g("vapour_nominal_kpa", self._vap_nom_kpa))
        self._arm_code = int(g("arm_code", self._arm_code))
        self._arm_window_s = float(g("arm_window_s", self._arm_window_s))
        self._max_burn_dv = float(g("max_burn_dv_m_s", self._max_burn_dv))
        ilk = g("interlocks", {}) or {}
        for k, v in ilk.items():
            if k in self._ilk and v is not None:
                self._ilk[k] = v
        ab = g("abort", {}) or {}
        s = self._state
        s.lim_att_err_max_deg = float(ab.get("att_err_max_deg", s.lim_att_err_max_deg))
        s.lim_res_min_c = float(ab.get("reservoir_min_c", s.lim_res_min_c))
        s.lim_res_max_c = float(ab.get("reservoir_max_c", s.lim_res_max_c))
        s.lim_t_burn_max_s = float(ab.get("t_burn_max_s", s.lim_t_burn_max_s))
        s.m_prop_kg = self._m_prop0_kg
        self._param_ids = g("param_ids", {}) or {}
        # Reservoir heater power: the TCS thruster circuit (tcs.yaml), billed
        # here on the prop line; a content test keeps the two equal.
        self._reservoir_heater_w = float(g("reservoir_heater_w",
                                           self._reservoir_heater_w))
        # simulation.yaml prop: block (merged by the engine under "simulation")
        sim = g("simulation", {}) or {}
        self.max_speed_during_burn = float(
            sim.get("max_speed_during_burn",
                    g("max_speed_during_burn", self.max_speed_during_burn)))
        if sim.get("allow_eclipse_burn") is not None:
            self._ilk["allow_eclipse_burn"] = bool(sim["allow_eclipse_burn"])
        if sim.get("initial_propellant_kg") is not None:
            s.m_prop_kg = float(sim["initial_propellant_kg"])

    # ── Physics helpers ──────────────────────────────────────────────

    def vapour_kpa(self, t_c: float) -> float:
        """Iodine vapour pressure over the solid, kPa (two-point fit)."""
        return math.exp(self._vap_a - self._vap_b / (t_c + 273.15))

    def _thrust_n(self) -> float:
        return self._f_n[self._state.thrust_mode] * self._state.perf_factor

    def _mdot_kg_s(self) -> float:
        """Firing mass flow (thrust-locked: set by the mode, not by wear)."""
        m = self._state.thrust_mode
        return self._f_n[m] / (self._isp_s[m] * G0)

    def _isp_eff_s(self) -> float:
        md = self._mdot_kg_s()
        return self._thrust_n() / (md * G0) if md > 0 else 0.0

    def _sc_mass_kg(self) -> float:
        return self._sc_dry_mass_kg + max(self._state.m_prop_kg, 0.0)

    def usable_kg(self) -> float:
        return max(self._state.m_prop_kg - self._m_residual_kg, 0.0)

    def dv_remaining_m_s(self) -> float:
        """Tsiolkovsky on the usable iodine at the current mode's Isp."""
        m0 = self._sc_dry_mass_kg + self._m_residual_kg + self.usable_kg()
        mf = self._sc_dry_mass_kg + self._m_residual_kg
        return self._isp_eff_s() * G0 * math.log(max(m0 / mf, 1.0))

    def predict_burn_time_s(self, dv_m_s: float) -> float:
        """Predicted firing duration (excluding ignition) for a dv burn."""
        f = self._thrust_n()
        if f <= 1e-9:
            return 0.0
        return dv_m_s * self._sc_mass_kg() / f

    def _neut_failed(self, idx: int) -> bool:
        s = self._state
        return s.neut_a_failed if idx == 0 else s.neut_b_failed

    # ── Interlocks ───────────────────────────────────────────────────

    def _interlock_mask(self, require_burn: bool = True) -> int:
        s = self._state
        mask = 0
        if s.tank_temp_c < float(self._ilk["reservoir_min_c"]):
            mask |= INH_RES_COLD
        if s.tank_temp_c > float(self._ilk["reservoir_max_c"]):
            mask |= INH_RES_HOT
        if s.m_prop_kg * 1e3 <= float(self._ilk["prop_min_g"]):
            mask |= INH_PROPELLANT
        if int(self._aocs_mode) not in [int(m) for m in self._ilk["aocs_modes"]]:
            mask |= INH_AOCS_MODE
        if s.last_att_error_deg >= float(self._ilk["att_err_max_deg"]):
            mask |= INH_ATT_ERR
        if self._bat_soc <= float(self._ilk["soc_min_pct"]):
            mask |= INH_SOC
        if self._sc_phase < int(self._ilk["min_phase"]):
            mask |= INH_PHASE
        if s.in_eclipse and not bool(self._ilk["allow_eclipse_burn"]):
            mask |= INH_ECLIPSE
        if self._neut_failed(s.neut_select):
            mask |= INH_NEUT
        if s.inhibit_latched or s.ground_inhibit:
            mask |= INH_LATCHED
        if require_burn and not (
                s.burn_loaded
                and (s.met_s - s.burn_loaded_met_s) <= self._arm_window_s):
            mask |= INH_NO_BURN
        return mask

    # ── Tick ─────────────────────────────────────────────────────────

    def tick(self, dt: float, orbit_state: Any,
             shared_params: dict[int, float]) -> None:
        s = self._state
        s.met_s += dt
        self._last_orbit_state = orbit_state

        # Cross-subsystem reads (cached on the state so a breakpoint restore
        # sees the same world the save did)
        s.in_eclipse = bool(getattr(orbit_state, "in_eclipse", False))
        s.tank_temp_c = float(shared_params.get(_P_RESERVOIR, s.tank_temp_c))
        s.vapour_kpa = self.vapour_kpa(s.tank_temp_c)
        s.last_att_error_deg = float(
            shared_params.get(_P_ATT_ERROR, s.last_att_error_deg))
        self._aocs_mode = int(shared_params.get(_P_AOCS_MODE, -1))
        self._bat_soc = float(shared_params.get(_P_BAT_SOC, 100.0))
        self._sc_phase = int(shared_params.get(_P_SC_PHASE, 6))
        line_present = _P_PROP_LINE in shared_params
        s.line_on = (bool(shared_params.get(_P_PROP_LINE, 0))
                     if line_present else True)

        # EPS line dropped (load shed / overcurrent / ground): a firing or an
        # ignition aborts, an armed system safes.
        if not s.line_on:
            if s.state in (ST_FIRING, ST_IGNITION):
                self._abort(AB_LOW_SOC, "EPS prop line shed during firing",
                            orbit_state)
            elif s.state == ST_ARMED:
                s.state = ST_SAFED
                s.burn_status = 0
                self._emit(0x0801, "INFO",
                           "PROP_DISARMED: EPS prop line unpowered")

        # Iodine lost outside firing: a hot reservoir without a discharge
        # leaks vapour through the discharge chamber and grids (no valve),
        # plus any injected loss.
        if s.state == ST_FIRING:
            s.idle_loss_mg_s = 0.0
        else:
            s.idle_loss_mg_s = (self._mdot_kg_s() * 1e6
                                * s.vapour_kpa / max(self._vap_nom_kpa, 1e-9))
        loss_kg_s = (s.idle_loss_mg_s + s.leak_rate_mg_s) * 1e-6
        if loss_kg_s > 0.0 and s.m_prop_kg > 0.0:
            s.m_prop_kg = max(s.m_prop_kg - loss_kg_s * dt, 0.0)

        # Ignition sequence, then firing integration (sub-stepped)
        if s.state == ST_IGNITION:
            self._tick_ignition(dt, orbit_state)
        elif s.state == ST_FIRING:
            self._integrate_burn(dt, orbit_state)

        self._threshold_events()

        # Live arm-inhibit mask — the single most useful trainee parameter
        s.arm_inhibit_mask = self._interlock_mask(
            require_burn=(s.state == ST_SAFED))

        self._publish(shared_params)

    def _common_abort_checks(self, orbit_state: Any) -> bool:
        """Checks shared by IGNITION and FIRING. True if an abort happened."""
        s = self._state
        if s.last_att_error_deg > s.lim_att_err_max_deg:
            self._abort(AB_ATT_ERR,
                        f"attitude error {s.last_att_error_deg:.2f} deg "
                        f"> {s.lim_att_err_max_deg:.2f} deg", orbit_state)
            return True
        if s.tank_temp_c < s.lim_res_min_c:
            self._abort(AB_LOW_FLOW,
                        f"reservoir {s.tank_temp_c:.1f} C below "
                        f"{s.lim_res_min_c:.0f} C: iodine flow too low",
                        orbit_state)
            return True
        if s.tank_temp_c > s.lim_res_max_c:
            self._abort(AB_OVERTEMP,
                        f"reservoir {s.tank_temp_c:.1f} C over limit",
                        orbit_state)
            return True
        if s.in_eclipse and not bool(self._ilk["allow_eclipse_burn"]):
            self._abort(AB_ECLIPSE, "eclipse entry during firing", orbit_state)
            return True
        if self._neut_failed(s.neut_select):
            self._abort(AB_BEAM, "selected neutraliser failed", orbit_state)
            return True
        if s.m_prop_kg <= self._m_residual_kg:
            self._abort(AB_LOW_FLOW, "usable iodine depleted", orbit_state)
            return True
        return False

    def _tick_ignition(self, dt: float, orbit_state: Any) -> None:
        s = self._state
        if self._common_abort_checks(orbit_state):
            return
        s.ignition_elapsed_s += dt
        if s.ignition_elapsed_s < self._ignition_time_s:
            return
        # Grid high voltage comes on at the end of ignition.
        if s.grid_short:
            self._emit(0x0809, "HIGH",
                       "PROP_GRID_SHORT: grid high voltage tripped at start")
            self._abort(AB_BEAM, "grid short: HV trip at beam start",
                        orbit_state)
            return
        leftover = s.ignition_elapsed_s - self._ignition_time_s
        s.state = ST_FIRING
        s.burn_status = 2
        s.burn_elapsed_s = 0.0
        self._emit(0x0813, "INFO",
                   f"PROP_BEAM_ON: {self._thrust_n() * 1e3:.2f} mN, "
                   f"neutraliser {'AB'[s.neut_select]}")
        if leftover > 0.0:
            self._integrate_burn(leftover, orbit_state)

    def _integrate_burn(self, dt: float, orbit_state: Any) -> None:
        s = self._state
        if self._common_abort_checks(orbit_state):
            return
        if s.grid_short:
            self._emit(0x0809, "HIGH", "PROP_GRID_SHORT: beam tripped")
            self._abort(AB_BEAM, "grid short: beam tripped", orbit_state)
            return
        if s.burn_elapsed_s >= s.lim_t_burn_max_s:
            self._abort(AB_TIMEOUT, "firing watchdog timeout", orbit_state)
            return

        n_sub = max(1, min(int(math.ceil(dt / 1.0)), 600))
        h = dt / n_sub
        theta = math.radians(min(abs(s.last_att_error_deg), 90.0))
        u_dir = self._thrust_dir_eci(orbit_state, theta)
        f_n = self._thrust_n()
        mdot = self._mdot_kg_s()
        done = False
        for _ in range(n_sub):
            m = self._sc_mass_kg()
            a = f_n / m
            h_use = h
            if s.burn_mode == 1 and a > 1e-12:
                t_need = (s.burn_dv_cmd_m_s - s.burn_dv_mag_m_s) / a
                if t_need <= h:
                    h_use = max(t_need, 0.0)
                    done = True
            elif s.burn_mode == 0:
                t_left = s.burn_time_cmd_s - s.burn_elapsed_s
                if t_left <= h:
                    h_use = max(t_left, 0.0)
                    done = True
            s.burn_dv_mag_m_s += a * h_use
            s.burn_dv_at_m_s += a * h_use * math.cos(theta)
            s.burn_dv_lat_m_s += a * h_use * math.sin(theta)
            s.seg_dv_mag_m_s += a * h_use
            s.seg_t_s += h_use
            if u_dir is not None:
                for k in range(3):
                    s.seg_dv_eci[k] += a * h_use * float(u_dir[k])
            s.m_prop_kg = max(s.m_prop_kg - mdot * h_use, 0.0)
            s.burn_elapsed_s += h_use
            s.total_on_time_s += h_use
            if done or s.m_prop_kg <= self._m_residual_kg:
                break
        if done:
            self._complete_burn(orbit_state)
        elif s.m_prop_kg <= self._m_residual_kg:
            self._abort(AB_LOW_FLOW, "usable iodine depleted mid-firing",
                        orbit_state)
        elif s.seg_t_s >= SEGMENT_S:
            self._close_segment(orbit_state)

    def _thrust_dir_eci(self, orbit_state: Any, theta: float):
        """Unit dv direction in ECI for this tick: +/- v-hat by direction,
        tilted by the attitude error towards the orbit normal."""
        r = np.asarray(getattr(orbit_state, "pos_eci", np.zeros(3)), float)
        v = np.asarray(getattr(orbit_state, "vel_eci", np.zeros(3)), float)
        if np.linalg.norm(v) < 1e-6:
            return None
        v_hat = v / np.linalg.norm(v)
        h = np.cross(r, v)
        h_hat = h / (np.linalg.norm(h) + 1e-12)
        sign = -1.0 if self._state.burn_direction == 1 else 1.0
        return sign * math.cos(theta) * v_hat + math.sin(theta) * h_hat

    def _burn_impulse(self, orbit_state: Any) -> dict | None:
        """Close the current segment as one ECI impulse (m/s -> km/s),
        timestamped at the segment mid-point."""
        s = self._state
        if s.seg_dv_mag_m_s <= 0.0:
            return None
        dv_m_s = np.asarray(s.seg_dv_eci, float)
        from datetime import timedelta
        utc_end = getattr(orbit_state, "utc", None) if orbit_state is not None else None
        utc_mid = (utc_end - timedelta(seconds=s.seg_t_s / 2.0)
                   if utc_end is not None else None)
        imp = {
            "dv_eci_km_s": (dv_m_s / 1e3).tolist(),
            "dv_mag_m_s": float(s.seg_dv_mag_m_s),
            "utc_mid": utc_mid.isoformat() if utc_mid else None,
        }
        s.seg_dv_eci = [0.0, 0.0, 0.0]
        s.seg_dv_mag_m_s = 0.0
        s.seg_t_s = 0.0
        return imp

    def _close_segment(self, orbit_state: Any) -> None:
        """Hand the current segment to the engine; if an earlier segment has
        not been consumed yet (no engine in the loop), add to it."""
        s = self._state
        imp = self._burn_impulse(orbit_state)
        if imp is None:
            return
        if s.pending_impulse is None:
            s.pending_impulse = imp
        else:
            p = s.pending_impulse
            p["dv_eci_km_s"] = [a + b for a, b in zip(p["dv_eci_km_s"],
                                                      imp["dv_eci_km_s"])]
            p["dv_mag_m_s"] += imp["dv_mag_m_s"]
            p["utc_mid"] = imp["utc_mid"] or p["utc_mid"]

    def _complete_burn(self, orbit_state: Any) -> None:
        s = self._state
        self._close_segment(orbit_state)
        s.burn_dv_achieved_m_s = s.burn_dv_mag_m_s
        s.burn_count += 1
        s.state = ST_ARMED
        s.burn_status = 3
        s.burn_loaded = False
        self._emit(0x0804, "INFO",
                   f"PROP_BURN_COMPLETE: dv {s.burn_dv_achieved_m_s:.4f} m/s "
                   f"({s.burn_elapsed_s:.0f} s), commanded "
                   f"{s.burn_dv_cmd_m_s:.4f} m/s")

    def _abort(self, reason: int, text: str, orbit_state: Any = None) -> None:
        s = self._state
        if orbit_state is None:
            orbit_state = getattr(self, "_last_orbit_state", None)
        was_firing = s.state == ST_FIRING
        if s.state == ST_IGNITION:
            self._emit(0x0808, "MEDIUM", f"PROP_IGNITION_FAILED: {text}")
        if was_firing:
            # The iodine already expended still changed the orbit
            self._close_segment(orbit_state)
            s.burn_dv_achieved_m_s = s.burn_dv_mag_m_s
            s.burn_count += 1
        s.state = ST_SAFED
        s.burn_status = 4
        s.abort_reason = reason
        s.burn_loaded = False
        s.abort_count += 1
        self._emit(0x0805, "HIGH", f"PROP_BURN_ABORTED: {text} "
                                   f"(reason={reason})")
        # Two aborts => latched inhibit, ground-cleared only.
        if s.abort_count >= 2 and not s.inhibit_latched:
            s.inhibit_latched = True
            s.state = ST_INHIBIT
            self._emit(0x0810, "HIGH",
                       "PROP_INHIBIT_LATCHED: second abort — propulsion "
                       "inhibited until PROP_INHIBIT_CLR")

    def _threshold_events(self) -> None:
        s = self._state
        active = s.state in (ST_ARMED, ST_IGNITION, ST_FIRING)
        checks = [
            ("_prev_low_prop", s.m_prop_kg * 1e3 < 40.0, 0x080D, "MEDIUM",
             f"PROP_PROPELLANT_LOW: {s.m_prop_kg * 1e3:.1f} g iodine remaining"),
            ("_prev_depleted", s.m_prop_kg <= self._m_residual_kg + 1e-3,
             0x080E, "HIGH", "PROP_PROPELLANT_DEPLETED: usable iodine gone"),
            ("_prev_res_cold",
             active and s.tank_temp_c < float(self._ilk["reservoir_min_c"]),
             0x0806, "MEDIUM",
             f"PROP_RESERVOIR_COLD: {s.tank_temp_c:.1f} C"),
            ("_prev_res_hot", s.tank_temp_c > s.lim_res_max_c, 0x0807, "HIGH",
             f"PROP_RESERVOIR_HOT: {s.tank_temp_c:.1f} C"),
            ("_prev_leak", s.leak_rate_mg_s > 0.0, 0x080B, "HIGH",
             f"PROP_LEAK_DETECTED: {s.leak_rate_mg_s:.3f} mg/s iodine"),
        ]
        for attr, cond, eid, sev, text in checks:
            prev = getattr(s, attr)
            if cond and not prev:
                self._emit(eid, sev, text)
            setattr(s, attr, bool(cond))

    def power_draw_w(self, heater_on: bool = False) -> float:
        """PPU + reservoir-heater draw on the EPS prop line."""
        s = self._state
        if not s.line_on:
            return 0.0
        if s.state == ST_FIRING:
            draw = self._p_fire_w[s.thrust_mode]
        elif s.state == ST_IGNITION:
            draw = self._ignition_power_w
        else:
            draw = self._ppu_standby_w
        if heater_on:
            draw += self._reservoir_heater_w
        return draw

    def _publish(self, sp: dict[int, float]) -> None:
        s = self._state
        firing = s.state == ST_FIRING
        f_n = self._thrust_n()
        sp[0x0B00] = float(s.state)
        sp[0x0B02] = s.m_prop_kg * 1e3                       # g
        sp[0x0B03] = 100.0 * s.m_prop_kg / max(self._m_prop0_kg, 1e-9)
        sp[0x0B04] = s.tank_temp_c
        # 0x0B09 is the thrust the PPU will lock to (incl. any degradation),
        # published continuously so the S12 "low thrust" monitor is
        # meaningful outside a firing too.
        sp[0x0B09] = f_n * 1e3                               # mN
        sp[0x0B0A] = self._isp_eff_s()
        pend = s.pending_impulse["dv_mag_m_s"] if s.pending_impulse else 0.0
        sp[0x0B0B] = s.dv_accum_m_s + s.seg_dv_mag_m_s + pend
        sp[0x0B0C] = self.dv_remaining_m_s()
        sp[0x0B0D] = float(s.burn_status)
        sp[0x0B0E] = s.burn_dv_cmd_m_s
        sp[0x0B0F] = s.burn_dv_achieved_m_s
        sp[0x0B10] = s.burn_time_cmd_s
        sp[0x0B11] = s.burn_elapsed_s
        sp[0x0B12] = float(s.burn_count)
        sp[0x0B13] = s.total_on_time_s
        sp[0x0B14] = float(s.abort_reason)
        sp[0x0B15] = float(s.arm_inhibit_mask)
        sp[0x0B16] = s.idle_loss_mg_s + s.leak_rate_mg_s
        # Thrust misalignment torque (uN*m) — aocs_basic reads this into its
        # disturbance-torque path. Non-zero only while the beam is on.
        sp[0x0B17] = (f_n * self._thrust_offset_m * 1e6) if firing else 0.0
        sp[0x0B18] = self._sc_mass_kg()
        eng = getattr(self, "_engine", None)
        orbit = getattr(eng, "orbit", None) if eng else None
        sp[0x0B19] = float(getattr(orbit, "epoch_version", 0)) if orbit else 0.0
        try:
            sp[0x0B1A] = float(orbit.semi_major_axis_km()) if orbit else 0.0
        except Exception:
            sp[0x0B1A] = 0.0
        # Live power draw for EPS actuator-state billing: PPU state plus the
        # reservoir heater when the TCS thruster circuit (0x041B) is on.
        sp[0x0B1B] = self.power_draw_w(bool(sp.get(_P_HTR_RES, 0)))
        sp[0x0B1C] = s.vapour_kpa
        sp[0x0B1D] = float(s.neut_select)
        emitting = s.state in (ST_IGNITION, ST_FIRING)
        for idx, pid in ((0, 0x0B1E), (1, 0x0B1F)):
            if self._neut_failed(idx):
                sp[pid] = float(NEUT_FAILED)
            elif emitting and s.neut_select == idx:
                sp[pid] = float(NEUT_ON)
            else:
                sp[pid] = float(NEUT_OFF)
        noise = self.rng.gauss(0.0, 0.002)
        sp[0x0B20] = (self._beam_ma * s.perf_factor * (1.0 + noise)
                      if firing else 0.0)
        sp[0x0B21] = self._grid_v if firing else 0.0

    # ── Commands ─────────────────────────────────────────────────────

    def handle_command(self, cmd: dict[str, Any]) -> dict[str, Any]:
        s = self._state
        command = cmd.get("command", "")
        busy = s.state in (ST_FIRING, ST_IGNITION)

        if command == "set_burn":
            dv = float(cmd.get("dv_m_s", 0.0))
            if not (0.0 < dv <= self._max_burn_dv):
                return {"success": False, "error_code": 0x0B0C,
                        "message": f"dv {dv:.4f} m/s outside "
                                   f"(0, {self._max_burn_dv:g}] m/s"}
            if dv > self.dv_remaining_m_s():
                return {"success": False, "error_code": 0x0B0D,
                        "message": "dv exceeds remaining delta-V envelope"}
            if busy:
                return {"success": False, "error_code": 0x0B0E,
                        "message": "firing in progress"}
            s.burn_dv_cmd_m_s = dv
            s.burn_direction = int(cmd.get("direction", 0)) & 1
            s.burn_mode = int(cmd.get("mode", 1)) & 1
            s.burn_t_start_cuc = int(cmd.get("t_start_cuc", 0))
            s.burn_time_cmd_s = self.predict_burn_time_s(dv)
            s.burn_loaded = True
            s.burn_loaded_met_s = s.met_s
            return {"success": True,
                    "message": f"burn loaded: {dv:.4f} m/s "
                               f"{'retrograde' if s.burn_direction else 'prograde'}, "
                               f"predicted {s.burn_time_cmd_s:.0f} s firing "
                               f"+ {self._ignition_time_s:.0f} s ignition"}

        if command == "arm":
            code = int(cmd.get("arm_code", 0))
            if code != self._arm_code:
                return {"success": False, "error_code": 0x0B0F,
                        "message": "bad arm code"}
            if s.state == ST_INHIBIT or s.inhibit_latched or s.ground_inhibit:
                c, m = _INTERLOCK_CODES[INH_LATCHED]
                return {"success": False, "error_code": c, "message": m}
            if s.state != ST_SAFED:
                return {"success": False, "error_code": 0x0B10,
                        "message": f"arm refused in state {s.state}"}
            mask = self._interlock_mask(require_burn=True)
            s.arm_inhibit_mask = mask
            if mask:
                for bit in sorted(_INTERLOCK_CODES):
                    if mask & bit:
                        c, m = _INTERLOCK_CODES[bit]
                        self._emit(0x0802, "MEDIUM",
                                   f"PROP_ARM_REJECTED: {m} "
                                   f"(mask=0x{mask:03X})")
                        return {"success": False, "error_code": c,
                                "message": f"{m} (inhibit mask 0x{mask:03X})"}
            s.state = ST_ARMED
            s.burn_status = 1
            s.abort_reason = AB_NONE
            self._emit(0x0800, "MEDIUM",
                       f"PROP_ARMED: {s.burn_dv_cmd_m_s:.4f} m/s "
                       f"{'retrograde' if s.burn_direction else 'prograde'}")
            return {"success": True, "message": "armed"}

        if command == "disarm":
            if busy:
                self._abort(AB_GROUND, "disarm during firing")
            elif s.state == ST_ARMED:
                s.state = ST_SAFED
                # Keep "complete" for the operator's record after an arc;
                # an armed-but-unfired system goes back to idle.
                if s.burn_status != 3:
                    s.burn_status = 0
                self._emit(0x0801, "INFO", "PROP_DISARMED")
            return {"success": True}

        if command == "execute":
            if s.state != ST_ARMED:
                return {"success": False, "error_code": 0x0B11,
                        "message": "PROP_EXECUTE refused: not ARMED "
                                   "(PROP_SET_BURN + PROP_ARM first)"}
            s.state = ST_IGNITION
            s.burn_status = 2
            s.ignition_elapsed_s = 0.0
            s.burn_elapsed_s = 0.0
            s.burn_dv_at_m_s = 0.0
            s.burn_dv_lat_m_s = 0.0
            s.burn_dv_mag_m_s = 0.0
            s.seg_dv_eci = [0.0, 0.0, 0.0]
            s.seg_dv_mag_m_s = 0.0
            s.seg_t_s = 0.0
            s.start_count += 1
            eng = getattr(self, "_engine", None)
            utc = getattr(getattr(eng, "orbit", None), "utc", None) if eng else None
            s.burn_start_utc = utc.isoformat() if utc else ""
            self._emit(0x0803, "MEDIUM",
                       f"PROP_BURN_START: ignition, then "
                       f"{s.burn_dv_cmd_m_s:.4f} m/s, predicted "
                       f"{s.burn_time_cmd_s:.0f} s")
            return {"success": True}

        if command == "abort":
            if busy:
                self._abort(AB_GROUND, "ground abort")
            elif s.state == ST_ARMED:
                s.state = ST_SAFED
                s.burn_status = 4
                s.abort_reason = AB_GROUND
                s.burn_loaded = False
                self._emit(0x0805, "HIGH", "PROP_BURN_ABORTED: ground abort "
                                           "while armed (reason=6)")
            return {"success": True}

        if command == "neut_select":
            idx = int(cmd.get("branch", 0))
            if idx not in (0, 1):
                return {"success": False, "error_code": 0x0B12,
                        "message": "neutraliser must be 0 (A) or 1 (B)"}
            if busy:
                return {"success": False, "error_code": 0x0B0E,
                        "message": "firing in progress"}
            if self._neut_failed(idx):
                self._emit(0x080A, "HIGH",
                           f"PROP_NEUTRALISER_FAULT: {'AB'[idx]} failed, "
                           "selection refused")
                return {"success": False, "error_code": 0x0B12,
                        "message": f"neutraliser {'AB'[idx]} failed"}
            s.neut_select = idx
            return {"success": True,
                    "message": f"neutraliser {'AB'[idx]} selected"}

        if command == "set_thrust_mode":
            mode = int(cmd.get("mode", 0))
            if mode not in (MODE_N1, MODE_LOW):
                return {"success": False, "error_code": 0x0B14,
                        "message": "thrust mode must be 0 (N1) or 1 (LOW)"}
            if busy:
                return {"success": False, "error_code": 0x0B0E,
                        "message": "firing in progress"}
            s.thrust_mode = mode
            if s.burn_loaded:
                s.burn_time_cmd_s = self.predict_burn_time_s(s.burn_dv_cmd_m_s)
            return {"success": True,
                    "message": f"thrust mode {'N1' if mode == 0 else 'LOW'}: "
                               f"{self._f_n[mode] * 1e3:.2f} mN at "
                               f"{self._p_fire_w[mode]:.0f} W"}

        if command == "set_limits":
            s.lim_att_err_max_deg = float(cmd.get("att_err_max_deg",
                                                  s.lim_att_err_max_deg))
            s.lim_res_min_c = float(cmd.get("reservoir_min_c", s.lim_res_min_c))
            s.lim_res_max_c = float(cmd.get("reservoir_max_c", s.lim_res_max_c))
            s.lim_t_burn_max_s = float(cmd.get("t_burn_max_s",
                                               s.lim_t_burn_max_s))
            return {"success": True}

        if command == "inhibit_set":
            on = bool(cmd.get("on", True))
            s.ground_inhibit = on
            if on and busy:
                self._abort(AB_GROUND, "ground inhibit set during firing")
            elif on and s.state == ST_ARMED:
                s.state = ST_SAFED
                s.burn_status = 0
            return {"success": True}

        if command == "inhibit_clr":
            key = int(cmd.get("key", 0))
            if key != self._arm_code:
                return {"success": False, "error_code": 0x0B13,
                        "message": "bad inhibit-clear key"}
            s.ground_inhibit = False
            s.inhibit_latched = False
            s.abort_count = 0
            if s.state == ST_INHIBIT:
                s.state = ST_SAFED
                s.burn_status = 0
            return {"success": True, "message": "inhibit cleared"}

        if command == "get_status":
            return {"success": True, "status": {
                "state": s.state,
                "reservoir_c": round(s.tank_temp_c, 1),
                "vapour_kpa": round(s.vapour_kpa, 3),
                "iodine_g": round(s.m_prop_kg * 1e3, 2),
                "neutraliser": "AB"[s.neut_select],
                "thrust_mode": "N1" if s.thrust_mode == MODE_N1 else "LOW",
                "dv_accum_m_s": round(s.dv_accum_m_s, 4),
                "dv_remaining_m_s": round(self.dv_remaining_m_s(), 2),
                "arm_inhibit_mask": s.arm_inhibit_mask,
                "abort_reason": s.abort_reason,
            }}

        return {"success": False, "message": f"Unknown: {command}"}

    # ── Engine coupling ──────────────────────────────────────────────

    def consume_pending_impulse(self) -> dict | None:
        """Pop the next arc segment for the engine to apply to the orbit."""
        s = self._state
        imp = s.pending_impulse
        if imp is not None:
            s.pending_impulse = None
            s.dv_accum_m_s += imp.get("dv_mag_m_s", 0.0)
        return imp

    # ─── Failure injection ───────────────────────────────────────────
    # Declarative parameter specs — single source for the instructor form,
    # FailureManager validation and the scenario content gate.
    FAILURE_SPECS = {
        "leak": FailureSpec(
            name="leak", label="Iodine loss",
            effect="Continuous iodine loss outside firing (degraded reservoir "
                   "seal): iodine mass (0x0B02) falls and the loss rate "
                   "(0x0B16) stays above the hot-reservoir figure.",
            magnitude=None,
            params=(number("rate_mg_s", "Loss rate", unit="mg/s", lo=0.0,
                           hi=10.0, default=0.2, step=0.01),),
        ),
        "neutraliser_failed": FailureSpec(
            name="neutraliser_failed", label="Neutraliser failed",
            effect="Selected filament neutraliser opens: it reads FAILED "
                   "(0x0B1E/0x0B1F), a firing aborts (reason 8) and arming "
                   "is refused until PROP_NEUT_SELECT picks the other one. "
                   "Emits PROP_NEUTRALISER_FAULT (0x080A).",
            magnitude=None,
            params=(
                enum("branch", "Neutraliser", [0, 1],
                     labels=["Neutraliser A", "Neutraliser B"], default=0),
            ),
        ),
        "thrust_degraded": FailureSpec(
            name="thrust_degraded", label="Thruster underperformance",
            effect="Scales delivered thrust at unchanged iodine flow (grid "
                   "erosion, low mass utilisation): the arc under-delivers "
                   "dv and the Isp estimate (0x0B0A) drops. Emits "
                   "PROP_UNDERPERFORMANCE (0x080C).",
            magnitude=ParamSpec(
                name="magnitude", type=T_FLOAT, label="Performance factor",
                unit="fraction of nominal thrust", min=0.0, max=1.0,
                default=0.6, step=0.01,
                description="1.0 = nominal, 0.0 = no thrust at all."),
        ),
        "grid_short": FailureSpec(
            name="grid_short", label="Grid short",
            effect="A flake bridges the screen and accelerator grids: the "
                   "high voltage trips at beam start or during firing "
                   "(abort reason 8, PROP_GRID_SHORT 0x0809) until the "
                   "short is cleared.",
            magnitude=None,
        ),
    }

    def inject_failure(self, failure: str, magnitude: float = 1.0, **kw) -> None:
        s = self._state
        if failure == "leak":
            s.leak_rate_mg_s = float(kw.get("rate_mg_s", magnitude * 0.2))
        elif failure == "neutraliser_failed":
            idx = int(kw.get("branch", 0))
            if idx == 0:
                s.neut_a_failed = True
            else:
                s.neut_b_failed = True
            self._emit(0x080A, "HIGH",
                       f"PROP_NEUTRALISER_FAULT: {'AB'[idx]} open circuit")
        elif failure == "thrust_degraded":
            s.perf_factor = max(min(float(magnitude), 1.0), 0.0)
            self._emit(0x080C, "MEDIUM",
                       f"PROP_UNDERPERFORMANCE: thrust factor "
                       f"{s.perf_factor:.2f}")
        elif failure == "grid_short":
            s.grid_short = True

    def clear_failure(self, failure: str, **kw) -> None:
        s = self._state
        if failure == "leak":
            s.leak_rate_mg_s = 0.0
        elif failure == "neutraliser_failed":
            idx = int(kw.get("branch", 0))
            if idx == 0:
                s.neut_a_failed = False
            else:
                s.neut_b_failed = False
        elif failure == "thrust_degraded":
            s.perf_factor = 1.0
        elif failure == "grid_short":
            s.grid_short = False

    # ── Telemetry / state ────────────────────────────────────────────

    def get_telemetry(self) -> dict[int, float]:
        s = self._state
        return {0x0B00: float(s.state), 0x0B02: s.m_prop_kg * 1e3,
                0x0B04: s.tank_temp_c}

    def get_state(self) -> dict[str, Any]:
        import dataclasses
        from smo_common.state import rng_state_to_json
        d = dataclasses.asdict(self._state)
        d["_rng_state"] = rng_state_to_json(self.rng.getstate())
        return d

    def set_state(self, state: dict[str, Any]) -> None:
        from smo_common.state import restore_dataclass_state, restore_rng
        restore_rng(self.rng, state.get("_rng_state"))
        restore_dataclass_state(self._state, state, skip=("_rng_state",))

    # ── Internals ────────────────────────────────────────────────────

    # Defaults for cross-subsystem caches before the first tick
    _aocs_mode: int = -1
    _bat_soc: float = 100.0
    _sc_phase: int = 6

    def _emit(self, event_id: int, severity: str, description: str) -> None:
        eng = getattr(self, "_engine", None)
        if not eng:
            return
        try:
            eng._model_event_queue.put_nowait({
                "event_id": event_id, "severity": severity,
                "subsystem": "prop", "description": description,
            })
        except Exception:
            pass
