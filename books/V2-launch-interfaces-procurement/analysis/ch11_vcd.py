#!/usr/bin/env python3
"""V2 Ch 11 -- verification for launch: VCD extract, vibration evidence,
mass-properties tolerances, and the open-item tally for the readiness reviews.

The 20 launch requirements are held in REQS below (one source of truth for
Table 11.2 of the chapter); the script counts methods and statuses and prints
the Markdown table so the chapter cannot drift from it.

Vibration: [SXRPUG] Table 4-6 MPE (H6a) against GEVS workmanship (H6b) at the
two protoflight levels the guide allows (Table 6-1 payload level MPE+3 dB;
Table 6-2 containerized CubeSat level MPE). grms by c2o_testlevels
(tools/testlevels, exact log-log integral) and by this script's own closed
form; minimum margin by dense log-spaced search.
Mass: [SXRPUG] App. G Table G-3 (+-15 % CBE at kickoff, +-1 % final for
flyaway mass >= 10 kg); [CDS14] Table 1 12.00 kg; [EXONOVA] Table 1 16.0 kg.
Run: python3 ch11_vcd.py [--json out.json] [--table]
"""
import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
sys.path.insert(0, str(REPO / "tools" / "testlevels" / "src"))
import c2o_testlevels as tl  # noqa: E402

prop = yaml.safe_load(open(CFG / "subsystems" / "prop.yaml", encoding="utf-8"))
R = {}


def rec(k, v, unit, note=""):
    R[k] = {"value": v, "unit": unit, "note": note}


# ------------------------------------------------------------- vibration
MPE = [(20, 0.01), (50, 0.015), (700, 0.015), (800, 0.03), (925, 0.03), (2000, 0.00644)]
GEVS = [(20, 0.01), (80, 0.04), (500, 0.04), (2000, 0.01)]


def asd_at(bp, f):
    for (f1, a1), (f2, a2) in zip(bp[:-1], bp[1:]):
        if f1 <= f <= f2:
            m = math.log(a2 / a1) / math.log(f2 / f1)
            return a1 * (f / f1) ** m
    raise ValueError(f)


def grms(bp):
    tot = 0.0
    for (f1, a1), (f2, a2) in zip(bp[:-1], bp[1:]):
        m = math.log(a2 / a1) / math.log(f2 / f1)
        tot += a1 * f1 * math.log(f2 / f1) if abs(m + 1) < 1e-12 else a1 / (m + 1) * f1 * ((f2 / f1) ** (m + 1) - 1)
    return math.sqrt(tot)


def tl_grms(bp):
    return tl.grms_breakpoints([f for f, _ in bp], [a for _, a in bp])


g_mpe, g_gevs = grms(MPE), grms(GEVS)
rec("grms_MPE", round(g_mpe, 2), "grms", f"testlevels: {tl_grms(MPE):.3f}")
rec("grms_GEVS", round(g_gevs, 2), "grms", f"testlevels: {tl_grms(GEVS):.3f}")
rec("grms_MPE+3dB", round(g_mpe * math.sqrt(2), 2), "grms", "Table 6-1 protoflight / Table 6-2 qualification")
ff = np.logspace(math.log10(20), math.log10(2000), 20001)
ff[0], ff[-1] = 20.0, 2000.0
for tag, fac in (("MPE", 1.0), ("MPE+3dB", 2.0)):
    db = np.array([10 * math.log10(asd_at(GEVS, f) / (fac * asd_at(MPE, f))) for f in ff])
    i = int(db.argmin())
    rec(f"GEVS_over_{tag}_min_dB", round(float(db[i]), 2), "dB", f"at {ff[i]:.0f} Hz")
    bands, start = [], None
    for fv, d in zip(ff, db):
        if d < 0 and start is None:
            start = fv
        if d >= 0 and start is not None:
            bands.append([round(float(start)), round(float(prev))]); start = None
        prev = fv
    if start is not None:
        bands.append([round(float(start)), round(float(prev))])
    rec(f"GEVS_below_{tag}_bands", bands, "Hz", "bands where GEVS is below the level")
