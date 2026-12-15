#!/usr/bin/env python3
"""V2 Appendix D -- validation cases for the proposed launchkit modules.

launchkit (TOOLS.md section 2) is not built yet. This script runs each of its
planned benchmark cases with the reference implementations that exist today:
the volume's own analysis scripts (00_baseline_check, ch04, ch09, ch13) and,
for the `levels` module, the V1-owned c2o_testlevels tool, which TOOLS.md says
V2 will use in place of `levels`. Writes appD_results.json and prints a table.

Each case: module, benchmark, source, expected, obtained, tolerance, pass.
"""
import json
import math
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def run_json(script, out_json):
    subprocess.run([sys.executable, str(HERE / script)], capture_output=True, text=True, check=True,
                   cwd=str(HERE))
    return json.loads((HERE / out_json).read_text())


# Baseline (H1-H6)
subprocess.run([sys.executable, str(HERE / "00_baseline_check.py"), "--json",
                str(HERE / "baseline_results.json")], capture_output=True, check=True)
B = json.loads((HERE / "baseline_results.json").read_text())
C13 = json.loads((HERE / "ch13_results.json").read_text())
C04 = json.loads((HERE / "ch04_results.json").read_text()) if (HERE / "ch04_results.json").exists() else {}
C09 = json.loads((HERE / "ch09_pressure.json").read_text()) if (HERE / "ch09_pressure.json").exists() else {}

cases = []


def case(module, name, source, expected, obtained, tol, unit, how):
    ok = None if obtained is None else abs(obtained - expected) <= tol
    cases.append({"module": module, "case": name, "source": source, "expected": expected,
                  "obtained": obtained, "tol": tol, "unit": unit, "method": how, "pass": ok})


# ---------------------------------------------------------------- dispenser
case("dispenser", "EOSAT-1 margin to CDS Rev 14.1 6U (12.00 kg)", "CDS14 Table 1; H1b",
     -0.378, B["H1.margin[CDS Rev 14.1 6U (Table 1)]"]["value"], 0.005, "kg", "00_baseline_check")
case("dispenser", "EOSAT-1 margin to EXOpod Nova 6UXL (16.0 kg)", "EXONOVA Table 1; H1c",
     3.622, B["H1.margin[EXOpod Nova 6UXL (UM rev 1.2 Table 1)]"]["value"], 0.005, "kg", "00_baseline_check")
case("dispenser", "EOSAT-1 margin to J-SSOD W6U, 366.0 mm (10.8 kg)", "JSSOD-ICD 2.1.5; H1d",
     -1.578, B["H1.margin[J-SSOD W6U 366.0 mm (JX-ESPC-101133 Rev E 2.1.5)]"]["value"], 0.005, "kg", "00_baseline_check")
case("dispenser", "J-SSOD W6U 366.0 mm limit from the 115 kg/m2 ballistic number, truncated", "JSSOD-ICD 2.1.5(2)",
     10.8, int(B["H1.check.JSSOD_BN_mass[366.0 mm]"]["value"] * 10) / 10, 0.001, "kg", "00_baseline_check (independent of the clause value)")
if C04:
    case("dispenser", "Z length minus 6UXL rail (365.9 mm), within +-0.5 mm", "EXONOVA Table 1",
         0.1, C04["env.Z_minus_6UXL_rail"]["value"], 0.05, "mm", "ch04_dispenser_fit")
    case("dispenser", "CG offset in EOSAT-1 Y (5.1 mm) against the mapped +-45 mm box, utilisation",
         "CDS14 Table 2 / EXONOVA Table 2; S1 E-10", round(5.1 / 45 * 100, 1), C04["cg.utilisation"]["value"][1],
         0.05, "%", "ch04_dispenser_fit (hand check 5.1/45)")

# ---------------------------------------------------------------- pressure
case("pressure", "Blowdown end pressure reproduces the former prop.yaml 9.33 bar", "former prop.yaml tank_pressure_eol_bar (held, _former_prop.py)",
     9.33, B["H2.check.EOL_pressure"]["value"], 0.005, "bar", "00_baseline_check")
E_is = B["H2.stored_energy[N2]"]["value"]
case("pressure", "Isentropic energy below the expansion-to-vacuum bound pV/(g-1)", "analytic limit",
     1.0, 1.0 if E_is < B["H2.check.E_to_vacuum_N2"]["value"] else 0.0, 0.0, "-", "00_baseline_check")
case("pressure", "Isentropic energy below the isothermal bound pV ln(p/pa)", "analytic limit",
     1.0, 1.0 if E_is < B["H2.check.E_isothermal_bound"]["value"] else 0.0, 0.0, "-", "00_baseline_check")
# Threshold logic of RPUG Table 5-7: classify three cases
def classify(meop_psid, energy_j):
    return "vessel" if (meop_psid > 100 or energy_j > 20000) else "component"
