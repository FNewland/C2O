#!/usr/bin/env python3
"""D4 Chapter 10 -- derating and part-stress analysis on the EOSAT-1 unregulated bus.

Inputs (configs)
  eps.yaml        battery.soc_100_v 33.6, soc_0_v 24.0, voltage_nom 28.8; unit powers
  simulation.yaml eps.bus_protection (ov_v 34.0 ...), line_power_w, load_shed.levels_v,
                  overcurrent.thresholds_a
  tcs.yaml        heaters[battery].power_w 8.0; OBC warning/alarm bands
Published derating rules (read 2026-12-01)
  EEE-INST-002 Table 4 (C1): ceramic CCR/CKS/CKR/CDR 0.60 to 110 C ambient; solid tantalum 0.50 to
     70 C, 0.30 at 110 C (linear between); applies to DC + peak AC ripple.
  EEE-INST-002 Table 4 (M3): linear microcircuit supply/input voltage 0.8; Tj <= 110 C or Tjmax-40.
  EEE-INST-002 Table 4 (S1): transistors power 0.60, current 0.75, voltage 0.75; MOSFET VGS 0.60,
     VDS 0.75; Tj <= 125 C or Tjmax-40.
  EEE-INST-002 Table 4 (R2): RM chip resistor power 0.6 to T1 = 70 C, zero at T2 = 118 C.
  ECSS-Q-ST-30-11C Rev.2 Table 6-1: ceramic 60 % to 85 C case, linear to 40 % at 110 C.
  ECSS-Q-ST-30-11C Rev.2 Table 6-30: chip resistor power 50 % to 85 C case, zero at 125 C; V 80 %.
  ECSS-Q-ST-30-11C Rev.2 Table 6-36: FET VDS 80 %, VGS 75 %, ID 75 %, PD 65 %, Tj 110 C or Tjmax-40.
  Product pages (TI, Frontgrade Gaisler): INA226-Q1 CM max 36 V; INA228-Q1 85 V; INA901-SP 65 V;
     CSD19534Q5A VDS 100 V, RDS(on) max 15.1 mohm at VGS 10 V; GR712RC 1.5 W at 80 MHz.
Assumptions: A10-1 theta(junction-to-unit) 20 K/W for the GR712RC on the OBC board;
             A10-2 GR712RC Tjmax 150 C (to be read from the data sheet);
             A10-3 heaters resistive, rated 8.0 W at 28.8 V nominal; electronic loads constant power.
Run: python3 analysis/ch10_derating.py [--json]
"""
from __future__ import annotations
import json, math, sys
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CFG = ROOT / "sim" / "configs" / "eosat1"
eps = yaml.safe_load((CFG / "subsystems" / "eps.yaml").read_text(encoding="utf-8"))
tcs = yaml.safe_load((CFG / "subsystems" / "tcs.yaml").read_text(encoding="utf-8"))
sim = yaml.safe_load((CFG / "simulation.yaml").read_text(encoding="utf-8"))["eps"]
R = {}
STD_V = [6.3, 10, 16, 25, 35, 50, 63, 100, 200, 250, 500]

# ---- bus envelope -------------------------------------------------------------------------
bp = sim["bus_protection"]
v_hi = max(eps["battery"]["soc_100_v"], bp["ov_v"])
v_lo = eps["battery"]["soc_0_v"]
v_nom = eps["battery"]["voltage_nom"]
R["bus_v_max"] = v_hi; R["bus_v_min"] = v_lo; R["bus_v_nom"] = v_nom
R["ocv_slope_V_per_pct_soc"] = round((eps["battery"]["soc_100_v"] - v_lo) / 100.0, 4)

# ---- (a) ceramic capacitor: EEE-INST-002 vs ECSS ------------------------------------------
def next_std(v):
    return min(s for s in STD_V if s >= v - 1e-9)
def ecss_ceramic(tc):
    if tc <= 85: return 0.60
    if tc <= 110: return 0.60 - 0.20 * (tc - 85) / 25.0
    return 0.0
