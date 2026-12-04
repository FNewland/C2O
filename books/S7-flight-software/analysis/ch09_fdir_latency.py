#!/usr/bin/env python3
"""S7 Ch. 9 -- FDIR latency, false-alarm rate, watchdog recovery timeline and an
S19 rule-table census (WE9.1, WE9.2, WE9.3; Fig. 9.2, 9.3).

Inputs (read from the configs):
  mission.yaml                network.sim_tick_hz (on-board cycle, 1 Hz)
  monitoring/s12_definitions.yaml  bus-voltage ALARM monitor (low 27.7 V), repetition
  subsystems/fdir.yaml        legacy threshold rule bus_voltage < 27.7 -> safe_mode_eps
  obcp/02_safe_mode_entry.yaml step delays
  subsystems/obdh.yaml        watchdog_period_ticks
  monitoring/s19_rules.yaml   the 30 event-action rules and their comments
Model facts read from the simulator source (cited in the text): boot loader auto-boot
after 10 s (obdh_basic.py _reboot), OBCP step timing (obcp.py tick), FPGA watchdog 60 s
(extension E-5).

Method:
  Detection latency of an S12 check with repetition count R sampled every T: the
  first violating sample comes 0..T after the crossing, then R-1 more are needed, so
  latency lies in ((R-1)T, RT].
  False alarms: independent per-sample exceedance probability p; a trigger needs R
  consecutive exceedances, so triggers start at rate (1-p) p^R per sample (run starts).
  Independent check: Monte-Carlo Bernoulli sequence.
  Watchdog: closed form N*T_wd + (N-1)*T_ab and a 1 s discrete-time trace of the
  same state machine.
"""
from __future__ import annotations

import json
import random
import re
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"


def load(rel):
    return yaml.safe_load((CFG / rel).read_text(encoding="utf-8"))


out = {}


def rec(k, v, unit, note=""):
    out[k] = {"value": v, "unit": unit, "note": note}


mission = load("mission.yaml")
tick_hz = mission["network"]["sim_tick_hz"]
T = 1.0 / tick_hz
s12 = load("monitoring/s12_definitions.yaml")
defs = s12[next(iter(s12))] if isinstance(s12, dict) else s12
bus_alarm = next(d for d in defs if d.get("param_id") == 0x0105 and d.get("severity") == "ALARM")
R_bus = int(bus_alarm.get("repetition", 1))
obcp2 = load("obcp/02_safe_mode_entry.yaml")["procedure"]["steps"]
delays = [float(s["delay_s"]) for s in obcp2]
obdh = load("subsystems/obdh.yaml")
T_wd = obdh["watchdog_period_ticks"] * T
T_ab = 10.0          # obdh_basic.py: boot_app_timer = 10.0 after a reboot
T_fpga = 60.0        # E-5 [ASSUMPTION]

rec("tick", T, "s", "mission.yaml sim_tick_hz")
rec("bus_alarm_low", bus_alarm["low_limit"], "V", "S12 ALARM low limit")
rec("bus_alarm_R", R_bus, "samples", "repetition (default 1)")
rec("obcp2_delays", delays, "s", "step delays")
rec("obcp2_span", sum(delays), "s", "first to last step")

# ------------------------------------------------ WE9.1 latency
det_min, det_max = (R_bus - 1) * T, R_bus * T
# legacy fdir.yaml rule evaluated in the same tick as the S12 check -> EPS SAFE
eps_safe_max = det_max
# if OBCP 2 is started by a TC in the detection tick, its first step runs in the
# next OBCP tick (obcp.py decrements wait_remaining before executing): +T, then
# the step delays.
obcp_first = T
aocs_safe_max = det_max + obcp_first + sum(delays)
rec("det_latency_min", det_min, "s", "(R-1)T")
rec("det_latency_max", det_max, "s", "RT")
rec("eps_safe_latency_max", eps_safe_max, "s", "legacy rule acts in the detection tick")
rec("obcp2_to_coarse_sun_max", aocs_safe_max, "s", "detection + 1 tick + sum(delays)")
# with the ground in the loop instead (no on-board activation of OBCP 2): next pass
cont = json.loads((HERE / "ch10_contacts.json").read_text())
rec("ground_loop_worst_min", round(cont["routine"]["stats"]["gap_max_min"], 1), "min",
    "worst wait for the next contact, routine network (merged gaps)")
rec("ground_loop_worst_leop_min", round(cont["leop"]["stats"]["gap_max_min"], 1), "min",
    "LEOP network")

