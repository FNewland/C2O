#!/usr/bin/env python3
"""S2 Chapter 9: heaters, thermostats and thermal control software (EOSAT-1).

WE9.1  heater authority P/G and recovery time constant C/G (battery, OBC, iodine reservoir),
       with the network's own steady-state rise as a second route.
WE9.2  battery heater duty in the cold-season load shed with the heater lines ON,
       two electrical-extraction conventions, against the simulator (49 %) and
       the GEVS 70 % worst-cold rule.
WE9.3  BPX integrated 6 W heaters against the configured 8 W heater.
WE9.4  catalyst-bed preheat from +10 C to the 190 C hold: closed form and numerical.
Also: thermostat cycling statistics, heater energy per eclipse, stuck-on heater
time to the battery limits, the load-shed duty limits (finding S2-DR-91) and the
answers to the chapter problems.

Run: python3 ch09_heater_duty.py   (writes ch09_heater_duty.json)
"""
from __future__ import annotations

import json
import math

import numpy as np
from scipy.integrate import solve_ivp

import ch09_harness as h

out: dict = {}
SIG = h.SIGMA

# ─── WE9.1 authority ──────────────────────────────────────────────────────
G_bat = h.node_g_sum("battery")                  # 0.25 + 0.05
G_obc_c = h.node_g_sum("obc")                    # 0.6
ea_obc = sum(ea for i, j, ea in h.NET.radiators if h.IDX["obc"] in (i, j))
G_obc_r = 4 * SIG * ea_obc * 288.15 ** 3
G_thr = h.node_g_sum("thruster")
C = dict(zip(h.NAMES, h.CAP))
P = {k: v["power_w"] for k, v in h.HEATERS.items()}
we1 = {
    "battery": {"P": P["battery"], "G": G_bat, "authority_K": P["battery"] / G_bat,
                "C": C["battery"], "tau_s": C["battery"] / G_bat},
    "obc": {"P": P["obc"], "G_cond": G_obc_c, "G_rad": G_obc_r, "G": G_obc_c + G_obc_r,
            "authority_K": P["obc"] / (G_obc_c + G_obc_r), "authority_cond_only_K": P["obc"] / G_obc_c,
            "C": C["obc"], "tau_s": C["obc"] / (G_obc_c + G_obc_r)},
    "thruster": {"P": P["thruster"], "G": G_thr, "authority_K": P["thruster"] / G_thr,
                 "C": C["thruster"], "tau_s": C["thruster"] / G_thr},
}
# Second route: orbit-average network steady state with and without 8 W on the
# battery (cold-season load shed inputs): the whole-network rise is smaller than
# P/G because the +Y panel and the structure warm too.
inp_cold = h.orbit_inputs("tumble", h.BETA_SIM, h.ENV["cold"], 7.7, extraction="sim")
qavg = inp_cold["q"].mean(0)
P0 = np.zeros(h.N)
for k, w in h.LOADS["shed"].items():
    P0[h.IDX[k]] += w
T_off = h.steady_state(qavg, inp_cold["ea"], P0)
P1 = P0.copy(); P1[h.IDX["battery"]] += 8.0
T_on = h.steady_state(qavg, inp_cold["ea"], P1)
P2 = P0.copy(); P2[h.IDX["obc"]] += 4.0
T_on2 = h.steady_state(qavg, inp_cold["ea"], P2)
we1["network_rise_battery_K"] = float(T_on[h.IDX["battery"]] - T_off[h.IDX["battery"]])
we1["network_rise_panel_py_K"] = float(T_on[h.IDX["panel_py"]] - T_off[h.IDX["panel_py"]])
we1["network_rise_obc_K"] = float(T_on2[h.IDX["obc"]] - T_off[h.IDX["obc"]])
we1["network_rise_structure_from_obc_heater_K"] = float(T_on2[h.IDX["structure"]] - T_off[h.IDX["structure"]])
# limiting case: heater on a node whose neighbours are held fixed -> exactly P/G
we1["check_fixed_neighbours_rise_K"] = P["battery"] / G_bat
out["WE9_1"] = we1

