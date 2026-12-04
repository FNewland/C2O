#!/usr/bin/env python3
"""S1 Appendix B -- validation cases of the analysis methods, collected from the chapter scripts' outputs.

No C2O structures tool (TOOL_MAP T3 struct, T4 fe_bridge, T5 testlevels) existed when this volume was drafted, so the
methods live in the chapter scripts; this report collects, for each method, its benchmark, the reference value, the
value the script computes and the difference.  It reads analysis/out/*.json (runs nothing) and writes
analysis/out/chApp_B_table.md and chApp_B.json.  Missing inputs are reported as such.
"""
from __future__ import annotations
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent; OUT = HERE / "out"


def J(n):
    p = OUT / f"{n}.json"
    return json.loads(p.read_text()) if p.exists() else None


b0, c4, c6, c8, c9r, c9s, c10, c12, c14, cC = (J(n) for n in ("00_baseline_check", "ch04_factor_chain", "ch06_plates", "ch08_dynamics",
                                                                "ch09_random_response", "ch09_srs", "ch10_fe_benchmarks", "ch12_tank",
                                                                "ch14_correlation", "chApp_C"))
rows = []
def add(method, bench, ref, val, unit, src, note=""):
    try:
        diff = 100 * (val / ref - 1)
        d = f"{diff:+.3f} %"
    except Exception:
        d = "—"
    rows.append({"method": method, "benchmark": bench, "reference": ref, "value": val, "unit": unit, "diff": d, "script": src, "note": note})

H3 = b0["H"]["H3"]
add("Log–log PSD integration", "GEVS Table 2.4-4 workmanship, published 6.8 g rms", 6.8, H3["gevs_workmanship_grms"], "g rms", "00_baseline_check.py", "published value rounded to 0.1 g")
add("Log–log PSD integration", "GEVS Table 2.4-3 qualification, published 14.1 g rms", 14.1, H3["gevs_2_4_3_qual_grms"], "g rms", "00_baseline_check.py")
add("Log–log PSD integration", "GEVS Table 2.4-3 acceptance, published 10.0 g rms", 10.0, H3["gevs_2_4_3_acc_grms"], "g rms", "00_baseline_check.py")
add("Log–log PSD integration", "SpaceX RPUG v11 Table 4-6 MPE, published 5.57 g rms", 5.57, H3["spacex_mpe_grms"], "g rms", "00_baseline_check.py")
add("Log–log PSD integration", "Same MPE, numerical trapezoid on 200 001 log points", cC["C2"]["grms_trapz"], cC["C2"]["grms_exact"], "g rms", "chApp_C_derivation_checks.py", "second method")
add("Margin of +3 dB", "GEVS 2.4-3 qualification / acceptance ratio = √2", 2 ** 0.5, H3["gevs_2_4_3_qual_grms"] / H3["gevs_2_4_3_acc_grms"], "—", "00_baseline_check.py")
H4 = b0["H"]["H4"]
add("Plate frequency, closed form", "SSSS plate (NASA SP-160 form) vs FD eigen-solve, Richardson", H4["f11_closed_form_Hz"], H4["f11_fd_richardson_Hz"], "Hz", "00_baseline_check.py")
if c6:
    add("Plate frequency, Rayleigh–Ritz", "SSSS closed form vs Legendre Ritz", c6["ritz_validation"]["ssss_closed"], c6["ritz_validation"]["ssss_ritz"], "Hz", "ch06_plates.py")
    add("Plate with point support", "SSSS + centre point: Ritz vs FD Richardson", c6["ritz_validation"]["ssss_centre_fd"]["richardson"], c6["ritz_validation"]["ssss_centre_ritz"], "Hz", "ch06_plates.py")
if c10:
    pl = [p for p in c10["plate"] if p["element"] == "S8R"][-1]
    add("CalculiX S8R shell, modal", f"SSSS plate closed form, {pl['n_elem']} elements", c10["plate_closed"]["f11"], pl["f1_Hz"], "Hz", "ch10_fe_benchmarks.py", f"CalculiX {c10['ccx_version']}, Gmsh {c10['gmsh_version']}")
    pl4 = [p for p in c10["plate"] if p["element"] == "S4"][-1]
    add("CalculiX S4 shell, modal", f"SSSS plate closed form, {pl4['n_elem']} elements", c10["plate_closed"]["f11"], pl4["f1_Hz"], "Hz", "ch10_fe_benchmarks.py")
    for c in c10["cantilever"]:
        add(f"CalculiX {c['kind']}, static", "Cantilever tip deflection, closed form", c["closed"]["tip_defl_m"], c["tip_defl_m"], "m", "ch10_fe_benchmarks.py")
        add(f"CalculiX {c['kind']}, modal", "Cantilever first frequency, closed form", c["closed"]["f1_Hz"], c["f"][0], "Hz", "ch10_fe_benchmarks.py")