def eee_tantalum(ta):
    if ta <= 70: return 0.50
    if ta <= 110: return 0.50 - 0.20 * (ta - 70) / 40.0
    return 0.0
vmin_eee = v_hi / 0.60
R["cap_min_rating_eee_V"] = round(vmin_eee, 1)
R["cap_selected_V"] = next_std(vmin_eee)
R["cap_stress_ratio"] = round(v_hi / R["cap_selected_V"], 2)
R["cap_allowed_V_at_63"] = round(0.60 * R["cap_selected_V"], 1)
for tc in (60.0, 85.0, 95.0, 105.0):
    lr = ecss_ceramic(tc)
    R[f"cap_ecss_ratio_{tc:.0f}C"] = round(lr, 3)
    R[f"cap_ecss_min_rating_{tc:.0f}C_V"] = round(v_hi / lr, 1)
    R[f"cap_ecss_selected_{tc:.0f}C_V"] = next_std(v_hi / lr)
obc_hot = tcs["event_thresholds"]["temperature_alarm"]["obc"][1]
R["tantalum_ratio_at_obc_alarm_hot"] = eee_tantalum(obc_hot)
R["tantalum_min_rating_V"] = round(v_hi / eee_tantalum(obc_hot), 1)

# ---- current/voltage monitors on the bus (input common-mode, linear 0.8) -----------------
mon = {"INA226-Q1": 36.0, "INA228-Q1": 85.0, "INA901-SP": 65.0}
for k, vr in mon.items():
    R[f"{k}_cm_stress"] = round(v_hi / vr, 3)
    R[f"{k}_allowed_V"] = round(0.8 * vr, 1)
    R[f"{k}_pass"] = v_hi <= 0.8 * vr

# ---- (b) junction temperature of the OBC processor ---------------------------------------
P_cpu = 1.5; theta = 20.0; tjmax = 150.0                     # A10-1, A10-2
warn_hi = tcs["event_thresholds"]["temperature_warning"]["obc"][1]
alarm_hi = tcs["event_thresholds"]["temperature_alarm"]["obc"][1]
tj_lim_ecss = min(110.0, tjmax - 40.0)
tj_lim_eee = min(110.0, tjmax - 40.0, 0.8 * tjmax)
R["tj_limit_ecss_C"] = tj_lim_ecss; R["tj_limit_eee_C"] = tj_lim_eee
for name, tu in (("warning", warn_hi), ("alarm", alarm_hi), ("fdir_safe", 65.0)):
    R[f"tj_at_obc_{name}_C"] = tu + P_cpu * theta
R["theta_max_allowed_K_per_W"] = round((tj_lim_ecss - alarm_hi) / P_cpu, 1)
R["tj_margin_at_alarm_K"] = tj_lim_ecss - (alarm_hi + P_cpu * theta)

# ---- (c) battery heater circuit -----------------------------------------------------------
p_htr = tcs["heaters"][0]["power_w"]
r_htr = v_nom ** 2 / p_htr
i_hi = v_hi / r_htr
R["htr_R_ohm"] = round(r_htr, 2)
R["htr_I_nom_A"] = round(v_nom / r_htr, 3)
R["htr_I_max_A"] = round(i_hi, 3)
R["htr_P_max_W"] = round(v_hi ** 2 / r_htr, 2)
trip = sim["overcurrent"]["thresholds_a"]["htr_bat"]
R["htr_trip_A"] = trip
R["htr_trip_margin_ratio"] = round(trip / i_hi, 2)
vds, rds = 100.0, 0.0151
R["mosfet_vds_stress"] = round(v_hi / vds, 2)
R["mosfet_vds_limit_eee"] = 0.75; R["mosfet_vds_limit_ecss"] = 0.80
R["mosfet_conduction_loss_mW"] = round(i_hi ** 2 * rds * 1e3, 2)

