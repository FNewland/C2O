#!/usr/bin/env python3
"""S7 Chapter 3 -- schedulability of the EOSAT-1 rate groups (extension E-3).

Computes: utilisation, the Liu-Layland bound, exact response-time analysis
(RTA) for fixed-priority pre-emptive scheduling, and checks the RTA against a
discrete-time simulation over the hyperperiod with synchronous release (the
critical instant).  Also: largest RG-A WCET that keeps RG-1 schedulable,
breakdown scaling factor, the watchdog kick-interval analysis (worked
example 3.2) and the numbers used in the problems.

Task set: E-3 in EOSAT1_EXTENSIONS.md (periods consistent with aocs.yaml
integration.h_s = 0.5 and mission.yaml sim_tick_hz = 1.0; WCETs ASSUMPTION).
Watchdog: obdh.yaml watchdog_period_ticks = 30 at 1 Hz.
Times are integers in milliseconds so the simulation is exact.
Stdlib + PyYAML.  Writes ch03_rta.json.
"""
from __future__ import annotations
import json, math
from functools import reduce
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"
aocs = yaml.safe_load(open(CFG / "subsystems/aocs.yaml"))
mission = yaml.safe_load(open(CFG / "mission.yaml"))
obdh = yaml.safe_load(open(CFG / "subsystems/obdh.yaml"))

T_A = int(round(aocs["integration"]["h_s"] * 1000))          # 500 ms
T_1 = int(round(1000 / mission["network"]["sim_tick_hz"]))    # 1000 ms
WD_MS = obdh["watchdog_period_ticks"] * T_1                   # 30 000 ms

# (name, period, WCET, deadline) in rate-monotonic priority order
TASKS = [("RG-A", T_A, 70, T_A), ("RG-1", T_1, 120, T_1), ("RG-S", 10_000, 300, 10_000)]

def ll_bound(n): return n * (2 ** (1 / n) - 1)

def rta(tasks):
    """Exact response times (ms) or None if a deadline is exceeded."""
    res = []
    for i, (_, T, C, D) in enumerate(tasks):
        R, it = C, 0
        while True:
            it += 1
            Rn = C + sum(math.ceil(R / Tj) * Cj for (_, Tj, Cj, _) in tasks[:i])
            if Rn == R or Rn > D:
                break
            R = Rn
        res.append(Rn if Rn <= D else None)
    return res

def lcm(a, b): return a * b // math.gcd(a, b)

def simulate(tasks, horizon=None, trace=False):
    """1 ms discrete-time fixed-priority pre-emptive simulation from a
    synchronous release.  Returns worst response per task (and the trace)."""
    H = horizon or reduce(lcm, [t[1] for t in tasks])
    rem = [0] * len(tasks); rel = [0] * len(tasks)
    worst = [0] * len(tasks); miss = [False] * len(tasks); tl = []
    for t in range(H):
        for i, (_, T, C, D) in enumerate(tasks):
            if t % T == 0:
                if rem[i] > 0: miss[i] = True
                rem[i] = C; rel[i] = t
        run = next((i for i in range(len(tasks)) if rem[i] > 0), None)
        tl.append(run)
        if run is not None:
            rem[run] -= 1
            if rem[run] == 0:
                worst[run] = max(worst[run], t + 1 - rel[run])
    return worst, miss, (tl if trace else None)

out = {}
U = [C / T for (_, T, C, _) in TASKS]
out["periods_ms"] = [t[1] for t in TASKS]; out["wcet_ms"] = [t[2] for t in TASKS]
out["U_each"] = [round(u, 4) for u in U]; out["U_total"] = round(sum(U), 4)
out["LL_bound_n3"] = round(ll_bound(3), 4)
out["LL_bound_limit_ln2"] = round(math.log(2), 4)
out["LL_bound_n1000"] = round(ll_bound(1000), 4)
R = rta(TASKS); out["RTA_ms"] = R
out["R_over_T_pct"] = [round(100 * r / t[1], 1) for r, t in zip(R, TASKS)]
worst, miss, tl = simulate(TASKS, trace=True)
out["sim_worst_ms"] = worst; out["sim_miss"] = miss
out["check_RTA_equals_sim"] = (R == worst)
out["hyperperiod_ms"] = reduce(lcm, [t[1] for t in TASKS])
out["busy_fraction_sim"] = round(sum(1 for x in tl if x is not None) / len(tl), 4)
(HERE / "ch03_gantt.json").write_text(json.dumps({"tasks": [t[0] for t in TASKS], "timeline_first_2000ms": tl[:2000], "timeline": tl}))

# largest RG-A WCET keeping RG-1 schedulable (1 ms resolution)
def max_c(idx_change, idx_check):
    lo = TASKS[idx_change][2]
    while True:
        ts = [list(t) for t in TASKS]; ts[idx_change][2] = lo + 1
        r = rta([tuple(t) for t in ts])
        if r[idx_check] is None: return lo
        lo += 1
