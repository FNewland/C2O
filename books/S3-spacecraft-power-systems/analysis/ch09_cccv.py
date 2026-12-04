#!/usr/bin/env python3
"""S3 chapter 9, WE9.3 -- CC-CV charge after eclipse: simulator taper vs equivalent circuit.

Periodic orbit at 3-year EOL, worst-generation beta (-30.66 deg, f = 0.35756),
NOMINAL attitude, constant orbit-average nominal load 22.9 W (O1 log / H4.3)
kept through eclipse (conservative convention of H5.1).

Generation over the orbit: closed form per face as 00_baseline_check.py
(K_EOL 267.18 W/m2), instantaneous.

Model A -- the simulator's law (eps_basic.tick): net = gen - load; above
  90 % SoC the charge power is multiplied by (100 - SoC)/10; stored power
  = 0.94 x net when charging, net when discharging; capacity 100 Wh; linear
  OCV 24.0 + 9.6 SoC.
Model B -- CC-CV on an equivalent circuit: same linear OCV and 100 Wh;
  R0 = 0.32 ohm (EXT-S3-05 [ASSUMPTION]); one RC pair R1 = 0.08 ohm,
  tau1 = 300 s [ASSUMPTION, placeholder for the chapter 6 fit];
  charge current = min(array surplus / terminal voltage, 3.4 A limit
  (EXT-S3-04), CV current that holds the terminal at V_cv);
  charge terminated when the CV current falls below C/20 = 0.175 A, re-armed
  when the terminal voltage falls 0.2 V below V_cv; coulombic efficiency 0.94
  applied to charge Ah. V_cv = 33.6 V (config, 4.2 V/cell) or 32.0 V
  (datasheet recommended, 4.0 V/cell).

Outputs: per model, SoC at eclipse entry, minimum SoC, time from eclipse exit
to CV entry and to end of charge; traces to out/ch09_cccv.json.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

K_EOL = 267.1846
A_W, PX, MX, PY, MY, PZ = 0.240, 0.060, 0.060, 0.030, 0.030, 0.018
BETA = math.radians(-30.66)
F_ECL = 0.35756
T_ORB = 94.488 * 60
LOAD = 22.9
CAP_WH = 100.0
V0, V1 = 24.0, 33.6
ETA_C = 0.94
R0, R1, TAU1 = 0.32, 0.08, 300.0
I_MAX = 3.4
I_TERM = 0.175
DT = 1.0


def gen(t):
    """Instantaneous generation; t measured from eclipse exit."""
    phi_s = math.pi * (1 - F_ECL)
    phi = -phi_s + 2 * math.pi * (t % T_ORB) / T_ORB
    if phi > math.pi:
        phi -= 2 * math.pi
    if abs(phi) >= phi_s:
        return 0.0
    s = (math.cos(BETA) * math.sin(phi), math.sin(BETA), math.cos(BETA) * math.cos(phi))
    a = A_W * math.cos(BETA) + PX * max(0, s[0]) + MX * max(0, -s[0]) \
        + PY * max(0, s[1]) + MY * max(0, -s[1]) + PZ * max(0, s[2])
    return K_EOL * a


def ocv(soc):
    return V0 + (V1 - V0) * soc / 100.0


def model_a(n_orbits=6, soc0=80.0):
    soc = soc0
    tr = []
    for k in range(int(n_orbits * T_ORB / DT)):
        t = k * DT
        net = gen(t) - LOAD
        if net > 0 and soc > 90.0:
            net *= max(0.0, (100.0 - soc) / 10.0)
        stored = net * ETA_C if net > 0 else net
        soc = min(100.0, max(0.0, soc + stored * DT / (CAP_WH * 3600) * 100))
        tr.append((t, soc, ocv(soc), net))
    return tr


def model_b(v_cv, n_orbits=6, soc0=80.0):
    soc, v_rc = soc0, 0.0
    charging = True
    tr = []
    for k in range(int(n_orbits * T_ORB / DT)):
        t = k * DT
        surplus = gen(t) - LOAD
        e = ocv(soc)
        if surplus > 0:
            # terminal voltage estimate for current from power: V = e + v_rc + I R0
            vt_guess = e + v_rc
            i_av = (-(vt_guess) + math.sqrt(vt_guess ** 2 + 4 * R0 * surplus)) / (2 * R0)
            i_cv = max(0.0, (v_cv - e - v_rc) / R0)
            if not charging and (e + v_rc) < v_cv - 0.2:
                charging = True
            i = min(i_av, I_MAX, i_cv) if charging else 0.0
            if charging and i_cv < I_TERM and i_cv <= min(i_av, I_MAX):
                charging = False
                i = 0.0
        else:
            # discharge current from power balance (I negative)
            vt_guess = e + v_rc
            p = -surplus
            i = -(vt_guess - math.sqrt(max(vt_guess ** 2 - 4 * R0 * p, 0.0))) / (2 * R0)
        v_rc += DT * (i * R1 - v_rc) / TAU1
        vterm = e + v_rc + i * R0
        dq_ah = (i * ETA_C if i > 0 else i) * DT / 3600
        # Ah -> SoC: linear OCV, 100 Wh at 28.8 V mean -> 3.472 Ah
        soc = min(100.0, max(0.0, soc + dq_ah / (CAP_WH / 28.8) * 100))
        mode = "CV" if (i > 0 and abs(i - i_cv) < 1e-9 and i_cv < min(I_MAX, i_av)) else ("CC" if i > 0 else ("idle" if surplus > 0 else "dis"))
        tr.append((t, soc, vterm, i, mode))
    return tr


def summarise_last_orbit(tr, kind):
    n = int(T_ORB / DT)
    last = tr[-n:]
    t0 = last[0][0]
    soc = [x[1] for x in last]
    t_sun = (1 - F_ECL) * T_ORB
    soc_ecl_entry = soc[int(t_sun / DT) - 1]
    out = {"soc_min": min(soc), "soc_max": max(soc), "soc_eclipse_entry": soc_ecl_entry,
           "soc_eclipse_exit": soc[0]}
    if kind == "B":
        modes = [x[4] for x in last]
        t_cv = next((x[0] - t0 for x in last if x[4] == "CV"), None)
        t_end = next((x[0] - t0 for x in last if x[4] == "idle"), None)
        out.update({"t_cv_entry_min": t_cv / 60 if t_cv is not None else None,
                    "t_end_charge_min": t_end / 60 if t_end is not None else None,
                    "i_peak_A": max(x[3] for x in last),
                    "v_term_max": max(x[2] for x in last)})
    else:
        t90 = next((x[0] - t0 for x in last if x[1] >= 90.0), None)
        t99 = next((x[0] - t0 for x in last if x[1] >= 99.0), None)
        out.update({"t_reach_90_min": t90 / 60 if t90 is not None else None,
                    "t_reach_99_min": t99 / 60 if t99 is not None else None})
    return out


def main():
    res = {}
    ta = model_a()
    res["A_simulator"] = summarise_last_orbit(ta, "A")
    traces = {"A": [(x[0], x[1]) for x in ta[-int(T_ORB):]]}
    for v_cv in (33.6, 32.0):
        tb = model_b(v_cv)
        res[f"B_cccv_{v_cv}"] = summarise_last_orbit(tb, "B")
        traces[f"B{v_cv}"] = [(x[0], x[1], x[2], x[3]) for x in tb[-int(T_ORB):]]
    # sunlit generation stats
    g = [gen(t) for t in np.arange(0, T_ORB, 1.0)]
    res["gen_avg_W"] = float(np.mean(g))
    res["gen_sunlit_avg_W"] = float(np.mean([x for x in g if x > 0]))
    res["surplus_sunlit_avg_W"] = res["gen_sunlit_avg_W"] - LOAD
    res["charge_current_at_31V_A"] = res["surplus_sunlit_avg_W"] / 31.0
    res["soc_at_vcv32_linear_pct"] = (32.0 - V0) / (V1 - V0) * 100
    t_sun_min = (1 - F_ECL) * T_ORB / 60
    t_ecl_min = F_ECL * T_ORB / 60
    res["t_sun_min"], res["t_ecl_min"] = t_sun_min, t_ecl_min
    res["offered_Wh"] = res["surplus_sunlit_avg_W"] * t_sun_min / 60 * ETA_C
    res["eclipse_draw_Wh"] = LOAD * t_ecl_min / 60
    for k in ("A_simulator", "B_cccv_33.6", "B_cccv_32.0"):
        res[k]["dsoc_eclipse_pts"] = res[k]["soc_eclipse_entry"] - res[k]["soc_eclipse_exit"]
    res["B_cccv_33.6"]["idle_min"] = t_sun_min - res["B_cccv_33.6"]["t_end_charge_min"]
    res["Ah_eclipse_at_32p5V"] = res["eclipse_draw_Wh"] / 32.5
    (OUT / "ch09_cccv.json").write_text(json.dumps({"summary": res, "traces": traces}))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
