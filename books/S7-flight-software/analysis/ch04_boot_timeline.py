#!/usr/bin/env python3
"""S7 Chapter 4 -- EOSAT-1 boot timeline (worked example 4.2) and the
boot-behaviour comparison behind design-review finding S7-DR-04.

Analytic timeline per branch from:
  simulation.yaml phases.separation_timer_s (1800 s)
  obdh.yaml watchdog_period_ticks (30) at mission.yaml sim_tick_hz (1.0)
  obdh_basic.py boot_app_timer = 10.0 s (CRC verification window; manual 3.1 "after 10 s")
  manual/04_obdh.md 3.4 three-consecutive-reset rule
  O1 NUMBER_LOG: maximum gap between contacts 79.3 min
  ch03_rta.json worst kick interval (1.13 s)
Independent check: the simulator itself (sim/packages) is run for the boot,
the watchdog reset with the integrated engine, and the OBDH model alone.
Writes ch04_boot_timeline.json.
"""
from __future__ import annotations
import json, os, sys, io, contextlib, logging
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
simcfg = yaml.safe_load(open(CFG / "simulation.yaml"))
obdh = yaml.safe_load(open(CFG / "subsystems/obdh.yaml"))
mission = yaml.safe_load(open(CFG / "mission.yaml"))
rta = json.load(open(HERE / "ch03_rta.json"))

SEP = simcfg["phases"]["separation_timer_s"]
WD = obdh["watchdog_period_ticks"] / mission["network"]["sim_tick_hz"]
WD_MANUAL = 10.0
CRC = 10.0
GAP_MAX_S = 79.3 * 60
KICK = rta["WE3_2"]["kick_interval_max_ms"] / 1000

out = {"inputs": {"separation_timer_s": SEP, "watchdog_s": WD, "watchdog_manual_s": WD_MANUAL,
                  "crc_window_s": CRC, "max_contact_gap_s": GAP_MAX_S, "worst_kick_interval_s": KICK}}
out["B1_first_boot_s"] = {"to_bootloader": SEP, "to_app_after_command": CRC,
                          "note": "application starts CRC s after OBC_BOOT_APP at first contact"}
out["B2_commanded_reboot_manual_s"] = CRC
out["B2_integrated_sim_worst_s"] = round(GAP_MAX_S + CRC, 1)

def wd_chain(wd):
    """Persistent fault that hangs the application at start-up (and once,
    mid-cycle, with the worst kick interval before the first reset)."""
    t = KICK + wd            # first hang mid-run: last kick up to KICK before the hang
    resets = [t]
    for _ in range(2):
        t += CRC + wd        # boot, hang immediately, watchdog expires
        resets.append(t)
    return [round(x, 2) for x in resets]
out["B3_wd_resets_config_s"] = wd_chain(WD)
out["B3_wd_resets_manual_s"] = wd_chain(WD_MANUAL)
out["B3_lockout_config_s"] = out["B3_wd_resets_config_s"][-1]
out["B3_lockout_manual_s"] = out["B3_wd_resets_manual_s"][-1]
out["B3_single_reset_recovery_s"] = round(KICK + WD + CRC, 2)
out["B3_model_cycle_s"] = WD + CRC
out["B3_model_resets_per_orbit"] = round(94.49 * 60 / (WD + CRC), 1)
def chain_generic(wd, crc):
    t = KICK + wd; r = [t]
    for _ in range(2):
        t += crc + wd; r.append(t)
    return [round(x, 2) for x in r]
out["P4_7_resets_s"] = chain_generic(20.0, 5.0)
out["P4_7_single_reset_s"] = round(KICK + 20.0 + 5.0, 2)
out["B4_crc_fail_s"] = {"detected": CRC, "with_E7_fallback_app_at": 2 * CRC}

# ------------------------------------------------------------- simulator check
check = {}
try:
    for p in (REPO / "sim" / "packages").glob("*/src"):
        sys.path.insert(0, str(p))
    logging.disable(logging.CRITICAL)
    os.chdir(REPO / "sim")
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        from smo_simulator.engine import SimulationEngine
        eng = SimulationEngine("configs/eosat1"); o = eng.subsystems["obdh"]; s = o._state
        o.handle_command({"command": "obc_boot_app"})
        t = 0
        while s.sw_image == 0 and t < 60:
            eng._tick_once(1.0); t += 1
        check["engine_boot_app_s"] = t
        o.inject_failure("watchdog_reset")
        eng._tick_once(1.0)
        check["engine_reboot_count_after_wd"] = s.reboot_count
        n_app = 0
        for _ in range(200):
            eng._tick_once(1.0); n_app += s.sw_image
        check["engine_seconds_in_app_next_200s"] = n_app
        # model alone: tick the OBDH model directly, outside the engine's phase logic
        o2 = SimulationEngine("configs/eosat1").subsystems["obdh"]; s2 = o2._state
        o2.handle_command({"command": "obc_boot_app"})
        for _ in range(11): o2.tick(1.0, None, {})
        times = []; k = 0
        for k in range(300):
            if s2.sw_image == 1 and s2.mode == 0 and s2.watchdog_timer == 0:
                o2.inject_failure("watchdog_reset")
            prev = s2.reboot_count
            o2.tick(1.0, None, {})
            if s2.reboot_count != prev: times.append(k)
        check["model_reset_times_s"] = times[:6]
        check["model_reset_count_300s"] = len(times)
        check["model_has_lockout"] = len(times) <= 3
    check["ok"] = True
except Exception as e:  # report, do not hide
    check = {"ok": False, "error": repr(e)}
out["simulator_check"] = check
(HERE / "ch04_boot_timeline.json").write_text(json.dumps(out, indent=1))
for k, v in out.items(): print(k, v)