# envelope of GEVS and the level: grms of the max of the two
for tag, fac in (("MPE", 1.0), ("MPE+3dB", 2.0)):
    env = np.maximum([asd_at(GEVS, f) for f in ff], [fac * asd_at(MPE, f) for f in ff])
    exact = tl.psd_envelope([tl.as_psd([(f, fac * a) for f, a in MPE]), tl.as_psd(GEVS)]).grms()
    rec(f"grms_envelope_GEVS_{tag}", round(math.sqrt(np.trapezoid(env, ff)), 2), "grms",
        f"trapezoid, 20 001 points; testlevels exact envelope {exact:.3f}")
rec("PF_random_duration_total", 3, "min", "1 min per axis x 3 axes (Tables 6-1, 6-2)")

# ------------------------------------------------------------- mass
m_wet = prop["sc_dry_mass_kg"] + prop["propellant_mass_kg"]
rec("m_wet", m_wet, "kg", "H1a")
rec("mass_tol_final", round(0.01 * m_wet, 3), "kg", "+-1 % (flyaway >= 10 kg)")
rec("mass_tol_kickoff", round(0.15 * m_wet, 2), "kg", "+-15 % CBE")
rec("m_wet_low_1pct", round(0.99 * m_wet, 3), "kg", "still above CDS 12.00 kg")
rec("CDS_excess_at_low_bound", round(0.99 * m_wet - 12.0, 3), "kg", "")
rec("EXONOVA_margin_at_high_bound", round(16.0 - 1.01 * m_wet, 3), "kg", "")
rec("CDS_needed_meas_error", round(100 * (m_wet - 12.0) / m_wet, 1), "%", "error that would hide the exceedance")

# three-point weighing: CG uncertainty from load-cell noise
# [ASSUMPTION A12: cells at 120 deg on r = 0.20 m; sigma_F = 0.05 N per cell]
r_c, sig_F = 0.20, 0.05
W = m_wet * 9.80665
ang = np.radians([90.0, 210.0, 330.0])
xs, ys = r_c * np.cos(ang), r_c * np.sin(ang)
rec("weigh_W", round(W, 1), "N", "")
sx = math.sqrt(np.sum(xs ** 2)) * sig_F / W
sy = math.sqrt(np.sum(ys ** 2)) * sig_F / W
rec("sigma_cg_x_cells", round(sx * 1e3, 3), "mm", "r sqrt(1.5) sigma_F / W, CG at centre")
rec("sigma_cg_y_cells", round(sy * 1e3, 3), "mm", "")
# Monte Carlo check
rng = np.random.default_rng(11)
F_true = np.full(3, W / 3)
Fm = F_true + rng.normal(0, sig_F, size=(200000, 3))
xc = (Fm * xs).sum(1) / Fm.sum(1)
rec("sigma_cg_x_MC", round(float(xc.std()) * 1e3, 3), "mm", "200 000 draws")
s5 = 0.15 * math.sqrt(1.5) * 0.1 / W
rec("P5_sigma_cells", round(s5 * 1e3, 3), "mm", "r = 0.15 m, sigma_F = 0.1 N")
rec("P5_rss_with_2mm", round(math.hypot(s5 * 1e3, 2.0), 2), "mm", "")
rec("P1a_margin_16kg", round(16.0 - 12.38, 2), "kg", "")
rec("cg_guideline_y", 20.0, "mm", "EXONOVA Table 2, 6U/6UXL Y")

# ------------------------------------------------------------- leak and pressure evidence
# Former monopropellant tank (Chapter 9); used by problem 11.1(c) only since the iodine thruster.
p_meop = 24.86
rec("leak_test_band", [p_meop, round(1.05 * p_meop, 2)], "bar", "MEOP +5/-0 %")

