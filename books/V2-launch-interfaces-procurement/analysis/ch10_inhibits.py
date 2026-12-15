#!/usr/bin/env python3
"""V2 Ch 10 -- inhibits, switches and timers: every number of the chapter.

1. Minimal cut sets of the EOSAT-1 hazard paths (RF, deployables, iodine
   thruster heating and firing) for the X2 architecture, as written and with
   the array-path correction, by exhaustive search over failure events (small
   n, exact). The valve paths of the former monopropellant module (X4) are
   kept for comparison.
2. Separation timeline against [CDS14] 2.4.4/2.4.5 and [SXRPUG] 3.3.4 and
   4.1.7.3 (Table 4-10, interpolated), current design and X8, with timer
   tolerance.
3. Switch debounce window against dispenser ejection time.
4. Quiescent drain allowed through the dispenser period (RTC, X5).
5. The 7-day propulsion rule against the NOMINAL declaration (manual 09_leop).

Inputs: sim/configs/eosat1/simulation.yaml phases.separation_timer_s;
subsystems/prop.yaml (propellant, vapour fit, interlocks, heater, arm window);
subsystems/ttc.yaml (eirp_dbw, sc_gain_dbi, pa_*_power_w, beacon.rf_power_w,
dl_freq_mhz, tm_rate_tiers); subsystems/eps.yaml battery capacity;
manual/09_leop.md section 3.1 state durations (30 s, 60 s, 10 s).
Assumptions: A5 ejection 1.5 m/s; A10 contact bounce <= 10 ms; A11 hardware
timer tolerance cases 0.1, 1, 2, 5 %; X5 3 % SoC over 60 days.
Run: python3 ch10_inhibits.py [--json out.json]
"""
import argparse
import itertools
import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"
sim = yaml.safe_load(open(CFG / "simulation.yaml", encoding="utf-8"))
ttc = yaml.safe_load(open(CFG / "subsystems" / "ttc.yaml", encoding="utf-8"))
eps = yaml.safe_load(open(CFG / "subsystems" / "eps.yaml", encoding="utf-8"))

R = {}


def rec(k, v, unit, note=""):
    R[k] = {"value": v, "unit": unit, "note": note}


# =============================================================== 1. cut sets
def min_cut_sets(events, release):
    """All minimal sets of events that make release(set) True."""
    cuts = []
    for k in range(1, len(events) + 1):
        for combo in itertools.combinations(events, k):
            s = set(combo)
            if any(c <= s for c in cuts):
                continue
            if release(s):
                cuts.append(s)
    return cuts


def summarise(name, events, release, note):
    cuts = min_cut_sets(events, release)
    kmin = min(len(c) for c in cuts)
    rec(f"cut[{name}].min_order", kmin, "events", note)
    rec(f"cut[{name}].fault_tolerance", kmin - 1, "failures", "min order - 1")
    rec(f"cut[{name}].n_min_cuts", len(cuts), "sets", "")
    rec(f"cut[{name}].lowest_order_sets",
        sorted(sorted(c) for c in cuts if len(c) == kmin), "-", "")
    return cuts


# Events (a failure, or an intended action that is out of sequence):
#  SWA, SWB, SWC  separation switch fails closed (or is released early)
#  RBF            RBF pin absent (ground only; removed at close-out -> not a flight inhibit)
#  LIGHT          body cells illuminated (clean room, open access window)
#  PA_SW          beacon PA enable switch fails on / commanded on by software
#  BW_ANT         antenna burn-wire FET fails on / commanded
#  PROP_LINE      PCDU prop line switch fails on / commanded
#  LATCH_CMD      latch-valve driver opens latch (both branches share one driver command)
#  FCV_CMD        flow-control-valve driver opens FCV
#  LA_SEAT, LB_SEAT, FCV_SEAT  valve seat leaks (mechanical)


def bus_powered(s, array_inhibited):
    batt = {"SWA", "SWB", "SWC"} <= s
    arr = "LIGHT" in s and ({"SWA", "SWB", "SWC"} <= s if array_inhibited else True)
    return batt or arr


# RF: beacon radiates if bus powered and PA enabled. Flight count: switches only
# (the PA enable is software-commanded, so not counted as an independent inhibit).
for tag, arr_inh in (("as_written", False), ("corrected", True)):
    ev = ["SWA", "SWB", "SWC", "LIGHT", "PA_SW"]
    summarise(f"RF_{tag}", ev, lambda s, a=arr_inh: bus_powered(s, a) and "PA_SW" in s,
              "RF path, PA switch included as an event")
    # inhibit count per CDS 2.3.7: physical devices between source and hazard,
    # timer and software-commanded switches excluded -> treat PA_SW as always on
    summarise(f"RF_{tag}_CDScount", ["SWA", "SWB", "SWC", "LIGHT"],
              lambda s, a=arr_inh: bus_powered(s, a),
              "PA switch assumed commanded on (software/timer is not an inhibit)")

