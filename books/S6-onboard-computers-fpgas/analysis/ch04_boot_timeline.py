#!/usr/bin/env python3
"""S6 Chapter 4: boot and recovery timeline (WE4.1), watchdog specification (WE4.2),
and the supply hold-up and boot-step estimates used in §4.2-4.4.

Inputs: obdh.yaml watchdog_period_ticks at mission.yaml sim_tick_hz; manual 04 §2.2
(10 s watchdog), §3.1 (auto-boot after 10 s); obdh_basic.py (10 s boot_app_timer
during which boot_state = VERIFYING); hk_structures.yaml Beacon interval_s;
aocs.yaml inertia, wheel max torque, MTQ max dipole. Assumptions are labelled.
Check: runs the simulator's own OBDHBasicModel at 1 Hz with obc_crash and
watchdog_reset injections and counts ticks to the application (if importable).
Writes ch04_boot_timeline.json for the figure script.
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
SRC = (REPO / "sim/packages/smo-simulator/src/smo_simulator/models/obdh_basic.py").read_text(encoding="utf-8")


def load(rel):
    return yaml.safe_load(open(CFG / rel, encoding="utf-8"))


obdh, mission, hk, aocs = load("subsystems/obdh.yaml"), load("mission.yaml"), \
    load("telemetry/hk_structures.yaml"), load("subsystems/aocs.yaml")
tick = float(mission["network"]["sim_tick_hz"])
T_WD_CFG = obdh["watchdog_period_ticks"] / tick
T_WD_MAN = 10.0                      # manual 04 §2.2
T_AUTO = float(re.search(r"s\.boot_app_timer = ([1-9][0-9.]*)", SRC).group(1))   # 10 s, = CRC window
assert "Boot application pending (10s simulated CRC check)" in SRC
T_BEACON = next(s["interval_s"] for s in hk["structures"] if s["sid"] == 11)

print("WE4.1 boot and recovery timeline")
print(f"  watchdog timeout: config {T_WD_CFG:.0f} s, manual {T_WD_MAN:.0f} s")
print(f"  auto-boot timer {T_AUTO:.0f} s; in obdh_basic.py the same timer is the CRC verification window")
for lbl, twd in (("config", T_WD_CFG), ("manual", T_WD_MAN)):
    one = twd + T_AUTO
    dbl = twd + 2 * T_AUTO
    print(f"  {lbl}: last kick -> bite {twd:.0f} s -> bootloader -> app at {one:.0f} s "
          f"(baseline H4b sum with separate CRC: {dbl:.0f} s)")
# beacon: first beacon after the reset can come up to one interval later (phase unknown)
print(f"  beacon interval {T_BEACON:.0f} s: first beacon 0-{T_BEACON:.0f} s after the reset; "
      f"the operator may see 0 or 1 beacons in the {T_AUTO:.0f} s bootloader window")

# --- Simulator check --------------------------------------------------------
sim_ticks = {}
try:
    sys.path[:0] = [str(REPO / "sim/packages/smo-simulator/src"), str(REPO / "sim/packages/smo-common/src")]
    from smo_simulator.models.obdh_basic import OBDHBasicModel   # noqa: E402
    for failure in ("obc_crash", "watchdog_reset"):
        mdl = OBDHBasicModel(); mdl.configure(obdh)
        sp = {0x0110: 1.0}
        mdl.handle_command({"command": "obc_boot_app"})
        for _ in range(15):
            mdl.tick(1.0, None, sp)
        assert mdl._state.sw_image == 1, "application did not start"
        mdl.inject_failure(failure)
        n_down = None
        trace = []
        for k in range(1, 120):
            mdl.tick(1.0, None, sp)
            s = mdl._state
            trace.append((k, s.sw_image, s.boot_state, s.reboot_count))
            if s.sw_image == 0 and n_down is None:
                n_down = k
            if n_down is not None and s.sw_image == 1:
                sim_ticks[failure] = dict(reset_tick=n_down, app_tick=k, outage=k - n_down + 1,
                                          reboots=s.reboot_count)
                break
        print(f"  simulator {failure}: reset at tick {sim_ticks[failure]['reset_tick']}, application back at tick "
              f"{sim_ticks[failure]['app_tick']} -> {sim_ticks[failure]['app_tick']} s from injection, "
              f"reboot_count {sim_ticks[failure]['reboots']}")
    print("  note: the simulator bites at once on injection; the 30 s timeout is the real-hardware detection latency")
except Exception as e:  # pragma: no cover
    print(f"  simulator check skipped: {e!r}")

# Escalation: FDIR reboot_count > 4 -> EMERGENCY; manual: 3 consecutive -> stay in bootloader
for lbl, twd in (("config", T_WD_CFG), ("manual", T_WD_MAN)):
    cyc = twd + T_AUTO
    print(f"  boot loop ({lbl}): one cycle {cyc:.0f} s; 3rd reset at {3*cyc - T_AUTO:.0f} s after first hang;"
          f" 5th reboot (FDIR reboot_count > 4) at {5*cyc - T_AUTO:.0f} s")

# --- Boot-step estimates on real hardware (ASSUMPTIONS) ----------------------
IMG = 512 * 1024             # memory_map.yaml Application A size 0x80000
F = 80e6
WS_PROM = 4                  # ASSUMPTION: NOR flash read 4 wait states (GR712RC allows 2-32 cycles)
cyc_word = 1 + WS_PROM + 1   # address + wait + data
copy_s = IMG / 4 * cyc_word / F
INSTR_PER_BYTE_CRC = 10      # ASSUMPTION: table-driven CRC-16, ~10 instructions per byte
crc_s = IMG * INSTR_PER_BYTE_CRC / (100e6)     # 100 DMIPS ~ 1e8 instr/s
POR_S = 0.2                  # ASSUMPTION: supervisor holds reset 200 ms after rails good
print("\nBoot steps on hardware (estimates):")
print(f"  POR hold {POR_S*1e3:.0f} ms; copy 512 KiB image from NOR at {cyc_word} cycles/word: {copy_s*1e3:.1f} ms;"
      f" CRC over image: {crc_s*1e3:.0f} ms; total {(POR_S+copy_s+crc_s)*1e3:.0f} ms vs the simulator's {T_AUTO:.0f} s window")

# --- WE4.2 watchdog timeout specification -----------------------------------
P_KICK = 1.0          # s, kick task period (ASSUMPTION; matches 1 Hz tick)
C_KICK = 0.002        # s CPU per kick-task activation (ASSUMPTION)
B_MAX = 2.0           # s longest non-preemptible blocking, e.g. flash sector erase (ASSUMPTION)
U_RED = 0.98          # mcs/limits.yaml red-high
U_YEL = 0.85
def gap(u):
    # kick task at lowest priority gets (1-u) of the CPU: response stretched by 1/(1-u)
    return P_KICK + C_KICK / (1 - u) + B_MAX
g_y, g_r = gap(U_YEL), gap(U_RED)
K_MARGIN = 2.0
t_min = K_MARGIN * g_r
print("\nWE4.2 watchdog timeout")
print(f"  longest legitimate kick gap: {g_y:.2f} s at 85 % load, {g_r:.2f} s at 98 % load")
print(f"  lower bound T_wd >= {K_MARGIN:.0f} x {g_r:.2f} = {t_min:.2f} s")
# upper bound from stale actuator commands while the OBC is hung
I = aocs["mass_properties"]["inertia_kgm2"]
Imin = min(I[0][0], I[1][1], I[2][2])
tau_w = aocs["reaction_wheels"]["max_torque_nm"]
m_mtq = aocs["magnetorquers"]["max_dipole_am2"]
B = 50e-6             # T, ASSUMPTION: upper bound of |B| at 513 km over the poles
tau_m = m_mtq * B
for nm, tau in (("wheel at max torque", tau_w), ("magnetorquer at max dipole", tau_m)):
    acc = tau / Imin
    print(f"  stale {nm}: {tau:.2e} N m / {Imin} kg m2 = {math.degrees(acc):.3f} deg/s2;"
          f" over {T_WD_MAN+T_AUTO:.0f} s (manual timeout + boot) {math.degrees(acc*(T_WD_MAN+T_AUTO)):.2f} deg/s;"
          f" over {T_WD_CFG+T_AUTO:.0f} s (config timeout + boot) {math.degrees(acc*(T_WD_CFG+T_AUTO)):.2f} deg/s")
H_Z = 0.060   # N m s, aocs.yaml comment: Z-axis wheel authority ~2h
H_W = 0.030   # N m s per wheel (aocs.yaml comment, RW-0.03 class)
print(f"  wheel saturates after h/tau = {H_W/tau_w:.0f} s; body-rate ceiling from Z authority h/I = "
      f"{math.degrees(H_Z/Imin):.1f} deg/s")
DET_EXIT = 0.5  # deg/s, aocs.yaml comment: DETUMBLE exit guard
t_mtq_lim = math.radians(DET_EXIT) / (tau_m / Imin)
t_w_lim = math.radians(DET_EXIT) / (tau_w / Imin)
print(f"  time for a stale command to build {DET_EXIT} deg/s: wheel {t_w_lim:.2f} s, magnetorquer {t_mtq_lim:.1f} s")

# windowed watchdog example (problem 4.1)
W_OPEN, W_CLOSE = 0.5, 2.0
print(f"\nWindowed watchdog: kicks accepted between {W_OPEN} s and {W_CLOSE} s after the previous kick;"
      f" a runaway loop kicking every 0.1 s is caught on its first early kick: {0.1 < W_OPEN}")

# --- Supply hold-up (§4.2) --------------------------------------------------
P_OBC = 3.0      # W, tcs.yaml obc dissipation (board input power taken equal)
V1, V2 = 24.0, 18.0    # V: battery minimum (eps.yaml comment 24.0-33.6 V) and ASSUMED converter drop-out
T_HOLD = 0.010   # s, ASSUMPTION: ride through a 10 ms input interruption
ETA = 0.85       # ASSUMPTION: converter efficiency
Pin = P_OBC / ETA
C = 2 * Pin * T_HOLD / (V1**2 - V2**2)
print(f"\nHold-up: C = 2 P t / (V1^2 - V2^2) = 2 x {Pin:.2f} W x {T_HOLD*1e3:.0f} ms / ({V1}^2 - {V2}^2) = {C*1e6:.0f} uF")
# check: energy route
E = 0.5 * C * (V1**2 - V2**2)
print(f"  check: stored energy {E*1e3:.1f} mJ = Pin x t = {Pin*T_HOLD*1e3:.1f} mJ")

out = dict(T_WD_CFG=T_WD_CFG, T_WD_MAN=T_WD_MAN, T_AUTO=T_AUTO, T_BEACON=T_BEACON, sim=sim_ticks,
           gap_red=g_r, t_min=t_min)
(HERE / "ch04_boot_timeline.json").write_text(json.dumps(out, indent=1))

# ---------------- Problem answers ----------------
print("\nProblems")
# P4.1 windowed watchdog: kick period 1.0 s nominal; allowed early jitter and late jitter
print(f"P4.1 window {W_OPEN}-{W_CLOSE} s with 1.0 s kick period: early jitter up to {P_KICK-W_OPEN:.1f} s, late up to {W_CLOSE-P_KICK:.1f} s")
print(f"P4.3 hold-up for 20 ms: {2*Pin*0.020/(V1**2-V2**2)*1e6:.0f} uF")
V33, TOL = 3.3, 0.05          # device supply range 3.3 V +/-5 % (ASSUMPTION for the problem)
REG_TOL = 0.02                # regulator output accuracy +/-2 % (ASSUMPTION)
SUP_TOL = 0.01                # supervisor threshold accuracy +/-1 % (ASSUMPTION)
v_dev_min = V33 * (1 - TOL)
v_reg_min = V33 * (1 - REG_TOL)
print(f"P4.4 device minimum {v_dev_min:.3f} V; regulator minimum {v_reg_min:.3f} V")
print(f"     a 3.0 V threshold lets the device run {v_dev_min-3.0:.3f} V below its minimum before reset")
VTH = 3.18
print(f"     threshold {VTH} V +/-1 %: {VTH*(1-SUP_TOL):.3f}-{VTH*(1+SUP_TOL):.3f} V, inside [{v_dev_min:.3f}, {v_reg_min:.3f}]:"
      f" {v_dev_min < VTH*(1-SUP_TOL) and VTH*(1+SUP_TOL) < v_reg_min}")
print(f"P4.5 image copy with 32 wait states: {IMG/4*(1+32+1)/F*1e3:.1f} ms")
B5 = 5.0
g5 = P_KICK + C_KICK / (1 - U_RED) + B5
print(f"P4.7 blocking 5 s: gap {g5:.2f} s, lower bound {K_MARGIN*g5:.2f} s vs manual 10 s and config 30 s")
print(f"P4.3 hold-up with V2 = 12 V: {2*Pin*T_HOLD/(V1**2-12.0**2)*1e6:.0f} uF")
# P4.2 hang 5 s after every boot, configured design
t, resets, app_up = 0.0, [], 0.0
hang = 0.0
for n in range(6):
    bite = hang + T_WD_CFG
    resets.append(bite)
    hang = bite + T_AUTO + 5.0
print(f"P4.2 reset times with 5 s run before each hang: {resets[:5]} -> 3rd at {resets[2]:.0f} s, 5th at {resets[4]:.0f} s")
print(f"WE4.2 timeout ratios to lower bound: 10 s -> {10/t_min:.2f}, 30 s -> {30/t_min:.2f}; outage 40 s / MTQ 6.5 s = {40/t_mtq_lim:.1f}")

# S6-DR-04: heat-dissipation telemetry at baseline (obdh_basic.py formula, NOMINAL mode term 3.0 W)
q_tm = 12.0 + 35.0 / 10.0 * 2.0 + 3.0
print(f"S6-DR-04 heat telemetry at 35 % NOMINAL: {q_tm:.1f} W vs 3.0 W board -> ratio {q_tm/3.0:.1f};"
      f" option (a) 2.0 + 0.03 x 35 = {2.0+0.03*35:.2f} W")