# Required heater power vs target (Fig 9.2): P = G (T_target - T_sink_eff),
# T_sink_eff = conductance-weighted neighbour temperature without heater (orbit mean,
# cold-season load shed), and the installed power for a 70 % duty ceiling.
def sink_eff(node: str, T: np.ndarray) -> float:
    i = h.IDX[node]
    num = sum(-h.LG[i, j] * 0 + h.LG[i, j] * T[j] for j in range(h.N) if j != i)
    return float(num / h.node_g_sum(node)) - h.K0


sinks = {"battery": sink_eff("battery", T_off), "obc": sink_eff("obc", T_off)}
targets = np.linspace(-20, 20, 41)
fig92 = {"targets_c": targets.tolist()}
for n, G in (("battery", G_bat), ("obc", G_obc_c + G_obc_r)):
    preq = np.maximum(0.0, G * (targets - sinks[n]))
    fig92[n] = {"sink_c": sinks[n], "G": G, "P_req_w": preq.tolist(),
                "P_installed_70pct_w": (preq / 0.7).tolist()}
out["fig9_2"] = fig92
out["sizing_examples"] = {
    "battery_P_req_for_+5C_W": G_bat * (5.0 - sinks["battery"]),
    "battery_P_installed_70pct_for_+5C_W": G_bat * (5.0 - sinks["battery"]) / 0.7,
    "obc_P_req_for_-10C_W": max(0.0, (G_obc_c + G_obc_r) * (-10.0 - sinks["obc"])),
}

# ─── WE9.2 battery duty in the cold-season load shed, lines ON ───────────
we2 = {}
for conv in ("sim", "physical"):
    for beta in (h.BETA_SIM, -20.8, -31.2):
        r = h.run_case("cold_htr", beta=beta, extraction=conv, orbits=16)
        we2[f"{conv}_beta{beta:g}"] = {"battery_duty": r["duty"]["battery"], "obc_duty": r["duty"]["obc"],
                                       "battery_min": r["min"]["battery"], "battery_max": r["max"]["battery"],
                                       "obc_min": r["min"]["obc"], "obc_mean": r["mean"]["obc"],
                                       "structure_mean": r["mean"]["structure"],
                                       "payload_min": r["min"]["payload"], "payload_mean": r["mean"]["payload"],
                                       "ecl": r["inputs"]["ecl_fraction"]}
we2["sim_engine_duty"] = 0.49
we2["gevs_limit"] = 0.70
out["WE9_2"] = we2

# Trace for Fig 9.1: two orbits of the cold-season load shed (sim convention, beta epoch)
r = h.run_case("cold_htr", extraction="sim", orbits=16, record_all=True)
nph = len(r["inputs"]["u"])
tr = r["trace"][-2 * nph:]
ht = r["htr_trace"][-2 * nph:]
lit = np.tile(r["inputs"]["lit"], 2)
t_min = (np.arange(2 * nph) * r["dt"] / 60.0)
bi = list(h.HEATERS).index("battery")
on = ht[:, bi].astype(int)
# cycle statistics over the last orbit
edges_on = np.where(np.diff(on[-nph:]) == 1)[0]
cycles = len(edges_on)
on_lengths = []
k = 0
seq = on[-nph:]
while k < nph:
    if seq[k]:
        j = k
        while j < nph and seq[j]:
            j += 1
        on_lengths.append((j - k) * r["dt"])
        k = j
    else:
        k += 1
# heater energy per eclipse (battery heater on-time inside eclipse, last orbit)
ecl_mask = ~r["inputs"]["lit"]
e_ecl_wh = float((seq.astype(bool) & ecl_mask).sum() * r["dt"] * 8.0 / 3600.0)
e_orbit_wh = float(seq.sum() * r["dt"] * 8.0 / 3600.0)
# heating and cooling rates near the thermostat band
Tb = tr[:, h.IDX["battery"]]
dTdt = np.gradient(Tb, r["dt"])
out["fig9_1"] = {"t_min": t_min.tolist(), "battery_c": Tb.tolist(), "heater": on.tolist(),
                 "lit": lit.astype(int).tolist(), "panel_py_c": tr[:, h.IDX["panel_py"]].tolist(),
                 "structure_c": tr[:, h.IDX["structure"]].tolist()}