# ---- worst-case line current vs overcurrent trip (all nine lines) ------------------------
power = {"obc": eps["obc_power_w"], "ttc_rx": eps["transponder_rx_power_w"],
         "ttc_tx": eps["transponder_hi_power_w"], "payload": eps["payload_power_w"],
         "fpa_cooler": eps["fpa_cooler_power_w"], "htr_bat": sim["line_power_w"]["htr_bat"],
         "htr_obc": sim["line_power_w"]["htr_obc"], "aocs_wheels": sim["line_power_w"]["aocs_wheels"],
         "prop": sim["line_power_w"]["prop"]}
resistive = {"htr_bat", "htr_obc"}
shed = sim["load_shed"]["levels_v"]
lines = []
for ln, p in power.items():
    t = sim["overcurrent"]["thresholds_a"][ln]
    if ln in resistive:
        vw = v_hi; i = p / v_nom ** 2 * v_hi          # I = V / R, R = Vnom^2 / P
    else:
        vw = shed.get(ln, v_lo); i = p / vw
    nom = p / 28.0
    lines.append({"line": ln, "P_W": p, "V_worst": vw, "I_worst_A": round(i, 3), "trip_A": t,
                  "trip_over_worst": round(t / i, 2), "trip_over_nominal_28V": round(t / nom, 2)})
R["line_currents"] = lines
R["min_trip_margin_line"] = min(lines, key=lambda d: d["trip_over_worst"])["line"]
R["min_trip_margin"] = min(d["trip_over_worst"] for d in lines)


# ---- unit-level rating: stated input range of bought units against the bus (15 Dec 2026) ---
# Thruster 12-28 V: ThrustMe NPT30-I2 product sheet, 2021 (to be confirmed against the current datasheet).
# S-band transceiver 11-28 V: eps.yaml comment on the reference part (to be confirmed against the datasheet).
# Owner ruling: both are taught as design-review findings (D4-DR-17, D4-DR-18); no design fix.
slope = (eps["battery"]["soc_100_v"] - v_lo) / 100.0
unit_ranges = {"prop": (12.0, 28.0), "ttc_tx": (11.0, 28.0)}
unit_rating = []
for ln, (umin, umax) in unit_ranges.items():
    unit_rating.append({"line": ln, "unit_min_V": umin, "unit_max_V": umax, "bus_max_V": v_hi,
                        "stress_ratio_at_ov_flag": round(v_hi / umax, 3),
                        "stress_ratio_at_full_charge": round(eps["battery"]["soc_100_v"] / umax, 3),
                        "stress_ratio_at_nominal": round(v_nom / umax, 3),
                        "line_closed_above_V": shed[ln],
                        "soc_at_unit_max_pct": round((umax - v_lo) / slope, 1),
                        "soc_line_closed_pct": round((shed[ln] - v_lo) / slope, 1)})
R["unit_input_range"] = unit_rating


# ---- problem values ----------------------------------------------------------------------
i_cool = eps["fpa_cooler_power_w"] / shed["fpa_cooler"]
R["p10_2_cooler_I_A"] = round(i_cool, 3)
R["p10_2_cooler_mosfet_loss_mW"] = round(i_cool ** 2 * rds * 1e3, 1)
R["p10_2_cooler_vds_stress"] = round(v_hi / vds, 2)
tjmax2 = 125.0
lim2 = min(110.0, tjmax2 - 40.0)
R["p10_8_htr_trip_voltage_V"] = round(trip * r_htr, 1)
R["p10_7_tj_limit_if_tjmax125_C"] = lim2
R["p10_7_margin_if_tjmax125_K"] = lim2 - (alarm_hi + P_cpu * theta)
R["p10_7_theta_max_if_tjmax125"] = round((lim2 - alarm_hi) / P_cpu, 1)

if __name__ == "__main__":
    if "--json" in sys.argv:
        print(json.dumps(R, indent=1))
    else:
        for k, v in R.items():
            if k in ("line_currents", "unit_input_range"):
                for d in v: print("  ", d)
            else:
                print(f"{k}: {v}")