# Discrete check of the latency bounds: crossing at uniform phase, 1 s samples
random.seed(7)
lat = []
for _ in range(20000):
    phase = random.random() * T              # crossing time after the previous sample
    first_sample = T - phase                 # time to the first violating sample
    lat.append(first_sample + (R_bus - 1) * T)
rec("det_latency_mc_mean", round(sum(lat) / len(lat), 3), "s", "uniform phase; closed form (R-1/2)T")
rec("det_latency_mc_max", round(max(lat), 3), "s", "")

# ------------------------------------------------ false alarms vs R
DAYS = 1.0
samples_per_day = 86400 * tick_hz
p = 0.02
fa = {}
for R in range(1, 8):
    rate = samples_per_day * (1 - p) * p ** R
    fa[R] = rate
    rec(f"fa_per_day_R{R}", float(f"{rate:.3g}"), "1/day", f"p = {p}")
# R needed for < 1 false alarm per year
R_year = next(R for R in range(1, 20) if samples_per_day * 365.25 * (1 - p) * p ** R < 1)
rec("R_for_lt1_per_year", R_year, "samples", f"p = {p}")
rec("latency_at_R_year", R_year * T, "s", "worst detection latency at that R")
# Monte-Carlo check for R = 3 (rate measurable): 1e8 Bernoulli samples
import numpy as np
rng = np.random.default_rng(11)
n = 100_000_000
Rm = 3
trig = 0
for _ in range(10):
    x = rng.random(n // 10) < p
    # a trigger is a sample that completes a run of exactly Rm consecutive exceedances
    w = x[2:] & x[1:-1] & x[:-2]
    start = w & ~np.concatenate(([False], w[:-1]))
    trig += int(start.sum())
rec("fa_mc_R3_per_day", round(trig / n * samples_per_day, 3), "1/day", "Monte-Carlo, 1e8 samples")
rec("fa_cf_R3_per_day", round(fa[3], 3), "1/day", "closed form")

# Gaussian noise version: margin m to the limit, noise sigma -> p = Q(m/sigma)
from math import erfc, sqrt
sigma = 0.05      # [ASSUMPTION] bus-voltage measurement noise, V (1 sigma)
for m in (0.10, 0.15, 0.20):
    pq = 0.5 * erfc(m / sigma / sqrt(2))
    rec(f"p_margin_{int(m*100)}cV", float(f"{pq:.3g}"), "-", f"sigma {sigma} V")

# ------------------------------------------------ WE9.2 watchdog timeline
N_lock = 3        # manual 04_obdh.md §2.2 / OBDH-02
lock_cf = N_lock * T_wd + (N_lock - 1) * T_ab
model_emerg_N = 5  # fdir.yaml obdh.reboot_count > 4 -> spacecraft_emergency
emerg_cf = model_emerg_N * T_wd + (model_emerg_N - 1) * T_ab
rec("wd_timeout", T_wd, "s", "obdh.yaml")
rec("autoboot", T_ab, "s", "obdh_basic.py")
rec("lockup_documented", lock_cf, "s", "3 x 30 + 2 x 10")
rec("emergency_model", emerg_cf, "s", "5th reboot: 5 x 30 + 4 x 10")


def trace(N_stop, stay=True, dt=1.0, horizon=400):
    """1 s state machine: APP (hung from t=0) -> reset at T_wd -> BL for T_ab -> APP."""
    t, state, timer, resets, events = 0.0, "APP", 0.0, 0, []
    while t < horizon:
        t += dt
        timer += dt
        if state == "APP" and timer >= T_wd:
            resets += 1
            events.append(("reset", t, resets))
            state, timer = "BL", 0.0
            if resets >= N_stop and stay:
                events.append(("locked", t, resets))
                return events
        elif state == "BL" and timer >= T_ab:
            events.append(("boot", t, resets))
            state, timer = "APP", 0.0
    return events


ev3 = trace(3)
ev5 = trace(5)
rec("lockup_trace", ev3[-1][1], "s", "discrete trace")
rec("emergency_trace", ev5[-1][1], "s", "discrete trace")
rec("wd_events_documented", [(e[0], e[1]) for e in ev3], "", "")
# FPGA watchdog: catches a hang in which the software still kicks its own watchdog
# path (kick task alive, application dead) only if the FPGA is kicked by a different
# task; latency T_fpga.
rec("fpga_wd", T_fpga, "s", "E-5")

# ------------------------------------------------ WE9.3 S19 census
rules = load("monitoring/s19_rules.yaml")["s19_rules"]
txt = (CFG / "monitoring" / "s19_rules.yaml").read_text()
n_rules = len(rules)
n_enabled = sum(1 for r in rules if r.get("enabled", True))
n_event = sum(1 for r in rules if r["trigger"]["kind"] == "event")
n_param = sum(1 for r in rules if r["trigger"]["kind"] == "param")
n_high = sum(1 for r in rules if r["trigger"].get("limit") == "high")
n_low = sum(1 for r in rules if r["trigger"].get("limit") == "low")
n_withdata = sum(1 for r in rules if r.get("action_data") is not None)
# rule blocks with a history comment
blocks = re.split(r"\n  - name: ", txt)[1:]
hist = {"misrouted action (wrong S8 function)": r"misrout|Was func|was func|was: param|NOT set-TX",
        "missing argument byte": r"Without the byte|no byte|previously no byte|missing `line_index`",
        "trigger drift / wrong namespace": r"trigger drift|defect #70|ground_derived",
        "fired on both limits": r"LOW limit|low limit|the -10 C LOW|overtemp only|OVERtemp only"}
census = {}
for label, pat in hist.items():
    census[label] = sum(1 for b in blocks if re.search(pat, b))
any_hist = sum(1 for b in blocks if any(re.search(p, b) for p in hist.values()))
rec("s19_rules", n_rules, "rules", "")
rec("s19_enabled", n_enabled, "rules", "")
rec("s19_event_trig", n_event, "rules", "")
rec("s19_param_trig", n_param, "rules", "")
rec("s19_limit_high", n_high, "rules", "")
rec("s19_limit_low", n_low, "rules", "")
rec("s19_with_data", n_withdata, "rules", "")
rec("s19_census", census, "rules", "rule blocks whose comments record the defect")
rec("s19_rules_with_history", any_hist, "rules", "at least one recorded defect")
# does any rule start an OBCP (S18)? S19 rules name only an S8 function
rec("s19_rules_starting_obcp", sum(1 for r in rules if r.get("action_service") == 18), "rules",
    "action is always an S8 function id")

# ------------------------------------------------ inventory and problem answers
fd = load("subsystems/fdir.yaml")["rules"]
rec("threshold_rules", len(fd), "rules", "subsystems/fdir.yaml")
rec("threshold_rules_gated", sum(1 for r in fd if "min_phase" in r), "rules", "min_phase present")
rec("fa_mc_R3_triggers", trig, "triggers", "counted in the Monte-Carlo run")
rec("fa_mc_R3_rel_sd_pct", round(100 / trig ** 0.5, 1), "%", "1/sqrt(n)")
from math import log
YR = 365.25
# P2(c): 4 s sampling
spd4 = 86400 / 4
for R in (4, 5):
    rec(f"p2c_R{R}_per_year", round(spd4 * YR * (1 - p) * p ** R, 4), "1/year", "4 s sampling, p = 0.02")
rec("p2a_R4_per_year", round(samples_per_day * YR * (1 - p) * p ** 4, 2), "1/year", "")
rec("p2a_R5_per_year", round(samples_per_day * YR * (1 - p) * p ** 5, 3), "1/year", "")
# P3: margin for < 1 per year at R = 1
Ny = samples_per_day * YR
p_req = 1 / Ny
lo, hi = 0.0, 10.0
for _ in range(200):
    mid = (lo + hi) / 2
    if 0.5 * erfc(mid / sqrt(2)) * (1 - 0.5 * erfc(mid / sqrt(2))) * Ny > 1:
        lo = mid
    else:
        hi = mid
rec("p3_k_sigma", round(hi, 2), "sigma", "Q(k) (1-Q) N_year = 1")
rec("p3_margin_V", round(hi * sigma, 3), "V", "")
p10 = 0.5 * erfc(0.10 / sigma / sqrt(2))
rec("p3_R5_at_10cV_per_year", round(Ny * (1 - p10) * p10 ** 5, 2), "1/year", "")
# P4
rec("p4_full_factorial", 5 * 3 * 2 * 2 * 7, "states", "")
rec("p4_pairwise_min", 7 * 5, "cases", "")
# P8
rec("p8b_fallback_lock", 4 * T_wd + 3 * T_ab, "s", "A twice, B twice")
rec("p8c_B_running", 2 * T_wd + 2 * T_ab, "s", "")

(HERE / "ch09_fdir_latency.json").write_text(json.dumps(out, indent=1))
for k, v in out.items():
    print(f"{k:28s} {v['value']!s:>14} {v['unit']:10s} {v['note']}")
