#!/usr/bin/env python3
"""S3 ch. 15 -- WE15.2: estimating battery capacity in orbit from housekeeping telemetry.

Truth: the equivalent-circuit pack of ch13_battery_models (model E: datasheet-anchored
OCV, R0 0.32 ohm, RC 0.08 ohm / 300 s, CC 3.4 A / CV 33.6 V) with 10 % capacity fade
(3.125 Ah against 3.472 Ah nameplate) [ASSUMPTION: the fade to be detected].  Power
profile: the simulator's nominal EOL worst-beta orbit (out/ch13_sim_runs.json), tiled.
Telemetry: 10 s samples, voltage noise 0.02 V and current noise 0.1 A (eps_basic's own
noise levels), current-sensor offset +10 mA [ASSUMPTION].

Method A (routine): per orbit, two pseudo-OCV points, each the mean of six samples
(1 min): one minute before umbra entry (battery idle after CV termination, before the
penumbra) and the last minute of the eclipse -- OCV = V - I R_DC with R_DC = R0 + R1 from ground acceptance (0.40 ohm); SoC from the
inverse anchored OCV curve; Q = coulomb count between the points; C = Q / dSoC.
Method B (planned test): the charge path is opened (S2 device 0x010F, as EOL-001 step 5)
at eclipse entry and closed 79 min later, so one discharge spans about 30 % SoC; same
estimator.  Second route: the analytic error budget (noise, offset, R error) of each
method.  Also the effect of an R_DC estimate 10 % low and of a cold battery (R doubled).
Outputs: out/ch15_capacity_estimation.json, .log
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
runs = json.loads((OUT / "ch13_sim_runs.json").read_text())
oc = json.loads((OUT / "ch06_ocv_compare.json").read_text())["numbers"]
A_, B_, SG = oc["ocv_a"]["value"], oc["ocv_b"]["value"], oc["ocv_sigma"]["value"]
DT = runs["dt_s"]; T = runs["period_s"]
out = {}
lines = []
rng = np.random.default_rng(20261201)


def rec(k, v, unit="", note=""):
    out[k] = {"value": float(v), "unit": unit, "note": note}
    s = f"{k:<40s} {v:.6g} {unit} {note}"
    print(s)
    lines.append(s)


def ocv(s):
    s = min(1.0, max(0.0, s))
    return 8 * (4.2 - A_ * (1 - s) - B_ * (math.exp(-s / SG) - math.exp(-1 / SG)))


def soc_of(v):
    v = min(max(v, ocv(0.0) + 1e-9), ocv(1.0) - 1e-9)
    return brentq(lambda s: ocv(s) - v, 0.0, 1.0, xtol=1e-12)


C_NAME = 100.0 / 28.8
C_TRUE = 0.90 * C_NAME
R0, R1, TAU = 0.32, 0.08, 300.0
rec("C_nameplate_Ah", C_NAME, "Ah"); rec("C_true_Ah", C_TRUE, "Ah")

tr = runs["nominal"]["trace"]
p1 = np.array(tr["gen"]) - np.array(tr["cons"])
e1 = np.array(tr["ecl"])
cons1 = np.array(tr["cons"])
n_orb_src = int(round(len(p1) * DT / T))
seg = slice(int(T / DT), int(n_orb_src * T / DT))         # drop the first orbit (start-up)
P_seg, E_seg, C_seg = p1[seg], e1[seg], cons1[seg]


def simulate(p, soc0=0.95, v_cv=33.6, i_max=3.4, i_term=0.175):
    s, vrc, charging = soc0, 0.0, True
    V, I, S = [], [], []
    for pn in p:
        e = ocv(s); vt0 = e + vrc
        if pn > 0:
            i_av = (-vt0 + math.sqrt(vt0 * vt0 + 4 * R0 * pn)) / (2 * R0)
            i_cv = max(0.0, (v_cv - vt0) / R0)
            if not charging and vt0 < v_cv - 0.2:
                charging = True
            i = min(i_av, i_max, i_cv) if charging else 0.0
            if charging and i_cv < i_term and i_cv <= min(i_av, i_max):
                charging, i = False, 0.0
        else:
            i = -(vt0 - math.sqrt(max(vt0 * vt0 + 4 * R0 * pn, 0.0))) / (2 * R0)
        vrc += DT * (i * R1 - vrc) / TAU
        V.append(e + vrc + i * R0); I.append(i)
        s = min(1.0, max(0.0, s + i * DT / 3600 / C_TRUE)); S.append(s)
    return np.array(V), np.array(I), np.array(S)


def estimate(V, I, ecl, r_dc, i_off=0.010, sv=0.02, si=0.1, open_until=None):
    """Return list of capacity estimates, one per discharge (eclipse) found."""
    vm = V + sv * rng.standard_normal(V.size)
    im = I + si * rng.standard_normal(I.size) + i_off
    est = []
    k = 1
    while k < len(ecl):
        if ecl[k] == 1 and ecl[k - 1] == 0:
            a = k - 1
            b = k
            while b + 1 < len(ecl) and ecl[b + 1] == 1:
                b += 1
            if open_until is not None:
                b = min(len(V) - 1, a + open_until)
            wa = slice(a - 11, a - 5)          # 1 min, ending 1 min before umbra (idle battery)
            wb = slice(b - 5, b + 1)           # last minute of the discharge
            sa = soc_of(vm[wa].mean() - im[wa].mean() * r_dc)
            sb = soc_of(vm[wb].mean() - im[wb].mean() * r_dc)
            q = -np.sum(im[a - 8:b - 2]) * DT / 3600    # between the window centres
            if sa - sb > 0.02:
                est.append(q / (sa - sb))
            k = b + 1
        k += 1
    return est


# ---------------- method A: 40 orbits of the nominal profile
N_ORB = 40
reps = int(math.ceil(N_ORB / (len(P_seg) * DT / T)))
P = np.tile(P_seg, reps)[: int(N_ORB * T / DT)]
E = np.tile(E_seg, reps)[: int(N_ORB * T / DT)]
V, I, S = simulate(P)
estA = estimate(V, I, E, R0 + R1)
estA = np.array(estA)
rec("A_n_estimates", len(estA))
# true SoC swing per eclipse
idx_in = np.where((E[1:] == 1) & (E[:-1] == 0))[0]
idx_out = np.where((E[1:] == 0) & (E[:-1] == 1))[0]
sw = [S[a] - S[b] for a, b in zip(idx_in, idx_out[idx_out > idx_in[0]])]
rec("A_true_swing_pct", 100 * np.mean(sw), "%", "SoC (charge basis) per eclipse")
rec("A_single_mean_Ah", estA.mean(), "Ah"); rec("A_single_sd_Ah", estA.std(ddof=1), "Ah")
rec("A_single_sd_pct", 100 * estA.std(ddof=1) / C_TRUE, "%")
rec("A_mean_error_pct", 100 * (estA.mean() / C_TRUE - 1), "%", "bias after 40 orbits")
rec("A_mean_se_pct", 100 * estA.std(ddof=1) / math.sqrt(len(estA)) / C_TRUE, "%")
run_mean = np.cumsum(estA) / np.arange(1, len(estA) + 1)
# R_DC 10 % low, and cold battery (true R doubled, estimator not told)
estA_rlow = np.array(estimate(V, I, E, 0.9 * (R0 + R1)))
rec("A_Rlow_error_pct", 100 * (estA_rlow.mean() / C_TRUE - 1), "%", "R_DC estimate 10 % low")
R0c, R1c = R0, R1
R0, R1 = 2 * R0c, 2 * R1c
Vc, Ic, Sc = simulate(P)
R0, R1 = R0c, R1c
estA_cold = np.array(estimate(Vc, Ic, E, R0 + R1))
rec("A_cold_error_pct", 100 * (estA_cold.mean() / C_TRUE - 1), "%", "battery resistance doubled, estimator uses 25 C value")
estA_nooff = np.array(estimate(V, I, E, R0 + R1, i_off=0.0))
rec("A_no_offset_error_pct", 100 * (estA_nooff.mean() / C_TRUE - 1), "%")

# ---------------- method B: one planned extended discharge
n_open = int(79 * 60 / DT)
PB = P[: int(3 * T / DT)].copy()
i_ent = np.where((E[1:] == 1) & (E[:-1] == 0))[0][1] + 1     # second eclipse entry
PB[i_ent:i_ent + n_open] = np.minimum(PB[i_ent:i_ent + n_open], 0.0)
PB[i_ent:i_ent + n_open] = np.where(PB[i_ent:i_ent + n_open] == 0.0,
                                    -np.tile(C_seg, 3)[i_ent:i_ent + n_open], PB[i_ent:i_ent + n_open])
EB = E[: int(3 * T / DT)].copy()
VB, IB, SB = simulate(PB)
rec("B_true_dSoC_pct", 100 * (SB[i_ent - 1] - SB[i_ent + n_open - 1]), "%")
EB_open = EB.copy()
EB_open[:i_ent] = 0                      # only the planned discharge is analysed
EB_open[i_ent:i_ent + n_open] = 1
EB_open[i_ent + n_open:] = 0
estB = []
for rep in range(200):
    eb = estimate(VB, IB, EB_open, R0 + R1)
    estB.append(eb[0])
estB = np.array(estB)
rec("B_mean_error_pct", 100 * (estB.mean() / C_TRUE - 1), "%", "200 noise realisations")
rec("B_sd_pct", 100 * estB.std(ddof=1) / C_TRUE, "%")
rec("B_min_soc_pct", 100 * SB.min(), "%")
rec("B_end_voltage_V", VB[i_ent + n_open - 1], "V")

# ---------------- analytic error budget (second route), method A
I_ecl = -np.mean(I[E == 1])
dS = np.mean(sw)
slope_top = 8 * (A_ + B_ / SG * math.exp(-0.88 / SG))     # V per unit SoC near 88 %
t_ecl = 0.3576 * T
rec("A_eclipse_current_A", I_ecl, "A"); rec("ocv_slope_top_V", slope_top, "V/unit SoC")
e_v = math.sqrt(2) * math.hypot(0.02, 0.1 * (R0 + R1)) / math.sqrt(6) / slope_top / dS
e_off = 0.010 * t_ecl / 3600 / (I_ecl * t_ecl / 3600)
e_inoise = 0.1 * math.sqrt(t_ecl / DT) * DT / 3600 / (I_ecl * t_ecl / 3600)
e_r = 0.1 * (R0 + R1) * I_ecl / slope_top / dS
rec("budget_voltage_noise_pct", 100 * e_v, "%"); rec("budget_offset_pct", 100 * e_off, "%")
rec("budget_current_noise_pct", 100 * e_inoise, "%"); rec("budget_R10pct_pct", 100 * e_r, "%")
rec("budget_random_single_pct", 100 * math.hypot(e_v, e_inoise), "%", "compare A_single_sd_pct")

json.dump({"numbers": out, "A_estimates": estA.tolist(), "A_running_mean": run_mean.tolist(),
           "B_estimates": estB.tolist(), "C_true": C_TRUE, "C_name": C_NAME},
          open(OUT / "ch15_capacity_estimation.json", "w"))
(OUT / "ch15_capacity_estimation.log").write_text("\n".join(lines) + "\n")
