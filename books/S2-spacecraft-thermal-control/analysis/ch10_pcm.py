#!/usr/bin/env python3
"""S2 Chapter 10, WE10.2: phase-change storage for the EOSAT-1 imager.

1. The imaging pulse: (5.5 - 2.4) W for a 120 s capture against the imager island's
   own capacitance (payload 990 J/K + -Z radiator 135 J/K = 1125 J/K).
2. PCM mass that would absorb the pulse, a 10-min pass, and the chapter problem
   (20 W for 10 min), with eicosane and octadecane (latent heats: published values
   quoted by SSC21-P2-06, 246 and 244 kJ/kg; melt 37 and 28 C).
3. The imager island's effective conductance to its surroundings, from the
   network (orbit-average steady state with 2.4 W and 5.5 W on the payload,
   hot-case inputs), and its time constant.
4. Fig 10.2: continuous imaging from the idle hot-case state, imager island with
   and without a 30 g eicosane capacitor (enthalpy method), melt fraction.

Run: python3 ch10_pcm.py   (writes ch10_pcm.json)
"""
from __future__ import annotations

import json

import numpy as np

import ch09_harness as h

L_EIC, T_EIC = 246e3, 37.0          # J/kg, C  (SSC21-P2-06, published value it quotes)
L_OCT, T_OCT = 244e3, 28.0
P_IMG, P_IDLE = 5.5, 2.4            # TriScape100 datasheet / eps.yaml
T_CAP = 120.0                       # s, a short capture (OBC_THERMAL_ANALYSIS 8.1)
C_ISL = h.CAP[h.IDX["payload"]] + h.CAP[h.IDX["panel_mz"]]

out = {"C_island_J_per_K": C_ISL}
dP = P_IMG - P_IDLE
out["pulse"] = {"dP_W": dP, "E_J": dP * T_CAP, "dT_K": dP * T_CAP / C_ISL,
                "m_eicosane_g": dP * T_CAP / L_EIC * 1e3}
out["pass_10min"] = {"E_J": dP * 600, "dT_adiabatic_K": dP * 600 / C_ISL,
                     "m_eicosane_g": dP * 600 / L_EIC * 1e3,
                     "m_device_g_at_50pct_pcm": 2 * dP * 600 / L_EIC * 1e3}
out["problem1_20W_10min"] = {"E_J": 20 * 600, "m_eicosane_g": 20 * 600 / L_EIC * 1e3,
                             "m_octadecane_g": 20 * 600 / L_OCT * 1e3}

# Island conductance from the network (hot case inputs, sim convention)
att, env, loads, lines = h.CASES["hot"]
pw = dict(h.LOADS["hot"])
inp = h.orbit_inputs(att, h.BETA_SIM, h.ENV[env], sum(pw.values()), extraction="sim")
qavg = inp["q"].mean(0)
def ss(p_payload):
    P = np.zeros(h.N)
    for k, w in pw.items():
        P[h.IDX[k]] += w
    P[h.IDX["payload"]] += p_payload - pw["payload"]
    return h.steady_state(qavg, inp["ea"], P)
T_idle = ss(P_IDLE)
T_img = ss(P_IMG)
G_eff = dP / (T_img[h.IDX["payload"]] - T_idle[h.IDX["payload"]])
tau = C_ISL / G_eff
out["island"] = {"T_idle_hot_c": T_idle[h.IDX["payload"]] - h.K0, "T_img_hot_c": T_img[h.IDX["payload"]] - h.K0,
                 "G_eff_W_per_K": G_eff, "tau_s": tau, "tau_h": tau / 3600,
                 "rise_120s_K_first_order": dP / G_eff * (1 - np.exp(-T_CAP / tau)),
                 "rise_10min_K_first_order": dP / G_eff * (1 - np.exp(-600 / tau))}

# Fig 10.2 transient: island lumped node, sink fixed so that idle steady = T_idle
Ti0 = T_idle[h.IDX["payload"]] - h.K0
T_sink = Ti0 - P_IDLE / G_eff
dt = 10.0
t = np.arange(0, 12 * 3600 + dt, dt)
def simulate(m_pcm):
    T = Ti0
    H = 0.0                   # latent energy stored, J
    Hmax = m_pcm * L_EIC
    G_pcm = 2.0               # W/K, PCM box bolted to the imager [ASSUMPTION]
    Tp = Ti0                  # PCM temperature (sensible ignored apart from 0.1 J/K floor)
    Ts, fs = [], []
    for _ in t:
        # PCM: isothermal at melt while 0 < H < Hmax; otherwise follows the imager
        if m_pcm > 0 and (T >= T_EIC or H > 0) and H < Hmax:
            q = G_pcm * (T - T_EIC)
            H = min(Hmax, max(0.0, H + q * dt))
        else:
            q = 0.0
        dT = (P_IMG - G_eff * (T - T_sink) - q) * dt / C_ISL
        T += dT
        Ts.append(T); fs.append(H / Hmax if Hmax else 0.0)
    return np.array(Ts), np.array(fs)
T0s, _ = simulate(0.0)
T30, f30 = simulate(0.030)
k37_0 = int(np.argmax(T0s >= T_EIC)) if (T0s >= T_EIC).any() else None
out["fig10_2"] = {"t_h": (t / 3600).tolist()[::6], "T_no_pcm": T0s.tolist()[::6], "T_pcm30g": T30.tolist()[::6],
                  "melt_fraction": f30.tolist()[::6], "T_sink_c": T_sink, "T_melt": T_EIC}
out["transient"] = {"t_to_37C_no_pcm_h": (k37_0 * dt / 3600) if k37_0 is not None else None,
                    "T_end_no_pcm": float(T0s[-1]), "T_end_pcm": float(T30[-1]),
                    "melt_fraction_end": float(f30[-1]),
                    "steady_imaging_c": Ti0 + dP / G_eff}
(h.HERE / "ch10_pcm.json").write_text(json.dumps(out, indent=1, default=float))
print(json.dumps({k: v for k, v in out.items() if k != "fig10_2"}, indent=1, default=float))
