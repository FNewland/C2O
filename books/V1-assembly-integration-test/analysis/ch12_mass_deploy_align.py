#!/usr/bin/env python3
"""V1 Chapter 12 -- deployments, mass properties and alignment.

    python3 books/V1-assembly-integration-test/analysis/ch12_mass_deploy_align.py

Writes analysis/ch12_mass_deploy_align.json and analysis/NUMBERS_ch12.md.

Sections
  W  mass: wet mass against CDS, thermal-network roll-up (series baseline 11.23 kg),
     measurement tolerances
  G  centre of gravity: S1 E-10 unit layout -> predicted CG in body and CDS axes,
     margins to the CDS 6U box, propellant-position shift, load-cell CG error
  I  inertia: torsion-pendulum design and error budget for the stowed tensor;
     deployed tensor derived from the measured stowed one (check against S4 E1)
  D  deployment: gravity torque vs spring, off-loading residuals, GEVS torque
     margin worked example, timeline against CDS 2.4.4 / 2.4.5
  A  alignment: imager IFOV and GSD, geolocation error per arcsecond, alignment
     knowledge budget (RSS) against the NOMINAL pointing sigma
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"
G0 = 9.80665
ARCSEC = math.pi / 180 / 3600
R: dict[str, dict] = {}


def rec(key, value, unit, inputs, check, label="calculated", fmt=None):
    R[key] = dict(value=value, unit=unit, inputs=inputs, check=check, label=label, fmt=fmt)
    v = value if isinstance(value, str) else (fmt.format(value) if fmt else f"{value:.4g}")
    print(f"{key:<38} {v:>14} {unit:<8} | {check}")


def load(p):
    return yaml.safe_load(open(CFG / p, encoding="utf-8"))


prop, aocs, tcs, eps, geo, pay, sim = (load("subsystems/prop.yaml"), load("subsystems/aocs.yaml"), load("subsystems/tcs.yaml"),
                                       load("subsystems/eps.yaml"), load("geometry.yaml"), load("subsystems/payload.yaml"),
                                       load("simulation.yaml"))


PROP_DRY_KG = 0.82         # iodine thruster dry, tcs.yaml mass comment (iodine baseline 2026-12-04)
FORMER_PROP_DRY_KG = 1.15  # former LMP-103S module, tcs.yaml at commit 300f32c (comparison only)


def mass():
    print("\n== W Mass ==")
    dry, mp = prop["sc_dry_mass_kg"], prop["propellant_mass_kg"]
    wet = dry + mp
    rec("W.wet_kg", wet, "kg", "prop.yaml 12.0 + 0.378 iodine", "H6.1", fmt="{:.3f}")
    rec("W.over_cds_kg", wet - 12.0, "kg", "CDS-14.1 Table 1 6U 12.00 kg", f"{100*(wet-12)/12:.1f} %", fmt="{:.3f}")
    rec("W.over_cds_pct", 100 * (wet - 12.0) / 12.0, "%", "", "", fmt="{:.1f}")
    nodes = sum(n["mass_kg"] for n in tcs["network"]["nodes"] if "mass_kg" in n)
    rec("W.node_masses_kg", nodes, "kg", "tcs.yaml nodes with mass_kg", "", fmt="{:.2f}")
    roll = nodes + 0.5 + 0.1 + PROP_DRY_KG
    rec("W.rollup_dry_kg", roll, "kg", "+ battery 0.5 + bracket 0.1 + iodine thruster dry 0.82 (tcs.yaml comments)", "former module 1.15 kg gave 11.23 kg", fmt="{:.2f}")
    rec("W.unallocated_kg", dry - roll, "kg", "12.0 - roll-up", "0.77 kg + 0.33 kg saved against the former module (prop.yaml)", fmt="{:.2f}")
    rec("W.former_rollup_dry_kg", nodes + 0.5 + 0.1 + FORMER_PROP_DRY_KG, "kg", "same with the former 1.15 kg monopropellant module (tcs.yaml at 300f32c)", "comparison only", fmt="{:.2f}")
    rec("W.imager_delta_kg", 1.26 - 1.10, "kg", "TriScape100 product page 1.26 vs configured 1.10 (S1 E-14)", f"{100*0.16/(dry-roll):.0f} % of the unallocated mass", fmt="{:.2f}")
    rec("W.gevs_tol_g", 0.002 * wet * 1e3, "g", "GEVS 1.13 weight +/-0.2 %", "V1-X12 asks +/-5 g", fmt="{:.1f}")
    return wet, dry, roll


def cg(wet, dry):
    print("\n== G Centre of gravity (S1 E-10 layout) ==")
    unalloc = dry - (sum(n["mass_kg"] for n in tcs["network"]["nodes"] if "mass_kg" in n) + 0.6 + PROP_DRY_KG)
    items = [("structure", 3.20, (0, 0, 0)), ("unallocated", unalloc, (0, 0, 0)),
             ("panel_px", 0.42, (0.05, 0, 0)), ("panel_mx", 0.42, (-0.05, 0, 0)),
             ("panel_py", 0.19, (0, 0.113, 0)), ("panel_my", 0.19, (0, -0.113, 0)),
             ("panel_pz", 0.12, (0, 0, 0.183)), ("panel_mz", 0.15, (0, 0, -0.183)),
             ("wing_py", 1.07, (0, 0.123, 0)), ("wing_my", 1.07, (0, -0.123, 0)),
             ("imager", 1.10, (0, 0, -0.095)), ("prop_dry", PROP_DRY_KG, (0, 0, 0.052)),
             ("battery", 0.60, (0, -0.075, -0.090)), ("obc", 0.35, (0, 0.075, -0.090)),
             ("ttc", 0.30, (0, 0.075, 0.100)), ("aocs", 0.90, (0, -0.075, 0.100))]
    m = np.array([i[1] for i in items]); r = np.array([i[2] for i in items], dtype=float)
    rec("G.layout_dry_kg", float(m.sum()), "kg", f"S1 E-10 items incl. {unalloc:.2f} kg unallocated at centre", "= 12.00 kg", fmt="{:.2f}")
    cg_dry = (m[:, None] * r).sum(0) / m.sum()
    mw = np.append(m, prop["propellant_mass_kg"]); rw = np.vstack([r, [0, 0, 0.052]])
    cg_wet = (mw[:, None] * rw).sum(0) / mw.sum()
    rec("G.cg_wet_mm", f"({1e3*cg_wet[0]:.1f}, {1e3*cg_wet[1]:.1f}, {1e3*cg_wet[2]:.1f})", "mm", "body axes, origin geometric centre", "S1 ch12_mass_properties (0, -5.15, -1.07)")
    rec("G.cg_dry_mm", f"({1e3*cg_dry[0]:.1f}, {1e3*cg_dry[1]:.1f}, {1e3*cg_dry[2]:.1f})", "mm", "body axes", "S1 ch12_mass_properties (0, -5.31, -2.74)")
    # CDS axes: body Y -> CDS X (+/-45 mm), body X -> CDS Y (+/-20 mm), body Z -> CDS Z (+/-70 mm)
    box = {"CDS X (body Y)": (cg_wet[1], 0.045), "CDS Y (body X)": (cg_wet[0], 0.020), "CDS Z (body Z)": (cg_wet[2], 0.070)}
    for k, (v, lim) in box.items():
        key = k.split()[1]
        rec(f"G.margin_cds_{key}_mm", 1e3 * (lim - abs(v)), "mm", f"{k}: limit +/-{lim*1e3:.0f} mm", f"used {100*abs(v)/lim:.0f} % of the half-width", fmt="{:.1f}")
    # propellant moved to the thruster end (problem 1): from module centroid (0,0,0.052) to (-0.04,0,0.052)
    shift = prop["propellant_mass_kg"] * (-0.04) / wet
    rec("G.prop_shift_x_mm", 1e3 * shift, "mm", f"{prop['propellant_mass_kg']:.3f} kg iodine moved 40 mm towards -X", "CDS Y limit +/-20 mm", fmt="{:.2f}")
    # CG from 3 load cells at radius 0.25 m, 120 deg, each +/-0.02 % of 50 N FS [ASSUMPTION]
    W = wet * G0
    Rr = 0.25; dF = 0.0002 * 50.0
    ang = np.radians([90, 210, 330]); x = Rr * np.cos(ang)
    dx = math.sqrt(((x - 0) ** 2).sum()) * dF / W
    rec("G.loadcell_err_mm", 1e3 * dx, "mm", "sqrt(sum x_i^2) dF / W, 3 cells at 0.25 m, dF 0.01 N", "negligible against fixture datum error", fmt="{:.3f}")
    datum = math.sqrt(0.5 ** 2 + 0.3 ** 2 + 0.5 ** 2)
    rec("G.cg_budget_mm", datum, "mm", "RSS: datum transfer 0.5, table axis 0.3, fixture tare 0.5 mm [ASSUMPTIONS]", "V1-X12 +/-1 mm; GEVS 1.13 +/-1.5 mm", fmt="{:.2f}")
    return cg_wet


def inertia():
    print("\n== I Inertia ==")
    Iz = aocs["mass_properties"]["inertia_kgm2"]
    Ist = np.array(Iz, dtype=float)
    diag = np.diag(Ist)
    rec("I.stowed_diag", f"{diag[0]:.3f}, {diag[1]:.3f}, {diag[2]:.3f}", "kg m2", "aocs.yaml tensor (stowed per S1 E-15 / S4 E1)", "uniform 12 kg box 0.185, 0.144, 0.061 (S1)")
    # torsion pendulum about body Z: I_f fixture 0.020 kg m2 [ASSUMPTION], target period 3 s with payload
    If = 0.020; Is = diag[2]; T_target = 3.0
    k = 4 * math.pi ** 2 * (Is + If) / T_target ** 2
    Tf = 2 * math.pi * math.sqrt(If / k)
    rec("I.k_Nm_rad", k, "N m/rad", "4 pi^2 (I_s + I_f)/T^2, T = 3 s", "", fmt="{:.4f}")
    rec("I.T_fixture_s", Tf, "s", "fixture alone", "", fmt="{:.3f}")
    # error budget: timing over n periods, resolution dt; k known to dk/k via a reference body
    n, dt, dk = 20, 1e-3, 0.005
    dT = dt / n
    T = T_target
    # I_s = k/(4pi^2) (T^2 - Tf^2); partials
    dI_T = k / (4 * math.pi ** 2) * 2 * T * dT
    dI_Tf = k / (4 * math.pi ** 2) * 2 * Tf * dT
    dI_k = Is * dk
    rel = math.sqrt(dI_T ** 2 + dI_Tf ** 2 + dI_k ** 2) / Is
    rec("I.err_timing_pct", 100 * math.sqrt(dI_T ** 2 + dI_Tf ** 2) / Is, "%", f"{n} periods timed to {dt*1e3:.0f} ms", "", fmt="{:.3f}")
    rec("I.err_total_pct", 100 * rel, "%", "RSS timing + 0.5 % stiffness calibration", "GEVS 1.13 +/-1.5 %; V1-X12 +/-5 %", fmt="{:.2f}")
    # sensitivity: a 1 mm error in the axis offset d adds m d^2 (parallel axis) -> relative error
    for d in (0.001, 0.005):
        rec(f"I.axis_offset_{int(d*1e3)}mm_pct", 100 * (prop["sc_dry_mass_kg"] + prop["propellant_mass_kg"]) * d ** 2 / Is, "%", f"m d^2 / I_zz for d = {d*1e3:.0f} mm", "rotation axis must pass through the CG", fmt="{:.3f}")
    # deployed tensor from stowed + wing relocation (thin plates)
    mw = 1.07; Ly, Lz, Lx = 0.418, 0.342, 0.0
    yc = 0.113 + Ly / 2
    dep = np.array([mw * (yc ** 2 + Ly ** 2 / 12 + Lz ** 2 / 12), mw * (Lz ** 2 / 12), mw * (yc ** 2 + Ly ** 2 / 12)]) * 2
    ys = 0.123; sx, sz = 0.010, 0.342   # stowed stack 10 mm thick (S1 E-10), 342 mm long
    sto = np.array([mw * (ys ** 2 + sz ** 2 / 12), mw * (sx ** 2 / 12 + sz ** 2 / 12), mw * (ys ** 2 + sx ** 2 / 12)]) * 2
    Idep = diag - sto + dep
    rec("I.deployed_diag", f"{Idep[0]:.2f}, {Idep[1]:.2f}, {Idep[2]:.2f}", "kg m2", "stowed - stowed wings + deployed wings (thin plates)", "S4 E1 0.43, 0.14, 0.30")
    s4 = np.array([0.43, 0.14, 0.30])
    rec("I.deployed_vs_S4_pct", f"{100*(Idep[0]/s4[0]-1):+.0f}, {100*(Idep[1]/s4[1]-1):+.0f}, {100*(Idep[2]/s4[2]-1):+.0f}", "%", "difference from S4 E1", "S4 owns the value")


def deploy():
    print("\n== D Deployment ==")
    mp = 0.535; rcg = 0.209 / 2
    rec("D.gravity_torque_Nm", mp * G0 * rcg, "N m", "0.535 kg panel x g x 0.105 m (hinge axis horizontal)", "S1 H4.2 panel mass", fmt="{:.3f}")
    # off-loading residuals: trolley rolling friction 0.002 [ASSUMPTION]; rig level 0.1 deg
    rec("D.offload_friction_mNm", 1e3 * 0.002 * mp * G0 * rcg, "mN m", "mu 0.002 x panel weight x 0.105 m", "", fmt="{:.2f}")
    rec("D.offload_level_mNm", 1e3 * mp * G0 * math.sin(math.radians(0.1)) * rcg, "mN m", "0.1 deg out of level", "", fmt="{:.2f}")
    # torque margin, GEVS 2.4.5.3: TM = Tavail/(FSk Tk + FSv Tv) - 1, FSk 1.5, FSv 2.0 at test
    Ta, Tk, Tv = 60e-3, 5e-3, 12e-3   # [ASSUMPTION: illustrative measured values, worst case of travel]
    tm = Ta / (1.5 * Tk + 2.0 * Tv) - 1
    rec("D.TM_ambient", tm, "-", "Tavail 60, Tknown 5, Tvar 12 mN m (illustrative)", "> 0 required (GEVS 2.4.5.3)", label="calculated (assumed inputs)", fmt="{:.2f}")
    Tv_cold = Tv * 1.8   # friction and harness stiffening cold [ASSUMPTION x1.8]
    tm_c = Ta / (1.5 * Tk + 2.0 * Tv_cold) - 1
    rec("D.TM_cold", tm_c, "-", "Tvar x 1.8 at the cold predicted temperature", "still > 0", label="calculated (assumed inputs)", fmt="{:.2f}")
    tv_zero = (Ta - 1.5 * Tk) / 2.0
    rec("D.Tvar_at_TM0_mNm", 1e3 * tv_zero, "mN m", "variable torque at which TM = 0", f"{tv_zero/Tv:.1f} x the ambient value", fmt="{:.1f}")
    # timeline
    ts = sim["phases"]["separation_timer_s"]
    rec("D.sep_timer_min", ts / 60, "min", "simulation.yaml phases.separation_timer_s", "CDS 2.4.4 deployables >= 30 min", label="read", fmt="{:.0f}")
    rec("D.beacon_start_min", 31.0, "min", "O1 Ch. 14 (timer + boot)", "CDS 2.4.5 >= 45 min", label="read (O1)", fmt="{:.0f}")
    rec("D.rf_deficit_min", 45.0 - 31.0, "min", "45 - 31", "V1-X16 deviation", fmt="{:.0f}")
    rec("D.wing_deploy_s", eps["solar_panels"]["wing_deploy_time_s"], "s", "eps.yaml wing_deploy_time_s", "LEOP-004 verifies 0x0144 = 0x03 within 45 s", label="read", fmt="{:.0f}")
    rec("D.wing_burn_energy_Wh", 2 * 2.0 * 28.8 * 30 / 3600, "Wh", "2 wings x ~2 A x 28.8 V x 30 s (LEOP-004 note)", f"{100*2*2*28.8*30/3600/100:.1f} % of 100 Wh", fmt="{:.2f}")


def align():
    print("\n== A Alignment ==")
    ifov = pay["pixel_pitch_um"] * 1e-6 / (pay["focal_length_mm"] * 1e-3)
    h = 513e3
    rec("A.ifov_urad", ifov * 1e6, "urad", "5.5 um / 84.5 mm", f"{ifov/ARCSEC:.1f} arcsec", fmt="{:.1f}")
    rec("A.ifov_arcsec", ifov / ARCSEC, "arcsec", "", "", fmt="{:.1f}")
    rec("A.gsd_m", ifov * h, "m", "IFOV x 513 km at nadir", "", fmt="{:.1f}")
    rec("A.m_per_arcsec", h * ARCSEC, "m", "513 km x 1 arcsec", "", fmt="{:.2f}")
    sig = 0.020 * 3600
    rec("A.nominal_sigma_arcsec", sig, "arcsec", "aocs.yaml NOMINAL pointing_sigma_deg 0.020", "", label="read", fmt="{:.0f}")
    rec("A.nominal_sigma_m", sig * h * ARCSEC, "m", "at nadir", "", fmt="{:.0f}")
    # alignment knowledge budget [ASSUMPTIONS: theodolite autocollimation 5", cube-to-ST bond 10",
    # imager cube-to-boresight 10", launch/thermal shift 15" (allocation), config misalign 15" is the ST internal]
    terms = {"theodolite measurement (each of 2 cubes)": 5 * math.sqrt(2), "ST cube to ST frame": 10.0,
             "imager cube to imager boresight": 10.0, "post-launch and thermoelastic shift": 15.0}
    tot = math.sqrt(sum(v ** 2 for v in terms.values()))
    for key, (k, v) in zip(("theodolite", "st_cube", "imager_cube", "shift"), terms.items()):
        rec(f"A.term_{key}", v, "arcsec", k, "", label="assumed", fmt="{:.1f}")
    rec("A.budget_rss_arcsec", tot, "arcsec", "RSS of the four terms", f"{100*tot/sig:.0f} % of the 72 arcsec pointing sigma", fmt="{:.1f}")
    rec("A.budget_geoloc_m", tot * h * ARCSEC, "m", "at nadir", f"{tot*h*ARCSEC/(ifov*h):.1f} GSD", fmt="{:.0f}")
    rec("A.budget_gsd", tot * ARCSEC / ifov, "GSD", "", "", fmt="{:.1f}")
    rec("A.st_misalign_cfg_arcsec", aocs["sensors"]["star_tracker"]["misalign_arcsec"], "arcsec", "aocs.yaml star_tracker.misalign_arcsec", "simulated after calibration", label="read", fmt="{:.0f}")


def text_values():
    print("\n== P Values quoted in the text and problem answers ==")
    mp, rcg = 0.535, 0.209 / 2
    tg = mp * G0 * rcg
    rec("P.gravity_over_spring", tg / 60e-3, "-", "0.548 N m / 60 mN m", "", fmt="{:.1f}")
    fr, lv = 0.002 * mp * G0 * rcg, mp * G0 * math.sin(math.radians(0.1)) * rcg
    rec("P.residuals_pct_spring", 100 * (fr + lv) / 60e-3, "%", "(friction + level) / 60 mN m", "", fmt="{:.1f}")
    rec("P.residual_each_max_pct", 100 * max(fr, lv) / 60e-3, "%", "largest single residual / spring", "under 2 %", fmt="{:.1f}")
    rec("P.p2_friction_mu002_mNm", 1e3 * 0.02 * mp * G0 * rcg, "mN m", "mu 0.02", "", fmt="{:.1f}")
    rec("P.p2_friction_mu002_pct", 100 * 0.02 * mp * G0 * rcg / 60e-3, "%", "of 60 mN m", "", fmt="{:.0f}")
    rec("P.tvar_cold_mNm", 12 * 1.8, "mN m", "12 x 1.8", "", fmt="{:.1f}")
    wet = prop["sc_dry_mass_kg"] + prop["propellant_mass_kg"]
    ua = R["W.unallocated_kg"]["value"]
    rec("P.unalloc_pct_wet", 100 * ua / wet, "%", f"{ua:.2f} / {wet:.3f}", "", fmt="{:.1f}")
    rec("P.unalloc_cg_shift_mm", 1e3 * ua * 0.045 / wet, "mm", f"{ua:.2f} kg at 45 mm", "", fmt="{:.1f}")
    sh = abs(R["G.prop_shift_x_mm"]["value"])
    rec("P.p1_pct_halfwidth", 100 * sh / 20, "%", f"{sh:.2f} / 20 mm", "", fmt="{:.1f}")
    terms = [5 * math.sqrt(2), 10.0, 10.0]
    rec("P.budget_no_shift_arcsec", math.sqrt(sum(t * t for t in terms)), "arcsec", "RSS without the 15 arcsec shift", "", fmt="{:.1f}")
    rec("P.threshold_arcsec", 21.8 / 3, "arcsec", "a third of the budget", "", fmt="{:.1f}")
    rec("P.p3_third_sigma_arcsec", 72 / 3, "arcsec", "72 / 3", "", fmt="{:.0f}")
    # Problem 6: 10 ms stopwatch, 20 periods
    k = 0.3509; T = 3.0; Is = 0.060; Tf = 1.5
    dT = 10e-3 / 20
    e = math.sqrt((k / (4 * math.pi ** 2) * 2 * T * dT) ** 2 + (k / (4 * math.pi ** 2) * 2 * Tf * dT) ** 2) / Is
    rec("P.p6_timing_10ms_pct", 100 * e, "%", "10 ms over 20 periods", "", fmt="{:.2f}")
    # Problem 7: imager 1.26 kg
    rem = ua - 0.16
    rec("P.p7_unalloc_left_kg", rem, "kg", f"{ua:.2f} - 0.16", "", fmt="{:.2f}")
    rec("P.p7_dry_kg", 12.0 + 0.16, "kg", "12.0 + 0.16", "", fmt="{:.2f}")
    mp7 = prop["propellant_mass_kg"]
    rec("P.p7_wet_kg", 12.0 + 0.16 + mp7, "kg", f"+ {mp7:.3f} iodine", "", fmt="{:.3f}")
    rec("P.p7_over_cds_pct", 100 * (12.16 + mp7 - 12.0) / 12.0, "%", "", "", fmt="{:.1f}")


def main():
    wet, dry, roll = mass(); cg(wet, dry); inertia(); deploy(); align(); text_values()
    with open(HERE / "ch12_mass_deploy_align.json", "w", encoding="utf-8") as fh:
        json.dump(R, fh, indent=1, default=float)
    lines = ["# V1 Chapter 12 — number log", "",
             "Generated by `analysis/ch12_mass_deploy_align.py` (rerun to refresh). Inputs: `prop.yaml`, `tcs.yaml` "
             "network masses, `aocs.yaml` (inertia, pointing, star-tracker misalignment), `eps.yaml`, `payload.yaml`, "
             "`simulation.yaml`, `geometry.yaml`; S1 E-10 unit layout, S1 E-14/E-15, S4 E1; CDS-14.1 Tables 1 and 2; "
             "GEVS §1.13 and §2.4.5.3. Assumptions are marked in the Label column and in the script.", "",
             "| ID | Value | Unit | Inputs | Independent check | Label |", "|---|---|---|---|---|---|"]
    for k, v in R.items():
        val = v["value"] if isinstance(v["value"], str) else (v["fmt"].format(v["value"]) if v["fmt"] else f"{v['value']:.4g}")
        lines.append(f"| {k} | {val} | {v['unit']} | {v['inputs']} | {v['check']} | {v['label']} |")
    (HERE / "NUMBERS_ch12.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\n{len(R)} numbers -> NUMBERS_ch12.md")


if __name__ == "__main__":
    main()
