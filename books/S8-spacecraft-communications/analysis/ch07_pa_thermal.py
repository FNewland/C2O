#!/usr/bin/env python3
"""S8 Chapter 7: heat from the transmitter, the TT&C node transient, junction
temperature and the harmonic filter.

Inputs (configs): eps.yaml transponder_hi_power_w 11 W; ttc.yaml pa_ref_power_w 2 W;
tcs.yaml node ttc (0.30 kg, cp 900 J/kg/K), conductance ttc-structure 0.8 W/K,
heat fraction ttc_tx -> ttc 0.85, default dissipation ttc 1.5 W;
mcs/limits.yaml 0x050F PA temperature yellow 55 C / red 65 C.

[ASSUMPTION]s, all stated in the text: structure (sink) at 20 C and 40 C;
final-stage DC 8.0 W (E9 breakdown, ch07_pa_operating_point.py); junction-to-case
6 K/W and case-to-node 2 K/W; derated junction limit 150 C (to be confirmed against
the part's line in ECSS-Q-ST-30-11); intrinsic PA harmonics -25 dBc (2nd) and
-30 dBc (3rd); harmonic requirement -60 dBc; filter passband edge 2290 MHz with
cut-off 2500 MHz.

Computes:
  * node time constant and steady rises; temperature after a 600 s pass from the
    receive-only equilibrium (route 1 closed form, route 2 explicit Euler);
  * worst case of three back-to-back 600 s passes 1200 s apart (Euler);
  * junction temperature at the node yellow and red limits;
  * Butterworth and 0.1 dB Chebyshev low-pass orders for 35 dB at 4400 MHz, and
    the attenuation they give at 6600 MHz.
Run: python3 analysis/ch07_pa_thermal.py  (writes ch07_pa_thermal.json)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
CFG = REPO / "sim" / "configs" / "eosat1"
OUT = HERE.with_suffix(".json")
DC_FINAL = 8.0
TH_JC, TH_CN = 6.0, 2.0
TJ_DERATED = 150.0
H2, H3, REQ_HARM = -25.0, -30.0, -60.0
F_CUT = 2500.0


def find(obj, pred):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if pred(k, v):
                return v
            got = find(v, pred)
            if got is not None:
                return got
    elif isinstance(obj, list):
        for v in obj:
            if isinstance(v, dict) and pred(None, v):
                return v
            got = find(v, pred)
            if got is not None:
                return got
    return None


def main():
    tcs = yaml.safe_load(open(CFG / "subsystems" / "tcs.yaml", encoding="utf-8"))
    eps = yaml.safe_load(open(CFG / "subsystems" / "eps.yaml", encoding="utf-8"))
    ttc = yaml.safe_load(open(CFG / "subsystems" / "ttc.yaml", encoding="utf-8"))
    node = find(tcs, lambda k, v: isinstance(v, dict) and v.get("name") == "ttc" and "mass_kg" in v)
    cond = find(tcs, lambda k, v: isinstance(v, dict) and v.get("a") == "ttc" and v.get("b") == "structure")
    frac = find(tcs, lambda k, v: k == "ttc_tx")["ttc"]
    rx_w = find(tcs, lambda k, v: k == "default_dissipation_w")["ttc"]
    m, cp, G = node["mass_kg"], node["cp_j_per_kg_k"], cond["g_w_per_k"]
    dc = eps["transponder_hi_power_w"]
    prf = ttc["pa_ref_power_w"]
    q_tx_cfg = frac * dc
    q_tx_phys = dc - prf
    C = m * cp
    tau = C / G
    r = {"mass": m, "cp": cp, "C_J_per_K": C, "G": G, "tau_s": tau, "rx_w": rx_w,
         "q_tx_tcs_w": q_tx_cfg, "q_tx_physics_w": q_tx_phys}
    for sink in (20.0, 40.0):
        t_rx = sink + rx_w / G
        t_inf = sink + (rx_w + q_tx_cfg) / G
        t600 = t_rx + (t_inf - t_rx) * (1 - math.exp(-600 / tau))
        # Euler, route 2
        T, dt = t_rx, 0.5
        for _ in range(int(600 / dt)):
            T += dt * ((rx_w + q_tx_cfg) - G * (T - sink)) / C
        # three passes 600 s on / 1200 s off
        Tm, Tmax = t_rx, t_rx
        hist_t, hist_T = [], []
        for k in range(int(5400 / dt)):
            tt = k * dt
            on = (tt % 1800) < 600 and tt < 5400
            Tm += dt * ((rx_w + (q_tx_cfg if on else 0)) - G * (Tm - sink)) / C
            Tmax = max(Tmax, Tm)
            if k % 20 == 0:
                hist_t.append(tt); hist_T.append(Tm)
        r[f"sink{int(sink)}"] = {"T_rx_only": t_rx, "T_steady_tx": t_inf, "T_after_600s": t600,
                                 "T_after_600s_euler": T, "T_max_3_passes": Tmax,
                                 "hist_t": hist_t, "hist_T": hist_T}
    # junction temperature
    p_diss_final = DC_FINAL - prf
    r["final_dissipation_w"] = p_diss_final
    for lab, tn in (("yellow", 55.0), ("red", 65.0)):
        tj = tn + p_diss_final * (TH_JC + TH_CN)
        r[f"tj_at_{lab}"] = tj
        r[f"tj_margin_{lab}"] = TJ_DERATED - tj
    # harmonic filter
    need = REQ_HARM * -1 + H2 * 1   # 60 - 25 = 35 dB
    r["rejection_needed_2nd_db"] = need
    r["rejection_needed_3rd_db"] = -REQ_HARM + H3
    w2, w3 = 4400.0 / F_CUT, 6600.0 / F_CUT
    bw = lambda n, w: 10 * math.log10(1 + w ** (2 * n))
    eps2 = 10 ** (0.1 / 10) - 1
    ch = lambda n, w: 10 * math.log10(1 + eps2 * math.cosh(n * math.acosh(w)) ** 2)
    nb = next(n for n in range(1, 30) if bw(n, w2) >= need)
    nc = next(n for n in range(1, 30) if ch(n, w2) >= need)
    r.update(butter_order=nb, butter_att_2nd=bw(nb, w2), butter_att_3rd=bw(nb, w3),
             cheb_order=nc, cheb_att_2nd=ch(nc, w2), cheb_att_3rd=ch(nc, w3),
             butter_att_passband_edge=bw(nb, 2290 / F_CUT),
             butter_att_2200=bw(nb, 2200 / F_CUT), cheb_att_max_passband=0.1)
    json.dump(r, open(OUT, "w"), indent=1)
    for k, v in r.items():
        if isinstance(v, (int, float)):
            print(f"{k:28s} {v:9.2f}")
        elif isinstance(v, dict):
            print(k, {kk: round(vv, 2) for kk, vv in v.items() if not isinstance(vv, list)})


if __name__ == "__main__":
    main()