out["thermostat"] = {"cycles_per_orbit": cycles, "on_lengths_s": on_lengths,
                     "heater_energy_eclipse_Wh": e_ecl_wh, "heater_energy_orbit_Wh": e_orbit_wh,
                     "eclipse_share_of_100Wh_pct": e_ecl_wh / 100.0 * 100,
                     "heating_rate_max_K_per_min": float(dTdt.max() * 60),
                     "cooling_rate_max_K_per_min": float(-dTdt.min() * 60),
                     "overshoot_per_60s_sample_K": float(dTdt.max() * 60.0)}

# ─── WE9.3 BPX 6 W integrated heaters vs the configured 8 W ──────────────
we3 = {}
for pw in (8.0, 6.0):
    for conv in ("sim", "physical"):
        rr = h.run_case("cold_htr", beta=-20.8, extraction=conv, orbits=16, heater_power={"battery": pw})
        we3[f"{pw:g}W_{conv}"] = {"authority_K": pw / G_bat, "duty": rr["duty"]["battery"],
                                  "battery_min": rr["min"]["battery"], "battery_mean": rr["mean"]["battery"]}
out["WE9_3"] = we3

# ─── WE9.4 iodine reservoir warm-up (since 2026-12-04; former catalyst-bed case in the text) ───
Cth, Gth, Pth = C["thruster"], G_thr, P["thruster"]
tau_th = Cth / Gth
T_start, T_target, T_hold = 15.0, 80.0, 90.0     # arm interlock 80 C; thermostat 85/95 C (tcs.yaml, prop.yaml)
t_closed = -tau_th * math.log(1 - (T_target - T_start) / (Pth / Gth))
# numerical: reservoir + prop module (prop node free, coupled to structure and -X panel held at +10 C)
Cp = C["prop"]
G_ps = h.node_g_sum("prop") - Gth          # prop-structure 0.4 + prop-(-X panel) 1.0 W/K (tcs.yaml)
def rhs(t, y):
    Tt, Tp = y
    return [(Pth - Gth * (Tt - Tp)) / Cth, (Gth * (Tt - Tp) - G_ps * (Tp - 10.0)) / Cp]
sol = solve_ivp(rhs, (0, 4000), [T_start, 10.0], max_step=1.0, dense_output=True,
                events=lambda t, y: y[0] - T_target)
t_num = float(sol.t_events[0][0])
tt = np.linspace(0, 3600, 361)
out["WE9_4"] = {"tau_s": tau_th, "authority_K": Pth / Gth, "t_80_closed_s": t_closed,
                "t_80_closed_min": t_closed / 60, "t_80_two_node_s": t_num, "G_prop_out": G_ps,
                "t_80_from_0C_s": -tau_th * math.log(1 - (T_target - 0.0) / (Pth / Gth)),
                "t_80_from_-10C_s": -tau_th * math.log(1 - (T_target + 10.0) / (Pth / Gth)),
                "prop_rise_at_80_K": float(sol.sol(t_num)[1] - 10.0),
                "hold_W_at_90C_prop10": Gth * (T_hold - 10), "hold_duty_at_90C_prop10": Gth * (T_hold - 10) / Pth,
                "energy_to_80_Wh": Pth * t_closed / 3600,
                "fig_t_s": tt.tolist(),
                "fig_T_closed": (T_start + Pth / Gth * (1 - np.exp(-tt / tau_th))).tolist(),
                "fig_T_num": sol.sol(tt)[0].tolist()}

# ─── Stuck-on battery heater (problem 4) ─────────────────────────────────
st = {}
for case in ("nominal_nocooler", "hot"):
    base = h.run_case(case, extraction="sim", orbits=14)
    rr = h.run_case(case, extraction="sim", orbits=14, stuck_on=("battery",), record_all=True,
                    T0=base["T_end"])
    Tb = rr["trace"][:, h.IDX["battery"]]
    def first(th):
        k = np.argmax(Tb >= th)
        return float(k * rr["dt"]) if Tb[k] >= th else None
    st[case] = {"start_c": float(Tb[0]), "final_mean_c": rr["mean"]["battery"], "final_max_c": rr["max"]["battery"],
                "t_to_40C_s": first(40.0), "t_to_45C_s": first(45.0)}
