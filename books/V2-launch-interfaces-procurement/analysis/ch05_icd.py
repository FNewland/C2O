#!/usr/bin/env python3
"""V2 Chapter 5 -- the EOSAT-1 launch ICD generated from the configuration.

Reads sim/configs/eosat1/ and the baseline script, and produces:
  * the parameter table of the EOSAT-1-to-dispenser ICD (Table 5.3), with the
    config path of every value, so the ICD and the configs cannot drift;
  * the TBD/TBC register at the date of the draft and its burn-down plan;
  * the launch deliverables against L-x (Fig 5.2 data), from SpaceX RPUG
    Table G-3 and EXTENSION X7;
  * the numerical answers to the chapter problems.
Run: python3 ch05_icd.py [--json ch05_results.json] [--md icd_table.md]
"""
import argparse
import importlib.util
import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"

spec = importlib.util.spec_from_file_location("baseline", HERE / "00_baseline_check.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)


def load(rel):
    with open(CFG / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


eps = load("subsystems/eps.yaml")
prop = load("subsystems/prop.yaml")
ttc = load("subsystems/ttc.yaml")
geom = load("geometry.yaml")
sim = load("simulation.yaml")
# Protoflight random level: series baseline envelope computed in Chapter 3 (reviewer fix 2026-12-03;
# the draft carried H6c, 7.87 grms, which is MPE + 3 dB alone).
C3 = json.loads((HERE / "ch03_results.json").read_text())

R = {}


def rec(k, v, unit="", note=""):
    R[k] = {"value": v, "unit": unit, "note": note}


# ------------------------------------------------------------ ICD parameters
m_wet = prop["sc_dry_mass_kg"] + prop["propellant_mass_kg"]
bat = eps["battery"]
cap_ah = bat["capacity_wh"] / bat["voltage_nom"]
eirp_nom = ttc["eirp_dbw"] + ttc["sc_gain_dbi"]
eirp_max = ttc["eirp_dbw"] + 10 * math.log10(ttc["pa_max_power_w"] / ttc["pa_ref_power_w"]) + ttc["sc_gain_dbi"]
eirp_low = ttc["eirp_dbw"] + 10 * math.log10(ttc["pa_low_power_w"] / ttc["pa_ref_power_w"]) + ttc["sc_gain_dbi"]
bc = ttc["beacon"]
eirp_bcn = 10 * math.log10(bc["rf_power_w"]) + bc["sc_gain_dbi"]
first_rf_min = B.R["H4.first_RF"]["value"]

rows = [
    # (section, parameter, value, unit, source, owner, status)
    ("Mechanical", "Launch (wet) mass", f"{m_wet:.3f}", "kg", "prop.yaml sc_dry_mass_kg + propellant_mass_kg", "EOSAT-1 systems", "value"),
    ("Mechanical", "Mass allowance of slot (EXOpod Nova 6UXL)", "16.0", "kg", "[EXONOVA] Table 1; X1", "Integrator", "value"),
    ("Mechanical", "Envelope X x Y x Z (stowed)", "100 x 226 x 366", "mm", "geometry.yaml bus.size_m", "EOSAT-1 structures", "value"),
    ("Mechanical", "Centre of gravity (stowed, wet)", "TBD", "mm", "not in configs; S1 / measured (Ch 11)", "EOSAT-1 structures", "TBD"),
    ("Mechanical", "Stowed protrusions (wings, UHF dipole)", "TBD", "mm", "S1 stowed geometry", "EOSAT-1 structures", "TBD"),
    ("Mechanical", "First natural frequency (hard-mounted)", "TBD", "Hz", "S1", "EOSAT-1 structures", "TBD"),
    ("Mechanical", "Quasi-static design loads", "10 axial / 17 lateral", "g", "[SXRPUG] Table 4-1; series baseline", "Launch provider", "value"),
    ("Mechanical", "Random vibration, protoflight", f"{C3['rv.grms_PF_envelope']['value']:.2f}", "grms",
     "series baseline: envelope of MPE + 3 dB and GEVS workmanship (Ch 3)", "Launch provider", "value"),
    ("Electrical", "Battery", "BPX 8S1P Li-ion, 100 Wh", "-", "eps.yaml battery", "EOSAT-1 power", "value"),
    ("Electrical", "Battery capacity", f"{cap_ah:.2f}", "Ah", "capacity_wh / voltage_nom", "EOSAT-1 power", "value"),
    ("Electrical", "Battery voltage range (0-100 % SoC)", f"{bat['soc_0_v']:.1f}-{bat['soc_100_v']:.1f}", "V", "eps.yaml soc_0_v, soc_100_v", "EOSAT-1 power", "value"),
    ("Electrical", "Separation switches / RBF", "3 switches + 1 RBF (X2)", "-", "X2; [CDS14] 2.3.2, 2.3.5", "EOSAT-1 power", "TBC"),
    ("Electrical", "SoC at final charge / at separation", "TBC / 90", "%", "simulation.yaml eps.initial.soc_pct; X5", "EOSAT-1 power", "TBC"),
    ("Electrical", "Charging through the dispenser", "none", "-", "X5", "Integrator", "value"),
    ("RF", "S-band uplink / downlink", f"{ttc['ul_freq_mhz']:.1f} / {ttc['dl_freq_mhz']:.1f}", "MHz", "ttc.yaml ul_freq_mhz, dl_freq_mhz", "EOSAT-1 TT&C", "value"),
    ("RF", "S-band EIRP LOW / NOMINAL / HIGH", f"{eirp_low:.1f} / {eirp_nom:.1f} / {eirp_max:.1f}", "dBW", "ttc.yaml eirp_dbw + sc_gain_dbi, pa_*_power_w", "EOSAT-1 TT&C", "value"),
    ("RF", "UHF beacon frequency / RF power", f"{bc['dl_freq_mhz']:.1f} / {bc['rf_power_w']:.1f}", "MHz / W", "ttc.yaml beacon", "EOSAT-1 TT&C", "value"),
    ("RF", "UHF beacon EIRP", f"{eirp_bcn:.1f}", "dBW", "rf_power_w, sc_gain_dbi", "EOSAT-1 TT&C", "value"),
    ("RF", "RF inhibits", "3 (X2); timer not counted", "-", "[CDS14] 2.3.7", "EOSAT-1 TT&C", "TBC"),
    ("Timers", "Deployables timer", f"{sim['phases']['separation_timer_s']:.0f}", "s", "simulation.yaml phases.separation_timer_s", "EOSAT-1 software", "value"),
    ("Timers", "First RF emission after separation", f"{first_rf_min:.2f}", "min", "H4b", "EOSAT-1 software", "non-compliant (V2-DR-16)"),
    ("Propulsion", "Propellant / load", f"iodine (solid), {prop['propellant_mass_kg']:.3f}", "kg", "prop.yaml", "EOSAT-1 propulsion", "value"),
    ("Propulsion", "Pressure vessel", "none (iodine vapour <= 12.1 kPa at 113.7 C)", "-", "prop.yaml vapour fit; S5 Ch 16", "EOSAT-1 propulsion", "value"),
    # The former tank's MEOP row (24.86 bar, H2c) left the ICD with the iodine baseline: EOSAT-1 has no pressure vessel.
    # The line that replaces it is the unit's temperature limit, which the dispenser's hot boundary now bears on.
    ("Propulsion", "Thruster temperature limit, non-operating", "+50 (listed operating maximum; storage limit not published)", "degC", "supplier listing; V2-DR-11; S2-DR-19", "EOSAT-1 propulsion", "TBC"),
    ("Propulsion", "Propellant-release inhibits", "per the iodine hazard report (Ch 7, H-03, H-03a)", "-", "[CDS14] 2.1.4; [SXRPUG] 5.5.7", "EOSAT-1 propulsion", "TBC"),
    ("Thermal/contam.", "Outgassing TML / CVCM", "<= 1.0 / <= 0.1", "%", "[CDS14] 2.1.7", "EOSAT-1 PA", "TBC"),
    ("Thermal/contam.", "Max predicted thruster and battery temperature in dispenser", "50 (thruster, X3 hot case) / TBD (battery)", "degC", "X3; S2", "EOSAT-1 thermal", "TBD"),
    ("Operations", "Separation state vector format", "OPM (CCSDS 502.0-B-3)", "-", "[SXRPUG] App. E; [CCSDS502]", "Launch provider", "value"),
    ("Operations", "18 SDS registration", "by L-2 months", "-", "[SXRPUG] 9.5.7", "EOSAT-1 operations", "value"),
]
tbd = sum(1 for r in rows if r[6] == "TBD")
tbc = sum(1 for r in rows if r[6] == "TBC")
rec("ICD.rows", len(rows), "lines")
rec("ICD.TBD", tbd, "items")
rec("ICD.TBC", tbc, "items")
rec("ICD.non_compliant", sum(1 for r in rows if r[6].startswith("non")), "items")
rec("ICD.mass", round(m_wet, 2), "kg")
rec("ICD.battery_Ah", round(cap_ah, 2), "Ah", "100 Wh / 28.8 V")
rec("ICD.EIRP_low_nom_high", [round(eirp_low, 1), round(eirp_nom, 1), round(eirp_max, 1)], "dBW")
rec("ICD.EIRP_beacon", round(eirp_bcn, 1), "dBW")
# Independent check: EIRP in watts from P x G
rec("ICD.check.EIRP_nom_W", round(ttc["pa_nominal_power_w"] * 10 ** (ttc["sc_gain_dbi"] / 10), 2), "W",
    f"10 log10 = {10*math.log10(ttc['pa_nominal_power_w'] * 10 ** (ttc['sc_gain_dbi'] / 10)):.2f} dBW")
rec("ICD.check.cell_voltages", [round(bat["soc_0_v"] / 8, 2), round(bat["soc_100_v"] / 8, 2)], "V/cell",
    "8S: 3.00-4.20 V per 18650 cell, the usual Li-ion window")

# ------------------------------------------------------------ deliverables (Fig 5.2)
# L-x in months; RPUG Table G-3 where it states a time, X7 for the campaign;
# entries the guide leaves untimed are given the planning value marked A.
deliverables = [
    ("Launch service agreement signed; technical POCs", -15, "A"),
    ("Mission integration kick-off; export questionnaire", -14, "A"),
    ("Mission integration analysis inputs (CAD, mass properties +/-15 %, pinout, test approach)", -8, "A"),
    ("Range safety: hazardous systems declaration + 91-710 compliance letter", -6, "RPUG G-3"),
    ("Orbit selection", -5, "RPUG G-3"),
    ("Final mass properties, environmental verification report", -3, "A"),
    ("Ground operations plan and hazardous procedures", -2, "RPUG G-3"),
    ("Licensing certification letter (App. F); 18 SDS registration", -2, "RPUG G-3 / 9.5.7"),
    ("Ship to integrator (X7: L-60 d)", -60 / 30.44, "X7"),
    ("Final charge and dispenser close-out (X7: L-45 to L-30 d)", -45 / 30.44, "X7"),
    ("As-measured mass; readiness certificates", -1, "A"),
]
rec("deliverables", [(d, round(m, 2), s) for d, m, s in deliverables], "months")

# ------------------------------------------------------------ TBD burn-down plan
# [ASSUMPTION] register opened at the first ICD issue (L-12 M) with the TBD+TBC
# count of Table 5.3, closed linearly to zero at the L-6 M range-safety
# submission (Fig 5.2): closure rate needed.
open_items = tbd + tbc
months = 6
rec("TBD.closure_rate", round(open_items / months, 2), "items/month", f"{open_items} items in {months} months")

# ------------------------------------------------------------ problems
# P5.2 UHF-only 1U: 0.5 W into a 0 dBi monopole -> EIRP
rec("P5.2.EIRP", round(10 * math.log10(0.5), 1), "dBW")
# P5.3 late mass growth of +0.25 kg
dm = 0.25
m_new = m_wet + dm
rec("P5.3.new_mass", round(m_new, 2), "kg")
rec("P5.3.margin_6UXL", round(16.0 - m_new, 2), "kg")
rec("P5.3.margin_CDS", round(12.0 - m_new, 2), "kg")
rec("P5.3.RPUG_final_tolerance", round(0.01 * m_wet, 3), "kg", "+/-1 % for flyaway mass >= 10 kg (RPUG Table G-3)")
rec("P5.3.ratio_change_to_tol", round(dm / (0.01 * m_wet), 1), "-")
# P5.5 burn-down: 24 open items at PDR, 4 closed per month, 2 new per month
o, close, new, mth = 24, 4, 2, 0
hist = [o]
while o > 0:
    o = max(0, o - close + new)
    mth += 1
    hist.append(o)
rec("P5.5.months_to_zero", mth, "months", str(hist))
rec("P5.5.rate_for_9_months", round(24 / 9 + new, 2), "items/month", "closure needed with 2 new/month")
rec("P5.5.open_after_3", hist[3], "items")
rec("P5.5.target_after_3_of_9", round(24 - 3 * 24 / 9, 1), "items", "straight line to zero at 9 months")
# P5.6 L-x calendar: launch on day 0 = 15 March of a launch year, months as 30.44 d
for name, m in (("L-6M", -6), ("L-2M", -2), ("L-60d", -60 / 30.44)):
    rec(f"P5.6.days_before[{name}]", round(-m * 30.44), "days")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    ap.add_argument("--md")
    a = ap.parse_args()
    for k, v in R.items():
        print(f"{k:<34} {v['value']!s:>28} {v['unit']:<12} {v['note']}")
    if a.json:
        Path(a.json).write_text(json.dumps(R, indent=2))
    if a.md:
        lines = ["| Section | Parameter | Value | Unit | Source (config or clause) | Owner | Status |",
                 "|---|---|---|---|---|---|---|"]
        lines += [f"| {' | '.join(r)} |" for r in rows]
        Path(a.md).write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