# Deployables (UHF antenna burn wire; wings identical with their own FETs)
summarise("DEPLOY_corrected_CDScount", ["SWA", "SWB", "SWC", "LIGHT"],
          lambda s: bus_powered(s, True), "burn-wire FET assumed commanded")
summarise("DEPLOY_corrected_withFET", ["SWA", "SWB", "SWC", "LIGHT", "BW_ANT"],
          lambda s: bus_powered(s, True) and "BW_ANT" in s, "FET counted")

# Propellant release (X4)
P_EV = ["SWA", "SWB", "SWC", "PROP_LINE", "LATCH_CMD", "FCV_CMD",
        "LA_SEAT", "LB_SEAT", "FCV_SEAT"]


def release(s, seats=True):
    power = {"SWA", "SWB", "SWC", "PROP_LINE"} <= s
    latch = (power and "LATCH_CMD" in s) or (seats and ({"LA_SEAT", "LB_SEAT"} & s))
    fcv = (power and "FCV_CMD" in s) or (seats and "FCV_SEAT" in s)
    return bool(latch and fcv)


summarise("PROP_activation", [e for e in P_EV if "SEAT" not in e],
          lambda s: release(s, seats=False), "electrical activation only")
summarise("PROP_with_seats", P_EV, release, "activation or seat leak")


# Inhibit count X4 style: stages that each stop the flow by themselves
# (power stage, latch stage, FCV stage) -> 3; but seats alone give 2.
def release_one_command(s):
    """Variant: one command opens latch and FCV together (RPUG 5.5.7 example)."""
    power = {"SWA", "SWB", "SWC", "PROP_LINE"} <= s
    return bool(power and "ONE_CMD" in s)


summarise("PROP_single_command_variant", ["SWA", "SWB", "SWC", "PROP_LINE", "ONE_CMD"],
          release_one_command, "both valves on one command")
# Counting stages in series on the flow path (independent controls)
rec("X4_stage_count", 3, "inhibits", "power line, latch stage (A||B counted once), FCV")
rec("X4_mechanical_seals_in_series", 2, "seals", "latch seat (either branch) + FCV seat")

# Iodine thruster (prop.yaml since 2026-12-04; the valve rows above are the former
# monopropellant module's, kept for comparison). No valve and no pressure vessel:
# iodine leaves the reservoir in quantity only when the reservoir is hot.
#  HTR_CMD  reservoir heater driver on (tcs.yaml heater `thruster`, commanded, MANUAL by default)
#  ARM_CMD  two-step arm accepted (PROP_SET_BURN then PROP_ARM within arm_window_s)
prop = yaml.safe_load(open(CFG / "subsystems" / "prop.yaml", encoding="utf-8"))
tcs = yaml.safe_load(open(CFG / "subsystems" / "tcs.yaml", encoding="utf-8"))
assert prop["propellant"].startswith("iodine")
assert eps["power_lines"]["prop"] is False          # switchable, default OFF
I_PWR = ["SWA", "SWB", "SWC", "PROP_LINE"]


def iodine_heating(s):
    return {"SWA", "SWB", "SWC", "PROP_LINE", "HTR_CMD"} <= s


def iodine_firing(s):
    return iodine_heating(s) and "ARM_CMD" in s


summarise("IODINE_heating", I_PWR + ["HTR_CMD"], iodine_heating,
          "reservoir heated in the dispenser, commanded switches included")
summarise("IODINE_firing", I_PWR + ["HTR_CMD", "ARM_CMD"], iodine_firing,
          "thruster fired in the dispenser, commanded switches included")
summarise("IODINE_heating_CDScount", ["SWA", "SWB", "SWC"], lambda s: {"SWA", "SWB", "SWC"} <= s,
          "prop line and heater assumed commanded on (software is not an inhibit)")
summarise("IODINE_heating_after_separation", ["PROP_LINE", "HTR_CMD"],
          lambda s: {"PROP_LINE", "HTR_CMD"} <= s, "switches released: commanded switches only")
summarise("IODINE_firing_after_separation", ["PROP_LINE", "HTR_CMD", "ARM_CMD"],
          lambda s: {"PROP_LINE", "HTR_CMD", "ARM_CMD"} <= s, "switches released: commanded switches only")