add("Clamped plate bending (FD)", "Clamped square, edge moment β: 41 vs 81 nodes vs Richardson", c12["beta_edge_fd"]["richardson"], c12["beta_edge_fd"]["81"], "—", "ch12_tank.py", "bounded by clamped strip 1/12")
H6 = b0["H"]["H6"]["ecss"]
add("ECSS factor chain", "ECSS-E-ST-32-10 Tables 4-1–4-3: 1.25 × 1.0 × 1.2 × 1.1", 1.65, H6["phaseB_KM1.2"]["yield_on_limit"], "—", "00_baseline_check.py")
add("ECSS factor chain", "Same, ultimate 1.25 × 1.0 × 1.2 × 1.25", 1.875, H6["phaseB_KM1.2"]["ultimate_on_limit"], "—", "00_baseline_check.py")
add("ECSS factor chain", "Correlated, KM 1.0: 1.375 / 1.5625", 1.5625, H6["correlated_KM1.0"]["ultimate_on_limit"], "—", "00_baseline_check.py")
if c4:
    add("Margin recomputation (K_M 1.2 → 1.0)", "Rail-end margin: Ch. 4 direct vs Ch. 14 rescaling", c4["WE4_3"]["MoS"]["correlated_test"]["MoS_y"],
        (1 + c4["WE4_3"]["MoS"]["phaseB_test"]["MoS_y"]) * 1.2 - 1, "—", "ch14_final_margins.py")
add("Miles' equation", "Exact SDOF integral over the EOSAT-1 envelope (WE 9.1)", b0["H"]["H5"]["grms_exact_sdof"], b0["H"]["H5"]["grms_miles"], "g rms", "00_baseline_check.py")
add("SDOF integral", "Closed form π f_n (1 + 4ζ²)/(4ζ) vs quadrature", cC["C1"]["I_closed"], cC["C1"]["I_numeric"], "Hz", "chApp_C_derivation_checks.py")
add("Effective mass", "2-DOF: Σ m_eff = total mass", cC["C4"]["total"], cC["C4"]["sum"], "kg", "chApp_C_derivation_checks.py")
if c8:
    mx = c8["WE8.1"]["models"]["x"]
    add("Effective mass", "EOSAT-1 X model: Σ m_eff + support mass = 12.40 kg", 12.40, mx["sum_meff"] + mx["mass_support"], "kg", "ch08_dynamics.py")
    add("Deployed-wing model", "Rigid-wing limit vs closed form", c8["WE8.4"]["f_rigid_wing_closed"], c8["WE8.4"]["f_rigid_wing_model"], "Hz", "ch08_dynamics.py")
add("Rayleigh quotient", "Cantilever + tip mass, static shape vs 200-element eigen-solve (upper bound)", cC["C7"]["f_exact"], cC["C7"]["f_rayleigh_static"], "Hz", "chApp_C_derivation_checks.py")
if c14:
    add("Stick model (Ch. 14)", "Rigid rail ends reproduce Ch. 8 WE 8.1 first mode", c14["f_ch8_x"][0], c14["f_fixed_limit"][0], "Hz", "ch14_correlation.py")
    add("Model updating", "Recovered k_im scale vs synthetic truth 0.80", 0.80, c14["update_scale"]["k_imager"], "—", "ch14_correlation.py", "k_θ unidentified (0.161 vs 0.40)")
if c9s:
    hs = c9s["halfsine"]
    add("SRS by SDOF integration", "Half-sine pulse, undamped SRS at 100 Hz vs residual closed form", hs["residual_closed_form"][2], hs["srs_undamped"][2], "g", "ch09_srs.py")
md = ["| Method | Benchmark | Reference | Computed | Difference | Script |", "|---|---|---|---|---|---|"]
fmt = lambda v: f"{v:.6g}" if isinstance(v, float) else str(v)
for r in rows:
    md.append(f"| {r['method']} | {r['benchmark']}{' (' + r['note'] + ')' if r['note'] else ''} | {fmt(r['reference'])} {r['unit']} | {fmt(r['value'])} {r['unit']} | {r['diff']} | `{r['script']}` |")
(OUT / "chApp_B_table.md").write_text("\n".join(md) + "\n")
(OUT / "chApp_B.json").write_text(json.dumps(rows, indent=2, default=float))
print("\n".join(md))