out["max_CA_for_RG1_ms"] = max_c(0, 1)
out["max_CA_for_RGS_ms"] = max_c(0, 2)
out["U_A_plus_U_1_at_max"] = round(out["max_CA_for_RG1_ms"] / T_A + 120 / T_1, 4)
# check by closed form: with two RG-A releases in (0, 1000]: 120 + 2 C_A <= 1000
out["max_CA_closed_form_ms"] = (T_1 - 120) // 2

# breakdown scaling: largest k with all WCETs x k schedulable (0.001 steps)
k = 1.0
while rta([(n, T, C * (k + 0.001), D) for (n, T, C, D) in TASKS]).count(None) == 0:
    k += 0.001
out["breakdown_k"] = round(k, 3); out["breakdown_U"] = round(k * sum(U), 4)
# which task fails first as k grows
first = None; kk = 1.0
while first is None:
    kk += 0.001
    r = rta([(n, T, C * kk, D) for (n, T, C, D) in TASKS])
    if None in r: first = TASKS[r.index(None)][0]
out["first_to_fail"] = first

# problem 3.5: cpu_spike to 90 % with background unchanged (6 %): periodic share 84 %
bg = 6.0
k90 = (90 - bg) / (100 * sum(U))
r90 = rta([(n, T, C * k90, D) for (n, T, C, D) in TASKS])
out["P3_5_k"] = round(k90, 3); out["P3_5_RTA_ms"] = [None if x is None else round(x, 1) for x in r90]

# ---------------- worked example 3.2: watchdog kick interval
BCET_1 = 60   # ASSUMPTION best case 50 % of WCET
kick_max = T_1 + R[1] - BCET_1
kick_max_bcet_eq = T_1 + R[1] - 120
out["WE3_2"] = {"watchdog_ms": WD_MS, "kick_interval_max_ms": kick_max,
                "kick_interval_max_if_BCET_eq_WCET_ms": kick_max_bcet_eq,
                "missed_kicks_tolerated": WD_MS // kick_max - 1,
                "ratio_timeout_to_period": WD_MS / T_1,
                "detection_latency_worst_s": (WD_MS + kick_max) / 1000,
                "aocs_cycles_lost_in_worst_detection": (WD_MS + kick_max) // T_A}
# limiting case: RG-A overruns. For C_A in (max_CA_for_RG1, 500): RG-1 misses deadlines
# but still completes (U<1 up to 500?) -> check U_A + U_1
lim = []
for CA in (440, 460, 500):
    UA1 = CA / T_A + 120 / T_1
    lim.append({"C_A_ms": CA, "U_A_plus_U_1": round(UA1, 3),
                "RG1_runs": UA1 <= 1.0 or CA < T_A, "RG1_meets_deadline": rta([("A", T_A, CA, T_A), ("1", T_1, 120, T_1)])[1] is not None})
out["WE3_2_limiting"] = lim
# rate at which RG-1 completes when U_A + U_1 > 1 but C_A < 500: RG-1 gets (1 - C_A/500) of CPU
for CA in (460, 480):
    share = 1 - CA / T_A
    out[f"RG1_completion_period_CA{CA}_ms"] = round(120 / share, 1)
# problem 3.4: cyclic executive, minor frame 500 ms, major frame 10 s
frames = []
for f in range(20):
    load = 70 + (120 if f % 2 == 0 else 0) + (300 if f == 1 else 0)
    frames.append(load)
out["P3_4_minor_ms"] = 500; out["P3_4_major_ms"] = 10000; out["P3_4_frames"] = 20
out["P3_4_max_frame_load_ms"] = max(frames); out["P3_4_max_frame_fill_pct"] = round(100 * max(frames) / 500, 1)
out["P3_4_check_total_U"] = round(sum(frames) / 10000, 4)
# section 3.6: simulator stack model (obdh_basic.py: 30 + 0.3 * cpu_load)
out["stack_model_pct_at_35"] = 30 + 0.3 * 35
out["stack_model_pct_at_90"] = 30 + 0.3 * 90
# problem 3.6: watchdog for a 0.1 s loop with R = 60 ms, BCET = 20 ms
kick = 100 + 60 - 20
out["P3_6_kick_max_ms"] = kick; out["P3_6_wd_ms_choice"] = 500; out["P3_6_ratio"] = round(500 / kick, 2)
# problem 3.1: four-task set by hand
P31 = [("t1", 20, 4, 20), ("t2", 50, 10, 50), ("t3", 100, 25, 100), ("t4", 200, 30, 200)]
out["P3_1_U"] = round(sum(C / T for _, T, C, _ in P31), 4)
out["P3_1_LL4"] = round(ll_bound(4), 4)
out["P3_1_RTA"] = rta(P31)
w31, m31, _ = simulate(P31)
out["P3_1_sim"] = w31
(HERE / "ch03_rta.json").write_text(json.dumps(out, indent=1))
for k_, v in out.items(): print(k_, v)