rec("X4_iodine_stage_count_heating", 2, "inhibits", "prop line (held off by the switches, default OFF), heater command; as Ch 7 H-03")
rec("X4_iodine_stage_count_firing", 3, "inhibits", "as heating plus the two-step arm; as Ch 7 H-03a")


def p_iodine_kpa(t_c):
    """prop.yaml vapour fit ln(P/kPa) = A - B/T."""
    return math.exp(prop["vapour_a"] - prop["vapour_b_k"] / (t_c + 273.15))


for t_c, why in ((25.0, "room temperature"), (50.0, "module +50 C operating limit quoted in S2-DR-19"),
                 (69.0, "rideshare guide hot boundary used in Ch 9"),
                 (prop["interlocks"]["reservoir_min_c"], "arm interlock reservoir_min_c"),
                 (prop["interlocks"]["reservoir_max_c"], "arm interlock reservoir_max_c")):
    rec(f"iodine_vapour_kPa[{t_c:.0f}C]", round(p_iodine_kpa(t_c), 3 if t_c < 60 else 2), "kPa", why)
rec("iodine_load_kg", prop["propellant_mass_kg"], "kg", "prop.yaml propellant_mass_kg")
rec("iodine_heater_W", prop["reservoir_heater_w"], "W", "prop.yaml reservoir_heater_w")
rec("iodine_arm_window_s", prop["arm_window_s"], "s", "prop.yaml arm_window_s")

# =============================================================== 2. timeline
T_SEP = sim["phases"]["separation_timer_s"]
D_STAB, D_ANT, D_BEACON = 30.0, 60.0, 10.0      # manual 09_leop 3.1
CDS_DEP, CDS_RF = 30 * 60.0, 45 * 60.0
t_ant = T_SEP
t_rf = T_SEP + D_STAB + D_ANT + D_BEACON
rec("t_antenna", t_ant / 60, "min", "H4a")
rec("t_first_RF", round(t_rf / 60, 2), "min", "H4b")
rec("RF_shortfall", round((CDS_RF - t_rf) / 60, 2), "min", "H4c")
rec("deploy_margin", round((t_ant - CDS_DEP) / 60, 2), "min", "")
rec("timer_for_RF_compliance", round(CDS_RF - (D_STAB + D_ANT + D_BEACON), 0), "s", "single-timer alternative, X8")
X8_TX = 2700.0
rec("X8_first_RF", X8_TX / 60, "min", "")
rec("X8_extra_silence", round((X8_TX - t_rf) / 60, 2), "min", "")
for tol in (0.001, 0.01, 0.02, 0.05):
    rec(f"min_deploy_timer_nominal[tol={tol*100:g}%]", round(CDS_DEP / (1 - tol), 1), "s", "nominal so that the fast limit meets 30 min")
    rec(f"min_TX_timer_nominal[tol={tol*100:g}%]", round(CDS_RF / (1 - tol), 1), "s", "nominal so that the fast limit meets 45 min")
    rec(f"early_deploy_at_1800[tol={tol*100:g}%]", round(T_SEP * (1 - tol) / 60, 2), "min", "fast-timer deployment time")
# Proposed timer pair with 1 min margin (EXTENSIONS_ch10 X8b)
for name, nom, req in (("deploy", 1860.0, CDS_DEP), ("TX", 2760.0, CDS_RF)):
    rec(f"X8b_{name}_margin_frac", round(100 * (1 - req / nom), 2), "%", f"nominal {nom:.0f} s covers this tolerance")
# OBC crystal drift case (12 ppm, obdh.yaml) on a 2760 s timer
rec("drift_12ppm_on_2760s", round(2760 * 12e-6, 3), "s", "negligible against minutes")

# RPUG Table 4-10 interpolation
VELS = [0.3, 0.5, 1.0, 2.0, 5.0]
EIRPS = [0.001, 0.01, 0.1, 1, 10, 20, 100, 1000]
TAB = [[1, 2, 6, 19, 58, 82, 183, 578],
       [1, 2, 4, 11, 35, 49, 110, 347],
       [1, 1, 2, 6, 18, 25, 55, 174],
       [1, 1, 1, 3, 9, 13, 28, 87],
       [1, 1, 1, 2, 4, 5, 11, 35]]


def interp1(x, xs, ys, logx=False):
    if logx:
        x, xs = math.log10(x), [math.log10(v) for v in xs]
    for i in range(len(xs) - 1):
        if xs[i] <= x <= xs[i + 1]:
            return ys[i] + (ys[i + 1] - ys[i]) * (x - xs[i]) / (xs[i + 1] - xs[i])
    raise ValueError(x)