# hand estimate of the initial heating rate: 8 W into 540 J/K
st["initial_rate_K_per_min"] = 8.0 / C["battery"] * 60
out["stuck_on"] = st

# ─── Open-circuit heater: battery in the cold-season shed, lines ON ──────
oc = h.run_case("cold_htr", beta=-20.8, extraction="sim", orbits=16, open_circuit=("battery",))
out["open_circuit"] = {"battery_mean": oc["mean"]["battery"], "battery_min": oc["min"]["battery"],
                       "commanded_duty": oc["duty"]["battery"]}

# ─── Load-shed duty limits (S2-DR-91) ────────────────────────────────────
dl = {}
for lim in (100.0, 50.0, 30.0, 10.0, 0.0):
    rr = h.run_case("cold_htr", beta=-20.8, extraction="sim", orbits=16,
                    duty_limit={"battery": lim, "obc": lim})
    dl[f"{lim:g}"] = {"battery_min": rr["min"]["battery"], "battery_mean": rr["mean"]["battery"],
                      "duty": rr["duty"]["battery"]}
out["duty_limits"] = dl

# ─── Problems ─────────────────────────────────────────────────────────────
ecl_min = float((~r["inputs"]["lit"]).sum() * r["dt"] / 60)
f91 = out["fig9_1"]
out["text_checks"] = {
    "voltage_derating_24V": (24.0 / 28.8) ** 2,
    "eclipse_minutes_fig_case": ecl_min,
    "heater_on_minutes_in_eclipse": e_ecl_wh / 8.0 * 60,
    "shed_eclipse_drain_Wh": 7.7 * ecl_min / 60,
    "hand_duty_fixed_sink": 0.30 * (float(np.mean(f91["battery_c"])) - sinks["battery"]) / 8.0,
    "hand_power_fixed_sink_W": 0.30 * (float(np.mean(f91["battery_c"])) - sinks["battery"]),
    "band_lowering_3K_W": 0.30 * 3, "band_lowering_3K_duty_pp": 0.30 * 3 / 8 * 100,
    "panel_py_range_c": [min(f91["panel_py_c"]), max(f91["panel_py_c"])],
    "structure_range_c": [min(f91["structure_c"]), max(f91["structure_c"])],
    "battery_mean_fig_case": float(np.mean(f91["battery_c"])),
}
out["problems"] = {
    "P1_P_req_W": 0.2 * (-10 - (-30)), "P1_installed_70pct_W": 0.2 * 20 / 0.7,
    "P2_hysteresis_min_K": 2 * 0.5 + (out["thermostat"]["heating_rate_max_K_per_min"]
                                      + out["thermostat"]["cooling_rate_max_K_per_min"]) * 1.0,
    "P4_hand_minutes": (45.0 - st["hot"]["start_c"]) / (8.0 / C["battery"] * 60),
    "P5_after_one_tau_c": -12 + 17 * math.exp(-1),
    "P8_P_for_15min_from_-10_W": 200 * G_thr / (1 - math.exp(-900 / tau_th)),
    "P8_t190_from_-10_min": -tau_th * math.log(1 - 200.0 / (Pth / Gth)) / 60,
    "P3_eclipse_energy_Wh": e_ecl_wh, "P3_share_pct": e_ecl_wh,
    "P4_t45_nominal_min": (st["nominal_nocooler"]["t_to_45C_s"] or float("nan")) / 60,
    "P4_t45_hot_min": (st["hot"]["t_to_45C_s"] or float("nan")) / 60,
}

json_path = h.HERE / "ch09_heater_duty.json"
json_path.write_text(json.dumps(out, indent=1, default=float))
w = out
def _strip(o):
    if isinstance(o, dict):
        return {k: _strip(v) for k, v in o.items() if not str(k).startswith("fig")}
    return o
print(json.dumps(_strip({k: v for k, v in w.items() if not k.startswith("fig")}), indent=1, default=float))
