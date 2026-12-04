#!/usr/bin/env python3
"""V2 Chapter 8 -- the EOSAT-1 battery from final charge to the first hours in orbit.

Computes:
  A  Storage drain between final charge and separation (self-discharge plus
     protection-circuit quiescent current; assumptions tagged) and the final
     charge needed to separate at the simulator's 90 % SoC.
  B  The LEOP energy clock: SoC through the first six hours after separation
     for the simulator sequence (all off during the 1800 s timer, X9) and the
     manual sequence (OBC + receiver on at separation), with and without sun,
     using the stowed body cells in a uniform tumble and the BPX charge
     efficiency.  Closed-form checks of the orbit-average balance.
  C  Attitude models for the stowed generation: uniform tumble and flat spin
     about each body axis, analytic spin-averaged area vs Sun angle, checked
     by Monte Carlo; break-even area and the fraction of Sun directions that
     are power-negative.
  D  Numerical answers to the chapter problems.
Run: python3 ch08_battery.py [--json ch08_results.json]
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"


def load(rel):
    with open(CFG / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


eps = load("subsystems/eps.yaml")
ttc = load("subsystems/ttc.yaml")
sim = load("simulation.yaml")
orbit = load("orbit.yaml")
R = {}


def rec(k, v, unit="", note=""):
    R[k] = {"value": v, "unit": unit, "note": note}


bat = eps["battery"]
CAP = bat["capacity_wh"]
VNOM = bat["voltage_nom"]
AH = CAP / VNOM
ETA_C = bat["charge_efficiency"]
TAPER = bat["cv_taper_start_soc_pct"]
SOC_SEP = sim["eps"]["initial"]["soc_pct"]
SOC_UV = (sim["eps"]["bus_protection"]["uv_v"] - bat["soc_0_v"]) / (bat["soc_100_v"] - bat["soc_0_v"]) * 100
rec("const.capacity_Ah", round(AH, 2), "Ah")
rec("const.SoC_UV", round(SOC_UV, 1), "%")

# ---------------------------------------------------------------- A storage
SELF = 1.0          # [ASSUMPTION A8-1] self-discharge, % SoC per 30.44-day month at 20 degC
IQ = 20e-6          # [ASSUMPTION A8-2] protection-circuit quiescent current, A
DAYS = 60           # X5 maximum storage, final charge to separation


def drain(days, self_pct=SELF, iq=IQ):
    return self_pct * days / 30.44 + iq * 24 * days / AH * 100


d60 = drain(DAYS)
rec("A.drain_self_60d", round(SELF * DAYS / 30.44, 2), "% SoC")
rec("A.drain_quiescent_60d", round(IQ * 24 * DAYS / AH * 100, 2), "% SoC")
rec("A.drain_total_60d", round(d60, 2), "% SoC", "X5 allows <= 3 %")
rec("A.final_charge_for_90_at_sep", round(SOC_SEP + d60, 1), "%")
rec("A.SoC_at_sep_if_charged_90", round(90 - d60, 1), "%")
rec("A.drain_45d_RPUG_scenarioA", round(drain(45), 2), "% SoC", "RPUG App. D scenario A: 45 days after encapsulation")
# check: quiescent alone in Wh
rec("A.check.quiescent_Wh_60d", round(IQ * 24 * DAYS * VNOM, 3), "Wh")

# ---------------------------------------------------------------- B LEOP clock
K = (1361 * eps["cell_efficiency"] * eps["array_losses"]["inherent_degradation"]
     * (1 + eps["array_losses"]["temp_coeff_per_c"] * (eps["array_losses"]["array_temp_sunlit_c"]
                                                     - eps["array_losses"]["temp_ref_c"]))
     * 0.97 * eps["array_losses"]["harness_efficiency"])
sp = eps["solar_panels"]
faces = {"px": sp["px_area_m2"], "mx": sp["mx_area_m2"], "py": sp["py_area_m2"],
         "my": sp["my_area_m2"], "pz": sp["pz_area_m2"], "mz": sp["mz_area_m2"]}
A_BODY = sum(faces.values())
F_ECL = 0.372                       # O1 NUMBER_LOG worst case (longest eclipse)
F_SUN = 1 - F_ECL
T_ORB = 1440 / float(orbit["tle_line2"][52:63])   # min
T_ECL = F_ECL * T_ORB
L_TIMER_MANUAL = eps["obc_power_w"] + eps["transponder_rx_power_w"]      # 7.5 W
L_BEACON = L_TIMER_MANUAL + ttc["beacon"]["dc_power_w"]                  # 9.3 W
T_TIMER = sim["phases"]["separation_timer_s"] / 60
P_SUN = K * A_BODY / 4
rec("B.K", round(K, 1), "W/m^2")
rec("B.orbit_period", round(T_ORB, 2), "min")
rec("B.eclipse_duration", round(T_ECL, 2), "min")
rec("B.P_sunlit_uniform_tumble", round(P_SUN, 2), "W", "K A/4")
rec("B.load_timer_manual", L_TIMER_MANUAL, "W")
rec("B.load_beacon", L_BEACON, "W")
bal_noeff = F_SUN * P_SUN - L_BEACON
bal_eff = F_SUN * ETA_C * (P_SUN - L_BEACON) - F_ECL * L_BEACON
rec("B.balance_no_eff", round(bal_noeff, 2), "W", "H3e")
rec("B.balance_with_charge_eff", round(bal_eff, 2), "W", f"charge efficiency {ETA_C}")


def soc_trace(sun, manual, hours=6.0, dt=10.0, sun_phase0=0.0, soc0=SOC_SEP, load_after=L_BEACON,
              area=A_BODY / 4):
    """SoC [%] at dt steps.  sun: bool; sun_phase0 = orbit fraction at separation
    (0 = start of the sunlit arc).  Loads: timer phase then beacon config."""
    n = int(hours * 3600 / dt) + 1
    t = np.arange(n) * dt
    soc = np.empty(n)
    e = soc0 / 100 * CAP
    for i, ti in enumerate(t):
        soc[i] = e / CAP * 100
        tm = ti / 60
        load = (L_TIMER_MANUAL if manual else 0.0) if tm < T_TIMER else load_after
        ph = (sun_phase0 + tm / T_ORB) % 1.0
        gen = K * area if (sun and ph < F_SUN) else 0.0
        net = gen - load
        if net > 0:   # CV taper: charge power falls linearly to 0 between 90 % and 100 % SoC
            soc_now = e / CAP * 100
            taper = 1.0 if soc_now < TAPER else max(0.0, (100 - soc_now) / (100 - TAPER))
            net = net * ETA_C * taper
        de = net * dt / 3600
        e = min(CAP, e + de)
    return t, soc


traces = {}
for sun in (True, False):
    for manual in (False, True):
        t, s = soc_trace(sun, manual)
        key = f"{'sun' if sun else 'dark'}_{'manual' if manual else 'sim'}"
        traces[key] = s
        rec(f"B.SoC_6h[{key}]", round(float(s[-1]), 1), "%")
        rec(f"B.SoC_timer_end[{key}]", round(float(s[int(T_TIMER * 60 / 10)]), 2), "%")
t, s = soc_trace(True, False, area=0.060 * 0 + (0.030 + 0.030 + 0.018) / math.pi)
traces["sun_sim_xspin_perp"] = s
rec("B.SoC_6h[sun_sim_xspin_perp]", round(float(s[-1]), 1), "%", "flat spin about X, Sun perpendicular")
# closed-form checks
rec("B.check.timer_manual_drop", round(L_TIMER_MANUAL * T_TIMER / 60 / CAP * 100, 2), "% SoC", "7.5 W x 0.5 h")
rec("B.check.dark_sim_6h", round(SOC_SEP - L_BEACON * (6 - T_TIMER / 60) / CAP * 100, 1), "%")
rec("B.endurance_dark_from_timer_end", round((SOC_SEP - SOC_UV) * CAP / 100 / L_BEACON, 2), "h", "H3f")
# separation SoC if X5 final charge 90 % and 60 d storage
soc_sep_low = 90 - d60
rec("B.endurance_dark_from_low_sep", round((soc_sep_low - SOC_UV) * CAP / 100 / L_BEACON, 2), "h")
R["_traces"] = {"t_s": t.tolist()[::6], **{k: v.tolist()[::6] for k, v in traces.items()}}

# ---------------------------------------------------------------- C attitude models
ROT = 0.060 + 0.060 + 0.030 + 0.030      # unused helper


def spin_area(axis, theta):
    """Spin-averaged cell area with spin axis = body axis, Sun at angle theta
    from the +axis direction."""
    c, s = math.cos(theta), math.sin(theta)
    pos, neg = {"x": ("px", "mx"), "y": ("py", "my"), "z": ("pz", "mz")}[axis]
    a_axis = faces[pos] * max(c, 0) + faces[neg] * max(-c, 0)
    a_rot = sum(v for f, v in faces.items() if f not in (pos, neg)) * s / math.pi
    return a_axis + a_rot


A_BE = L_BEACON * (1 + F_ECL / (F_SUN * ETA_C)) / K
rec("C.breakeven_area", round(A_BE, 4), "m^2", "orbit-average balance zero with charge efficiency")
rec("C.uniform_area", round(A_BODY / 4, 4), "m^2")
th = np.linspace(0, math.pi, 1801)
w = np.sin(th)          # uniform distribution of spin-axis direction
curves = {}
for ax in "xyz":
    a = np.array([spin_area(ax, x) for x in th])
    curves[ax] = a
    mean = float(np.trapezoid(a * w, th) / np.trapezoid(w, th))
    neg = float(np.trapezoid((a < A_BE) * w, th) / np.trapezoid(w, th))
    rec(f"C.mean_area[{ax}]", round(mean, 4), "m^2", "check: = A/4")
    rec(f"C.min_area[{ax}]", round(float(a.min()), 4), "m^2", f"at {math.degrees(th[a.argmin()]):.0f} deg")
    rec(f"C.max_area[{ax}]", round(float(a.max()), 4), "m^2")
    rec(f"C.frac_power_negative[{ax}]", round(neg, 3), "-")
    amin = float(a.min())
    bal = F_SUN * ETA_C * max(K * amin - L_BEACON, 0) + F_SUN * min(K * amin - L_BEACON, 0) - F_ECL * L_BEACON
    rec(f"C.worst_balance[{ax}]", round(bal, 2), "W")
    rec(f"C.worst_endurance[{ax}]", round((SOC_SEP - SOC_UV) * CAP / 100 / -bal, 2), "h", "from 90 % to UV")
R["_curves"] = {"theta_deg": np.degrees(th).tolist()[::10], **{k: v.tolist()[::10] for k, v in curves.items()}}
# Monte Carlo check of the X-spin curve at 45 deg and of the uniform tumble
rng = np.random.default_rng(8)
phi = rng.uniform(0, 2 * math.pi, 400000)
th0 = math.radians(45)
sx, sy, sz = math.cos(th0) * np.ones_like(phi), math.sin(th0) * np.cos(phi), math.sin(th0) * np.sin(phi)
proj = (faces["px"] * np.clip(sx, 0, None) + faces["mx"] * np.clip(-sx, 0, None)
        + faces["py"] * np.clip(sy, 0, None) + faces["my"] * np.clip(-sy, 0, None)
        + faces["pz"] * np.clip(sz, 0, None) + faces["mz"] * np.clip(-sz, 0, None))
rec("C.check.MC_xspin_45deg", round(float(proj.mean()), 4), "m^2", f"analytic {spin_area('x', th0):.4f}")
# major axis of a uniform box 100 x 226 x 366 mm (X smallest -> largest inertia)
dims = np.array([0.100, 0.226, 0.366])
I = np.array([dims[1] ** 2 + dims[2] ** 2, dims[0] ** 2 + dims[2] ** 2, dims[0] ** 2 + dims[1] ** 2]) / 12
rec("C.box_inertia_ratio", [round(float(x / I.max()), 3) for x in I], "-", "X is the major axis")

# ---------------------------------------------------------------- D problems
rec("P8.1.drain_90d", round(drain(90), 2), "% SoC")
rec("P8.1.SoC_after_90d_from_90", round(90 - drain(90), 1), "%")
rec("P8.1.split_self_quiescent", [round(SELF * 90 / 30.44, 2), round(IQ * 24 * 90 / AH * 100, 2)], "% SoC")
e90 = (90 - drain(90) - SOC_UV) * CAP / 100 / L_BEACON
rec("P8.1.endurance", round(e90, 2), "h")
rec("P8.1.endurance_loss", round((SOC_SEP - SOC_UV) * CAP / 100 / L_BEACON - e90, 2), "h")
rec("P8.8.sep_SoC_from_100", round(100 - d60, 1), "%")
e100 = (100 - d60 - SOC_UV) * CAP / 100 / L_BEACON
rec("P8.8.endurance_from_100", round(e100, 2), "h")
rec("P8.8.endurance_gain", round(e100 - (SOC_SEP - SOC_UV) * CAP / 100 / L_BEACON, 2), "h")
rec("P8.8.stored_energy_at_close_out", [round(SOC_SEP + d60, 1), 100.0], "Wh")
rec("A.endurance_per_3pct", round(3 * CAP / 100 / L_BEACON, 2), "h")
rec("A.short_circuit_current", round(VNOM / bat["internal_r_ohm"]), "A", "28.8 V / 0.05 ohm")
rec("P8.2.cell_Wh", round(AH * 3.6, 1), "Wh", "3.6 V nominal 18650")
rec("P8.2.pack_Wh_two_packs", 2 * CAP, "Wh")
rec("P8.3.cell_V_window", [bat["soc_0_v"] / 8, bat["soc_100_v"] / 8], "V")
rec("P8.3.cell_V_at_UV", round(sim["eps"]["bus_protection"]["uv_v"] / 8, 3), "V")
# P8.4 separation at eclipse entry
e_man = L_TIMER_MANUAL * T_TIMER / 60 + L_BEACON * (T_ECL - T_TIMER) / 60
e_sim = L_BEACON * (T_ECL - T_TIMER) / 60
rec("P8.4.SoC_first_sun_manual", round(SOC_SEP - e_man / CAP * 100, 2), "%")
rec("P8.4.SoC_first_sun_sim", round(SOC_SEP - e_sim / CAP * 100, 2), "%")
_, s_ecl = soc_trace(True, True, hours=1.0, dt=1.0, sun_phase0=F_SUN)
rec("P8.4.check_trace_manual", round(float(s_ecl[int(T_ECL * 60)]), 2), "%")
# P8.5 S-band pass: 10 TCs at 60 s spacing, 300 s hold, LOW tier 5 W DC
t_on = 9 * 60 + sim["ttc"]["auto_tx_hold_s"]
rec("P8.5.TX_on_time", t_on, "s")
rec("P8.5.energy", round(eps["transponder_power_w"] * t_on / 3600, 2), "Wh")
rec("P8.5.SoC_cost", round(eps["transponder_power_w"] * t_on / 3600 / CAP * 100, 2), "% SoC")
# P8.6 wing deployment, 2 A for 30 s at 28.8 V per wing
e_w = 2.0 * VNOM * eps["solar_panels"]["wing_deploy_time_s"]
rec("P8.6.energy_per_wing", round(e_w), "J")
rec("P8.6.SoC_both_wings", round(2 * e_w / 3600 / CAP * 100, 2), "% SoC")
# P8.7 X-spin, Sun perpendicular
rec("P8.7.P_sunlit_xspin_perp", round(K * spin_area("x", math.pi / 2), 2), "W")
rec("P8.7.sunlit_deficit", round(L_BEACON - K * spin_area("x", math.pi / 2), 2), "W")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    a = ap.parse_args()
    for k, v in R.items():
        if k.startswith("_"):
            continue
        print(f"{k:<38} {v['value']!s:>22} {v['unit']:<8} {v['note']}")
    if a.json:
        Path(a.json).write_text(json.dumps(R, indent=1))


if __name__ == "__main__":
    main()