# ------------------------------------------------------------- VCD extract
# id, requirement (short), source, method, event, evidence, status at FRR
REQS = [
    ("VC-01", "Wet mass within dispenser slot allowance (16.0 kg)", "EXONOVA T1", "T", "Mass properties measurement", "Mass report, calibrated scale", "C"),
    ("VC-02", "Wet mass within CDS 6U limit (12.00 kg)", "CDS14 T1", "T", "Mass properties measurement", "Waiver W-01 (12.378 kg)", "W"),
    ("VC-03", "CG within dispenser guideline box", "EXONOVA T2", "T", "Mass properties measurement", "CG report, three-point weighing", "C"),
    ("VC-04", "Rail dimensions and envelope", "EXONOVA 2.3.1", "I", "Fit check", "Rail measurement sheet, fit-check record", "C"),
    ("VC-05", "Protrusions within 25.0 / 39.5 mm", "EXONOVA T1", "I", "Fit check", "Dimensional inspection", "C"),
    ("VC-06", "Random vibration at the provider's level", "SXRPUG 6.6", "T", "Protoflight random vibration", "Environmental verification report", "C"),
    ("VC-07", "Power inhibits hold during random vibration", "SXRPUG 6.7.7", "T", "Protoflight random vibration", "Oscilloscope/boot log, flight-like SoC", "C"),
    ("VC-08", "Separation detection verified before and after dynamics", "SXRPUG 6.1.2", "T", "Functional tests around vibration", "Switch continuity records", "C"),
    ("VC-09", "Three independent RF inhibits", "CDS14 2.3.7", "A,T", "Inhibit analysis + DITL", "Cut-set analysis, DITL report", "C"),
    ("VC-10", "Three inhibits to deployables", "CDS14 2.3.8", "A,T", "Inhibit analysis + DITL", "Cut-set analysis, DITL report", "C"),
    ("VC-11", "Deployables no earlier than 30 min", "CDS14 2.4.4", "T", "DITL", "Timer measurement, worst-case tolerance", "C"),
    ("VC-12", "No RF earlier than 45 min", "CDS14 2.4.5", "T", "DITL", "Timer measurement", "O"),
    ("VC-13", "Switch toggle resets timers", "CDS14 2.3.2.4", "T", "DITL", "Toggle test record", "C"),
    ("VC-14", "Propulsion: three inhibits to activation", "CDS14 2.1.4", "A,I", "Inhibit analysis, power schematic inspection", "Cut-set analysis (Ch 10), power schematic", "C"),
    ("VC-15", "Iodine reservoir is not a pressure vessel (vapour <= 12.1 kPa at 113.7 °C)", "SXRPUG 5.5.2", "A", "Vapour-pressure analysis", "Classification note in the safety data package (Ch 7)", "C"),
    ("VC-16", "Stowed thruster within the supplier's non-operating limit at the 69 °C hot boundary", "SXRPUG T4-11", "A", "Thermal analysis of the stowed unit", "Thermal analysis report (S2), supplier data", "O"),
    ("VC-17", "Propulsion line and reservoir heater stay off through environments (H-03)", "HR-EOSAT-02", "T", "DITL and functional tests around vibration", "Line and heater state records", "C"),
    ("VC-18", "Low outgassing materials (TML <= 1.0 %, CVCM <= 0.1 %)", "CDS14 2.1.7", "I", "Materials list review", "Declared materials list", "C"),
    ("VC-19", "Thermal vacuum bakeout", "CDS14 3.2", "T", "TVAC bakeout", "Bakeout report", "C"),
    ("VC-20", "No propulsive manoeuvre before 7 days", "SXRPUG 3.3.4", "R", "LEOP plan and procedure review", "Operations constraint OC-01", "O"),
]
methods = Counter()
for r in REQS:
    for m in r[3].split(","):
        methods[m] += 1
status = Counter(r[6] for r in REQS)
rec("vcd_n", len(REQS), "requirements", "")
rec("vcd_methods", dict(methods), "-", "ECSS-E-ST-10-02: T test, A analysis, R review of design, I inspection")
rec("vcd_status", dict(status), "-", "C closed, O open, W waiver")
rec("vcd_closed_pct", round(100 * status["C"] / len(REQS), 0), "%", "")


def table_md():
    lines = ["| ID | Requirement | Source | Method | Event | Evidence | Status at FRR |",
             "|---|---|---|---|---|---|---|"]
    names = {"C": "closed", "O": "open", "W": "waiver"}
    for r in REQS:
        lines.append("| " + " | ".join(list(r[:6]) + [names[r[6]]]) + " |")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    ap.add_argument("--table", action="store_true")
    a = ap.parse_args()
    w = max(len(k) for k in R)
    for k, v in R.items():
        print(f"{k:<{w}}  {v['value']!s:>18} {v['unit']:<12} {v['note']}")
    if a.table:
        print(table_md())
    if a.json:
        Path(a.json).write_text(json.dumps(R, indent=2))


if __name__ == "__main__":
    main()