tl = [classify(346, 863) == "vessel", classify(90, 25000) == "vessel", classify(90, 15000) == "component"]
case("pressure", "RPUG Table 5-7 threshold logic on three cases", "SXRPUG Table 5-7",
     3, sum(tl), 0, "cases", "appD_validation")
if C09:
    case("pressure", "Load pressure giving MEOP = 100 psid at 50 degC", "SXRPUG Table 5-7; ch09",
         7.0, C09["load_p_for_100psid"]["value"], 0.05, "bar abs", "ch09_pressure")

# ---------------------------------------------------------------- sepgeo
r_cw = C13["A.range[along,45min]"]["value"]
note = C13["A.range[along,45min]"]["note"]
r_2b = float(note.split()[1])
case("sepgeo", "CW vs two-body, along-track 1.5 m/s at 45 min, relative difference", "TOOLS.md (< 0.1 %)",
     0.0, round(100 * abs(r_cw - r_2b) / r_2b, 3), 0.1, "%", "ch13_separation")
case("sepgeo", "Along-track drift per orbit = 6 pi dv / n (two-body check)", "CW limit",
     C13["A.along_drift_per_orbit"]["value"], C13["A.along_drift_per_orbit_2body"]["value"], 0.05, "km",
     "ch13_separation")
case("sepgeo", "Period change per m/s against O1 ch. 14 (2.2 s)", "O1 ch. 14",
     2.2, C13["A.dT_per_m_s"]["value"], 0.05, "s", "ch13_separation")
case("sepgeo", "Radial impulse: return after one period (two-body minimum range)", "CW closed ellipse",
     0.0, C13["A.radial_min_range_2body"]["value"], 3.0, "m", "ch13_separation")
case("sepgeo", "Pass list vs simulator propagator (max AOS difference, 12 h)", "smo_common contact_windows",
     0.0, C13["C.check.sim_propagator"]["value"], 20.0, "s", "ch13_separation")

# ---------------------------------------------------------------- levels (via c2o_testlevels)
lv = None
try:
    sys.path.insert(0, str(REPO / "tools" / "testlevels" / "src"))
    sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
    from c2o_testlevels.psd import grms_breakpoints, envelope_grms
    mpe = ([20, 50, 700, 800, 925, 2000], [0.01, 0.015, 0.015, 0.03, 0.03, 0.00644])
    wm = ([20, 80, 500, 2000], [0.01, 0.04, 0.04, 0.01])
    g_mpe = grms_breakpoints(*mpe)
    g_wm = grms_breakpoints(*wm)
    case("levels", "SpaceX RPUG v11 MPE overall level", "SXRPUG Table 4-6 (5.57 grms)",
         5.57, round(g_mpe, 3), 0.005, "grms", "c2o_testlevels")
    case("levels", "GEVS workmanship overall level", "GEVS (6.8 grms printed)",
         6.8, round(g_wm, 3), 0.05, "grms", "c2o_testlevels")
    pf = [[list(zip(mpe[0], [2 * a for a in mpe[1]]))], [list(zip(*wm))]]
    try:
        g_env = envelope_grms([list(zip(mpe[0], [2 * a for a in mpe[1]])), list(zip(*wm))])
        case("levels", "Protoflight envelope (MPE + 3 dB with GEVS workmanship minimum)",
             "series baseline 8.19 grms", 8.19, round(g_env, 3), 0.005, "grms", "c2o_testlevels")
    except Exception as exc:  # pragma: no cover
        case("levels", "Protoflight envelope", "series baseline 8.19 grms", 8.19, None, 0.005, "grms",
             f"envelope_grms failed: {exc}")
    lv = True
except Exception as exc:  # pragma: no cover
    case("levels", "c2o_testlevels import", "-", 0, None, 0, "-", f"not importable: {exc}")
case("levels", "Own log-log integration of the MPE (baseline script)", "SXRPUG Table 4-6",
     5.57, B["H6.grms_SpaceX_MPE"]["value"], 0.005, "grms", "00_baseline_check")
case("levels", "Closed form vs trapezoid, same MPE", "second method",
     B["H6.grms_SpaceX_MPE"]["value"], B["H6.check.grms_SpaceX_numerical"]["value"], 0.01, "grms",
     "00_baseline_check")

R = {"cases": cases, "n": len(cases), "n_pass": sum(1 for c in cases if c["pass"]),
     "n_fail": sum(1 for c in cases if c["pass"] is False), "n_not_run": sum(1 for c in cases if c["pass"] is None)}
(HERE / "appD_results.json").write_text(json.dumps(R, indent=1))
for c in cases:
    print(f"{c['module']:<10} {str(c['pass']):<5} exp {c['expected']!s:>8} got {c['obtained']!s:>8} {c['unit']:<6} {c['case']}")
print(f"{R['n_pass']}/{R['n']} pass, {R['n_fail']} fail, {R['n_not_run']} not run")