def tx_delay(eirp_w, v):
    row = [interp1(eirp_w, EIRPS, r, logx=True) for r in TAB]
    return interp1(v, VELS, row)


v_sep = 1.5
g_dbi = ttc["sc_gain_dbi"]
eirp = {
    "UHF beacon": ttc["beacon"]["rf_power_w"] * 10 ** (0.0 / 10),
    "S-band LOW": ttc["pa_low_power_w"] * 10 ** (g_dbi / 10),
    "S-band NOMINAL": ttc["pa_nominal_power_w"] * 10 ** (g_dbi / 10),
    "S-band HIGH": ttc["pa_max_power_w"] * 10 ** (g_dbi / 10),
}
for k, e in eirp.items():
    rec(f"EIRP[{k}]", round(e, 2), "W", "")
    rec(f"RPUG_delay[{k}]", round(tx_delay(e, v_sep), 1), "s", "Table 4-10 interpolated at 1.5 m/s")
# S-band occupied bandwidth (HIGH, QPSK, RS 255/223, alpha 0.35) vs band 1 edge 2206.0 MHz
sym = 128000 * 255 / 223 / 2
bw = 1.35 * sym
rec("Sband_HIGH_occupied_bw", round(bw / 1e3, 1), "kHz", "1.35 x symbol rate")
rec("Sband_upper_edge_to_band1", round(2206.0 - (ttc["dl_freq_mhz"] + bw / 2e6), 3), "MHz", "positive = outside the end-of-mission bands")

# 120 s and 7-day rules
rec("antenna_vs_120s_rule", t_ant - 120.0, "s", "margin")
for h in (48, 72):
    rec(f"seven_day_gap_if_NOMINAL_at_{h}h", 168 - h, "h", "propulsion permitted on board but forbidden by RPUG 3.3.4")

# =============================================================== 3. debounce
L_rail = 0.3659            # EXOpod 6UXL rail length (m)
rec("eject_time_const_v", round(L_rail / v_sep, 3), "s", "L/v lower bound")
rec("eject_time_uniform_acc", round(2 * L_rail / v_sep, 3), "s", "2L/v, uniform acceleration over the full rail")
DEB = 0.050
rec("debounce_window", DEB * 1e3, "ms", "proposed; >= 5 x A10 bounce (10 ms)")
rec("debounce_vs_ejection", round(L_rail / v_sep / DEB, 1), "x", "ejection time over debounce window")

# problem answers
rec("P2_eject_L_over_v", round(0.3405 / 1.8, 3), "s", "340.5 mm rail, 1.8 m/s")
rec("P2_eject_2L_over_v", round(2 * 0.3405 / 1.8, 3), "s", "")
rec("P2_ratio_25ms", round(0.3405 / 1.8 / 0.025, 1), "x", "")
rec("P7_deploy_nom_3pct", round(CDS_DEP / 0.97, 1), "s", "")
rec("P7_TX_nom_3pct", round(CDS_RF / 0.97, 1), "s", "")
rec("P7_2790_covers", round(100 * (1 - CDS_RF / 2790.0), 2), "%", "")
rec("P6_interlock_s", 7 * 86400, "s", "")

# =============================================================== 4. quiescent drain
cap_wh = eps["battery"]["capacity_wh"]
v_nom = 28.8                # 8S x 3.6 V nominal
cap_ah = cap_wh / v_nom
rec("battery_capacity_Ah", round(cap_ah, 2), "Ah", "100 Wh / 28.8 V")
t60 = 60 * 24.0
rec("CDS_RTC_10mA_60d_charge", round(0.010 * t60, 1), "Ah", "10 mA for 60 days")
rec("CDS_RTC_10mA_60d_fraction", round(100 * 0.010 * t60 / cap_ah, 0), "% of capacity", "")
i_allow = 0.03 * cap_ah / t60
rec("I_allowed_3pct_60d", round(i_allow * 1e6, 0), "uA", "X5 budget, all of it to the timer")
rec("t_to_flat_at_10mA", round(cap_ah / 0.010 / 24, 1), "days", "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    a = ap.parse_args()
    w = max(len(k) for k in R)
    for k, v in R.items():
        print(f"{k:<{w}}  {v['value']!s:>14} {v['unit']:<10} {v['note']}")
    if a.json:
        Path(a.json).write_text(json.dumps(R, indent=2, default=list))


if __name__ == "__main__":
    main()
