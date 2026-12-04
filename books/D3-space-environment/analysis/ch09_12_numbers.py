#!/usr/bin/env python3
"""Write NUMBERS_ch09.md ... NUMBERS_ch12.md from the JSON outputs of the chapter
scripts, so the number logs cannot drift from the scripts. Run after the chapter
scripts:  python3 analysis/ch09_12_numbers.py
"""
import json
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
J = lambda n: json.loads((HERE / n).read_text())


def g(d, path):
    for k in path.split("/"):
        d = d[k]
    return d


def fmt(v):
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, (int,)) and not isinstance(v, bool):
        return str(v)
    if isinstance(v, float):
        a = abs(v)
        if a != 0 and (a < 1e-2 or a >= 1e5):
            return f"{v:.3e}"
        return f"{v:.4g}"
    return str(v)


def table(rows, src):
    out = ["| ID | Quantity | Value | Unit | Label | Check |", "|---|---|---|---|---|---|"]
    for r in rows:
        rid, q, (fname, path), unit, lab, chk = r
        v = g(src[fname], path)
        out.append(f"| {rid} | {q} | {fmt(v)} | {unit} | {lab} | {chk} |")
    return "\n".join(out)


def write(ch, title, intro, sections, src):
    lines = [f"# D3 Chapter {ch} — number log ({title})", "",
             f"Generated {date.today().isoformat()} by `analysis/ch09_12_numbers.py` from the JSON outputs of the "
             "chapter scripts. Labels: **C** calculated, **E** estimated, **A** assumed. Every value quoted in the "
             f"chapter is in this file; rerun the scripts and this generator before quoting.", "", intro, ""]
    for head, rows in sections:
        lines += [f"## {head}", "", table(rows, src), ""]
    (HERE / f"NUMBERS_ch{ch}.md").write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------- chapter 9
c9 = {"m": J("ch09_charging.out.json"), "p": J("ch09_problems.out.json")}
F9 = "ch09_charging.py"
write("09", "plasma and charging",
      "Scripts: `analysis/ch09_charging.py` (main run, about 90 s; PyIRI, IRBEM via SpacePy, SGP4) and "
      "`analysis/ch09_problems.py`. Track: TLE epoch 2026-08-20T12:00Z, 24 h, 30 s, WGS-84.\n\n"
      "Assumptions: [ASSUMPTION: Te = 0.2 eV, 0.1–0.3 eV sensitivity, top of NASA-HDBK-4006A range]; "
      "[ASSUMPTION: Ti = 0.1 eV for the stationary limit]; [ASSUMPTION: photoelectron current 2e-5 A/m² on 0.10 m²]; "
      "[ASSUMPTION: exposed interconnect area 0.5 % of cell area]; [ASSUMPTION: polymer relative permittivity 3]; "
      "Al density 2.70 g/cm³; isotropic electron flux, one-sided current = omni/4; CSDA range at normal incidence.",
      [("§9a Plasma along the track", [
          ("N9-01", "ne median, F10.7=70", ("m", "9a_plasma/F70/ne_median_m3"), "m⁻³", "C", "Model output; F70<F140<F200 monotonic"),
          ("N9-02", "ne min / max, F10.7=70", ("m", "9a_plasma/F70/ne_min_m3"), "m⁻³", "C", "max in next row"),
          ("N9-02b", "ne max, F10.7=70", ("m", "9a_plasma/F70/ne_max_m3"), "m⁻³", "C", ""),
          ("N9-03", "ne min, F10.7=140", ("m", "9a_plasma/F140/ne_min_m3"), "m⁻³", "C", "Within HDBK-4006A Table 1 envelope (≤1e12 m⁻³ at F2 peak)"),
          ("N9-04", "ne median, F10.7=140", ("m", "9a_plasma/F140/ne_median_m3"), "m⁻³", "C", ""),
          ("N9-04b", "ne mean, F10.7=140", ("m", "9a_plasma/F140/ne_mean_m3"), "m⁻³", "C", ""),
          ("N9-05", "ne max, F10.7=140", ("m", "9a_plasma/F140/ne_max_m3"), "m⁻³", "C", "Below F2 peak 1e12 m⁻³ (HDBK) as expected above the peak"),
          ("N9-05b", "ne median sunlit / umbra, F140", ("m", "9a_plasma/F140/ne_median_sunlit_m3"), "m⁻³", "C", "umbra next row"),
          ("N9-05c", "ne median umbra, F140", ("m", "9a_plasma/F140/ne_median_umbra_m3"), "m⁻³", "C", ""),
          ("N9-06", "ne min / median / max, F10.7=200", ("m", "9a_plasma/F200/ne_median_m3"), "m⁻³", "C", "median shown; min 1.4e10, max 1.43e12 in JSON"),
          ("N9-06b", "ne max, F10.7=200", ("m", "9a_plasma/F200/ne_max_m3"), "m⁻³", "C", ""),
          ("N9-07", "Density swing max/min, F140", ("p", "derived_text/density_swing_F140_max_over_min"), "—", "C", ""),
          ("N9-08", "Median ratio F200/F70", ("p", "derived_text/median_ratio_F200_over_F70"), "—", "C", ""),
          ("N9-09", "Umbra fraction of track", ("m", "inputs/umbra_fraction"), "—", "C", "O1 eclipse fraction 0.351–0.372 ✓"),
          ("N9-10", "Debye length, median F140, SI formula", ("m", "9a_debye/F140_median/lambda_D_mm_SI"), "mm", "C", "HDBK form next row (two routes)"),
          ("N9-10b", "Debye length, median F140, HDBK 743√(T/n)", ("m", "9a_debye/F140_median/lambda_D_mm_HDBK"), "mm", "C", "Agrees with SI to 0.05 %"),
          ("N9-11", "Debye length at track max ne", ("m", "9a_debye/F140_max/lambda_D_mm_SI"), "mm", "C", ""),
          ("N9-11b", "Debye length at track min ne", ("m", "9a_debye/F140_min/lambda_D_mm_SI"), "mm", "C", ""),
          ("N9-11c", "Debye length median, Te 0.1 / 0.3 eV", ("m", "9a_debye/F140_median/lambda_D_mm_Te0p1"), "mm", "C", "0.3 eV: see JSON (13.5 mm)"),
          ("N9-11d", "Debye length median, Te 0.3 eV", ("m", "9a_debye/F140_median/lambda_D_mm_Te0p3"), "mm", "C", ""),
      ]),
       ("§9b Body floating potential", [
          ("N9-12", "Electron flux speed sqrt(kTe/2πme), 0.2 eV", ("m", "9b_body_float/v_e_flux_m_s"), "m/s", "C", "Dimensional check ✓"),
          ("N9-12b", "Ram speed (track mean)", ("m", "9b_body_float/v_ram_m_s"), "m/s", "C", "= NUMBERS.md H1 7.685 km/s ✓"),
          ("N9-12c", "Ram/total area ratio (body)", ("m", "9b_body_float/ram_to_total_ratio"), "—", "C", "0.0827/0.2838"),
          ("N9-13", "Floating potential, dark (all densities)", ("m", "9b_body_float/median/phi_dark_V"), "V", "C", "Closed form equal (density cancels) ✓"),
          ("N9-13b", "Floating potential sunlit, min density", ("m", "9b_body_float/min/phi_sunlit_V"), "V", "C", "photoemission assumed"),
          ("N9-13c", "Floating potential sunlit, median", ("m", "9b_body_float/median/phi_sunlit_V"), "V", "C", ""),
          ("N9-13d", "Floating potential sunlit, max", ("m", "9b_body_float/max/phi_sunlit_V"), "V", "C", ""),
          ("N9-13e", "Limit: stationary sphere O+, Te=Ti (closed form)", ("m", "9b_body_float/limit_stationary_sphere_Te_eq_Ti_V"), "V", "C", "Numeric next row agrees ✓"),
          ("N9-13f", "Limit: numeric solution", ("m", "9b_body_float/limit_numeric_check_V"), "V", "C", ""),
          ("N9-13g", "O+ thermal speed sqrt(2kT/m), 0.1 eV", ("p", "derived_text/O_ion_thermal_speed_0p1eV_m_s"), "m/s", "C", ""),
          ("N9-13h", "Mass ratio O+/e", ("p", "derived_text/mass_ratio_Oplus_to_e"), "—", "C", ""),
      ]),
       ("§9c Negatively grounded array", [
          ("N9-14", "Fraction ve/(v+ve), Te 0.2 eV", ("m", "9c_array_float/closed_form_fraction"), "—", "C", "HDBK-4006A rule 0.90 ✓"),
          ("N9-14b", "Fraction, Te 0.1 eV", ("m", "9c_array_float/fraction_Te0p1"), "—", "C", ""),
          ("N9-14c", "Fraction, Te 0.3 eV", ("m", "9c_array_float/fraction_Te0p3"), "—", "C", ""),
          ("N9-15", "Structure potential, numeric, ratio 0, 33.6 V", ("m", "9c_array_float/phi_struct_numeric_ratio0_V"), "V", "C", "Closed form next row; differ 0.59 %"),
          ("N9-16", "Structure potential, closed form, 33.6 V", ("m", "9c_array_float/phi_struct_closed_form_V"), "V", "C", ""),
          ("N9-16b", "Closed vs numeric difference", ("p", "derived_text/array_closed_vs_numeric_pct"), "%", "C", ""),
          ("N9-17", "Structure potential, closed form, 24.0 V", ("m", "9c_array_float/phi_struct_at_24V_closed_V"), "V", "C", ""),
          ("N9-18", "Sweep ratio 0.3", ("m", "9c_array_float/sweep_struct_to_ic_area_ratio_at_33p6V/0.3/phi_struct_V"), "V", "C", "Monotonic towards body float ✓"),
          ("N9-18b", "Sweep ratio 1", ("m", "9c_array_float/sweep_struct_to_ic_area_ratio_at_33p6V/1.0/phi_struct_V"), "V", "C", ""),
          ("N9-18c", "Sweep ratio 3", ("m", "9c_array_float/sweep_struct_to_ic_area_ratio_at_33p6V/3.0/phi_struct_V"), "V", "C", ""),
          ("N9-18d", "Sweep ratio 10", ("m", "9c_array_float/sweep_struct_to_ic_area_ratio_at_33p6V/10.0/phi_struct_V"), "V", "C", ""),
          ("N9-18e", "Sweep ratio 100", ("m", "9c_array_float/sweep_struct_to_ic_area_ratio_at_33p6V/100.0/phi_struct_V"), "V", "C", "→ body float −0.70 V limit ✓"),
          ("N9-19", "Max string voltage for −75 V", ("m", "9c_array_float/string_voltage_limit_for_arc_threshold_V"), "V", "C", "75/0.907"),
          ("N9-20", "Margin factor vs −75 V at 33.6 V", ("m", "9c_array_float/margin_factor_vs_arc_threshold"), "—", "C", ""),
          ("N9-20b", "Exposed interconnect area (assumed)", ("m", "9c_array_float/a_ic_m2_assumed"), "m²", "A", "0.5 % of 0.438 m²"),
      ]),
       ("§9d Auroral exposure", [
          ("N9-23", "Auroral crossings per day (60–75° inv. lat.)", ("m", "9d_auroral/auroral_crossings_per_day"), "—", "C", "Upper bound 4/orbit = 61 ✓"),
          ("N9-24", "Crossings mostly in umbra", ("m", "9d_auroral/auroral_crossings_in_umbra"), "—", "C", "August; seasonal"),
          ("N9-25", "Auroral minutes in umbra per day", ("m", "9d_auroral/auroral_minutes_in_umbra_per_day"), "min", "C", ""),
          ("N9-26", "Time fraction auroral zone", ("m", "9d_auroral/auroral_time_fraction"), "—", "C", ""),
          ("N9-27", "Time fraction polar cap", ("m", "9d_auroral/polar_cap_time_fraction"), "—", "C", ""),
          ("N9-28", "Time fraction ≥60°", ("m", "9d_auroral/above_60_time_fraction"), "—", "C", "= sum of two rows above ✓"),
          ("N9-29", "Mean crossing duration", ("m", "9d_auroral/auroral_crossing_duration_min_mean"), "min", "C", ""),
          ("N9-30", "Longest crossing", ("m", "9d_auroral/auroral_crossing_duration_min_max"), "min", "C", ""),
      ]),
       ("§9e Grounding limits (R < 2e9/A, NASA-HDBK-4002B Eq. 11)", [
          ("N9-31", "+X Z-93 area", ("m", "9e_grounding/panel_px_a0.17/area_cm2"), "cm²", "C", ""),
          ("N9-31b", "+X Z-93 R_max", ("m", "9e_grounding/panel_px_a0.17/R_max_ohm"), "Ω", "C", "2e9/223 ✓"),
          ("N9-31c", "Wing back R_max", ("m", "9e_grounding/wing_py_back_a0.75/R_max_ohm"), "Ω", "C", ""),
          ("N9-31d", "Wing cells R_max", ("m", "9e_grounding/wing_py_front_a0.91/R_max_ohm"), "Ω", "C", ""),
          ("N9-31e", "−Z baffle R_max", ("m", "9e_grounding/panel_mz_a0.9/R_max_ohm"), "Ω", "C", ""),
          ("N9-32", "Area where 1e7 Ω rule equals Eq. 11", ("p", "derived_text/area_where_1e7_rule_equals_eq11_cm2"), "cm²", "C", ""),
      ]),
       ("§9f Internal charging (AE-8 via IRBEM, ESTAR)", [
          ("N9-33", "ESTAR CSDA range at 1 MeV (reproduced)", ("m", "9f_check_estar_1MeV_g_cm2"), "g/cm²", "C", "Table value 0.5546 exactly ✓"),
          ("N9-34", "Penetration energy, 2.5 mm Al", ("m", "9f_internal/2.5mm/E_pen_MeV"), "MeV", "C", "Between ESTAR 1.0 and 1.25 MeV ✓"),
          ("N9-35", "J orbit average, 2.5 mm, AE-8 MAX", ("m", "9f_internal/2.5mm/J_mean_pA_cm2"), "pA/cm²", "C", "AE-8 MIN lower ✓"),
          ("N9-36", "J peak, 2.5 mm", ("m", "9f_internal/2.5mm/J_peak_pA_cm2"), "pA/cm²", "C", ""),
          ("N9-37", "J worst 10-h, 2.5 mm", ("m", "9f_internal/2.5mm/J_worst10h_pA_cm2"), "pA/cm²", "C", "≥ orbit average ✓"),
          ("N9-38", "Fluence worst 10 h, 2.5 mm", ("m", "9f_internal/2.5mm/fluence_worst10h_e_cm2"), "cm⁻²", "C", ""),
          ("N9-39", "J orbit average AE-8 MIN, 2.5 mm", ("m", "9f_internal/2.5mm/J_mean_AE8MIN_pA_cm2"), "pA/cm²", "C", ""),
          ("N9-40", "Time fraction flux>0 behind 2.5 mm", ("m", "9f_internal/2.5mm/time_fraction_flux_gt0"), "—", "C", ""),
          ("N9-41", "J orbit average 0.5 mm", ("m", "9f_internal/0.5mm/J_mean_pA_cm2"), "pA/cm²", "C", "Monotonic in thickness ✓"),
          ("N9-41b", "J peak 0.5 mm", ("m", "9f_internal/0.5mm/J_peak_pA_cm2"), "pA/cm²", "C", ""),
          ("N9-41c", "J orbit average 1.0 / 1.5 mm", ("m", "9f_internal/1.0mm/J_mean_pA_cm2"), "pA/cm²", "C", "1.5 mm: 1.52e-4"),
          ("N9-41d", "J orbit average 1.5 mm", ("m", "9f_internal/1.5mm/J_mean_pA_cm2"), "pA/cm²", "C", ""),
          ("N9-42", "J orbit average 3.3 mm (130 mil)", ("m", "9f_internal/3.3mm/J_mean_pA_cm2"), "pA/cm²", "C", ""),
          ("N9-43", "J orbit average 5 mm", ("m", "9f_internal/5.0mm/J_mean_pA_cm2"), "pA/cm²", "C", ""),
          ("N9-44", "Guideline / mean, 2.5 mm", ("m", "9f_derived/ratio_guideline_to_mean_2p5mm"), "—", "C", ""),
          ("N9-44b", "Guideline / worst 10 h", ("m", "9f_derived/ratio_guideline_to_worst10h_2p5mm"), "—", "C", ""),
          ("N9-44c", "Guideline / peak", ("m", "9f_derived/ratio_guideline_to_peak_2p5mm"), "—", "C", ""),
          ("N9-44d", "Fluence criterion / worst 10 h", ("m", "9f_derived/ratio_fluence10h_criterion_to_worst_2p5mm"), "—", "C", ""),
          ("N9-44e", "AE-8 MAX >1.50 MeV orbit avg (this script)", ("p", "derived_text/ch09_AE8MAX_gt1p4996MeV_orbit_avg_cm2_s"), "cm⁻² s⁻¹", "C", "Ch. 3 run next row ✓"),
          ("N9-44f", "AE-8 MAX >1.5 MeV orbit avg (Ch. 3 script)", ("p", "derived_text/ch03_AE8MAX_gt1p5MeV_orbit_avg_cm2_s"), "cm⁻² s⁻¹", "C", "independent sampling"),
          ("N9-45", "τ = ε0 εr ρ, ρ=1e16 Ω cm", ("m", "9f_derived/tau_1e16_min"), "min", "C", "1e12: 0.27 s; 1e14: 27 s"),
          ("N9-45b", "τ, ρ=1e18 Ω cm", ("m", "9f_derived/tau_1e18_h"), "h", "C", ""),
          ("N9-45c", "0.1 pA/cm² as electron flux", ("m", "9f_guides_pA_cm2/flux_equiv_guideline_e_cm2_s"), "cm⁻² s⁻¹", "C", ""),
      ]),
       ("Problems", [
          ("P9.1a", "Debye night", ("p", "P9.1_debye_night_mm"), "mm", "C", ""),
          ("P9.1b", "Debye day", ("p", "P9.1_debye_day_mm"), "mm", "C", ""),
          ("P9.2a", "Fraction, 0.15 eV, 7.6 km/s", ("p", "P9.2_fraction"), "—", "C", ""),
          ("P9.2b", "Structure potential 28.8 V", ("p", "P9.2_phi_struct_V"), "V", "C", ""),
          ("P9.3", "H+ sphere potential", ("p", "P9.3_phi_H_sphere_V"), "V", "C", ""),
          ("P9.4", "Auroral minutes per orbit", ("p", "P9.4_auroral_min_per_orbit"), "min", "C", ""),
          ("P9.5", "Thickness for 0.01 pA/cm² peak", ("p", "P9.5_thickness_peak_0p01_mm"), "mm", "C", ""),
          ("P9.6a", "R_max 100 cm²", ("p", "P9.6_R_100cm2_ohm"), "Ω", "C", ""),
          ("P9.6b", "R_max 1 cm²", ("p", "P9.6_R_1cm2_ohm"), "Ω", "C", ""),
          ("P9.7", "τ, 1e15 Ω cm, εr 3.5", ("p", "P9.7_tau_s"), "s", "C", ""),
          ("P9.8", "V_max at Te 0.3 eV", ("p", "P9.8_Vmax_Te0p3_V"), "V", "C", ""),
          ("P9.9", "E_pen 1.5 mm", ("p", "P9.9_Epen_1p5mm_MeV"), "MeV", "C", ""),
      ])], c9)

# ---------------------------------------------------------------- chapter 10
c10 = {"a": J("ch10_ao_fluence.out.json"), "u": J("ch10_uv_esh.out.json"), "p": J("ch10_problems.out.json")}
write("10", "neutral atmosphere, atomic oxygen, UV",
      "Scripts: `analysis/ch10_ao_fluence.py` (pymsis NRLMSIS 2.1, SGP4), `analysis/ch10_uv_esh.py`, "
      "`analysis/ch10_problems.py`. Ap = 15 throughout [ASSUMPTION, X-5]. Erosion yields BANKS2004 Table 1. "
      "Forecast: `analysis/data/swpc_predicted_solar_cycle.json` (SWPC-CYCLE). Global means: cos-latitude weighted, "
      "5° × 15° grid, four 2026 dates (as baseline H3).",
      [("§10a Profiles", [
          ("N10-01", "ρ at 505.8 km, F70", ("a", "10a_profiles/F70/505.8/rho"), "kg/m³", "C", "Monotonic with F10.7 ✓"),
          ("N10-02", "ρ at 505.8 km, F140", ("a", "10a_profiles/F140/505.8/rho"), "kg/m³", "C", "N10-05 equals baseline H3 msis_F140_rho513 exactly ✓"),
          ("N10-03", "ρ at 505.8 km, F200", ("a", "10a_profiles/F200/505.8/rho"), "kg/m³", "C", ""),
          ("N10-04", "nO at 505.8 km F70/F140/F200", ("a", "10a_profiles/F140/505.8/nO_m3"), "m⁻³", "C", "F140 shown"),
          ("N10-05", "ρ at 513 km, F140", ("a", "10a_profiles/F140/513.0/rho"), "kg/m³", "C", ""),
          ("N10-06", "O number fraction 505.8 km F70", ("a", "10a_profiles/F70/505.8/O_number_fraction"), "—", "C", ""),
          ("N10-07", "He number fraction 505.8 km F70", ("a", "10a_profiles/F70/505.8/He_number_fraction"), "—", "C", ""),
          ("N10-08", "O mass fraction 505.8 km F70", ("a", "10a_profiles/F70/505.8/O_mass_fraction"), "—", "C", ""),
          ("N10-09", "O mass fraction 505.8 km F140", ("a", "10a_profiles/F140/505.8/O_mass_fraction"), "—", "C", "H4 track-mean 0.91 ✓"),
          ("N10-10", "Exospheric T F70 / F140 / F200", ("a", "10a_profiles/F140/505.8/T_K"), "K", "C", "F70 775, F200 1202 in JSON"),
          ("N10-11", "ρ ratio F200/F70, 505.8 km", ("p", "derived_text/rho_ratio_F200_F70_at_505p8"), "—", "C", "Baseline H3 '16×' ✓"),
          ("N10-11b", "nO ratio F200/F70", ("p", "derived_text/nO_ratio_F200_F70_at_505p8"), "—", "C", ""),
          ("N10-12", "ρ(505.8)/ρ(513), F140", ("p", "derived_text/rho_505p8_over_513_F140"), "—", "C", ""),
          ("N10-12b", "ρ/ρ_sea level, F140", ("p", "derived_text/rho_505p8_F140_over_sea_level_1p225"), "—", "C", ""),
          ("N10-12c", "O impact energy at 7.685 km/s", ("p", "derived_text/O_impact_energy_eV"), "eV", "C", "½mv² ✓"),
      ]),
       ("§10b Face fluxes and flux-formula checks", [
          ("N10-13", "Ram flux F70", ("a", "10b_face_flux/F70/+X (ram)_flux_cm2_s"), "cm⁻² s⁻¹", "C", "H4 1.9e12 ✓"),
          ("N10-14", "Ram flux F140", ("a", "10b_face_flux/F140/+X (ram)_flux_cm2_s"), "cm⁻² s⁻¹", "C", "H4 1.2e13 ✓"),
          ("N10-15", "Ram flux F200", ("a", "10b_face_flux/F200/+X (ram)_flux_cm2_s"), "cm⁻² s⁻¹", "C", "H4 2.9e13 ✓"),
          ("N10-16", "+Y / ram, F140", ("p", "derived_text/F140_plusY_over_ram"), "—", "C", ""),
          ("N10-17", "−Y / ram, F140", ("p", "derived_text/F140_minusY_over_ram"), "—", "C", ""),
          ("N10-18", "−Z / ram, F140", ("p", "derived_text/F140_side_minus_Z_over_ram"), "—", "C", "≈ side limit 0.0378 ✓"),
          ("N10-19", "Wing back / ram; wing front / ram", ("p", "derived_text/F140_wingback_over_ram"), "—", "C", "front 0.273"),
          ("N10-20", "Mean neutral T on track, F140", ("a", "10b_check/T_K"), "K", "C", ""),
          ("N10-21", "c = sqrt(2kT/m)", ("a", "10b_check/c_mp_m_s"), "m/s", "C", ""),
          ("N10-22", "Speed ratio s", ("a", "10b_check/speed_ratio_s"), "—", "C", ""),
          ("N10-23", "Analytic/nV at cos=0", ("a", "10b_check/cos0.0/analytic_over_nV"), "—", "C", "MC 0.03784 (0.05 %) ✓"),
          ("N10-24", "Monte Carlo/nV at cos=0", ("a", "10b_check/cos0.0/monte_carlo_over_nV"), "—", "C", "2e6 samples"),
          ("N10-25", "Monte Carlo/nV at cos=0.5", ("a", "10b_check/cos0.5/monte_carlo_over_nV"), "—", "C", "analytic 0.5000 ✓"),
          ("N10-26", "Maxwellian/cold-beam ram, F140", ("p", "derived_text/maxwellian_over_coldbeam_ram_F140"), "—", "C", "Limit s→∞ ✓"),
          ("N10-26b", "Co-rotation speed at equator", ("p", "derived_text/corotation_crosswind_m_s"), "m/s", "C", "ωE·a"),
      ]),
       ("§10c Fluence", [
          ("N10-27", "2-yr ram fluence F70", ("a", "10c_fluence_constant/F70/+X (ram)"), "cm⁻²", "C", "H4 1.2e20 ✓"),
          ("N10-28", "2-yr ram fluence F140", ("a", "10c_fluence_constant/F140/+X (ram)"), "cm⁻²", "C", "H4 7.8e20 ✓"),
          ("N10-29", "2-yr ram fluence F200", ("a", "10c_fluence_constant/F200/+X (ram)"), "cm⁻²", "C", "H4 1.8e21 ✓"),
          ("N10-30", "2-yr wing back fluence F140", ("a", "10c_fluence_constant/F140/wing back"), "cm⁻²", "C", ""),
          ("N10-31", "2-yr wing back fluence F200", ("a", "10c_fluence_constant/F200/wing back"), "cm⁻²", "C", ""),
          ("N10-32", "2-yr −Z fluence F140", ("a", "10c_fluence_constant/F140/-Z (nadir)"), "cm⁻²", "C", ""),
          ("N10-33", "Forecast (predicted) 2-yr ram fluence", ("a", "10c_fluence_forecast/predicted_f10.7/fluence_2yr_ram_cm2"), "cm⁻²", "C", "Between F70 and F140 constant ✓"),
          ("N10-34", "Forecast mean F10.7", ("a", "10c_fluence_forecast/predicted_f10.7/mean_f107"), "sfu", "C", ""),
          ("N10-35", "Forecast high bound fluence", ("a", "10c_fluence_forecast/high75_f10.7/fluence_2yr_ram_cm2"), "cm⁻²", "C", ""),
          ("N10-36", "Forecast low bound fluence", ("a", "10c_fluence_forecast/low75_f10.7/fluence_2yr_ram_cm2"), "cm⁻²", "C", ""),
          ("N10-37", "Forecast / F140 constant", ("p", "derived_text/forecast_pred_over_F140_constant"), "—", "C", ""),
          ("N10-38", "Ram F140 / LDEF 9.09e21", ("p", "derived_text/ram_2yr_F140_over_LDEF_9p09e21"), "—", "C", ""),
          ("N10-38b", "CIRA route / MSIS ram (independent)", ("a", "10e_check_cira/ratio_to_msis_F140_ram"), "—", "C", "Within 21 % ✓"),
      ]),
       ("§10d Erosion", [
          ("N10-39", "Kapton ram F70", ("a", "10d_erosion_um/F70/Kapton H/+X (ram)"), "µm", "C", "H4 3.5 ✓"),
          ("N10-40", "Kapton ram F140", ("a", "10d_erosion_um/F140/Kapton H/+X (ram)"), "µm", "C", "H4 23 ✓"),
          ("N10-41", "Kapton ram F200", ("a", "10d_erosion_um/F200/Kapton H/+X (ram)"), "µm", "C", "H4 54 ✓"),
          ("N10-42", "Polyethylene ram F140", ("a", "10d_erosion_um/F140/polyethylene/+X (ram)"), "µm", "C", ""),
          ("N10-43", "FEP ram F140", ("a", "10d_erosion_um/F140/FEP Teflon/+X (ram)"), "µm", "C", ""),
          ("N10-44", "Days to erode 25 µm Kapton F140", ("a", "10d_time_to_erode_25um_kapton_days/F140"), "d", "C", ""),
          ("N10-44b", "Days F200 / F70", ("a", "10d_time_to_erode_25um_kapton_days/F200"), "d", "C", "F70 5200 d"),
          ("N10-45", "Forecast Kapton erosion (pred / high / low)", ("p", "P10.8_forecast_kapton_um"), "µm", "C", "high 22.9, low 10.8"),
          ("N10-46", "Wing back proxy erosion F140 / F200 / forecast", ("p", "derived_text/wing_back_epoxy_proxy_um_F140"), "µm", "A", "[ASSUMPTION: Kapton yield as epoxy proxy]; F200 17.3, forecast 5.5"),
          ("N10-46b", "Black paint −Z proxy erosion F140", ("p", "derived_text/blackpaint_nadir_kapton_proxy_um_F140"), "µm", "A", "F200 2.2"),
      ]),
       ("§10e UV exposure (ESH)", [
          ("N10-47", "+X ESH/yr", ("u", "nominal_LTAN10/esh_per_year_h/+X (ram)"), "h", "C", ""),
          ("N10-48", "−X ESH/yr", ("u", "nominal_LTAN10/esh_per_year_h/-X (wake)"), "h", "C", ""),
          ("N10-49", "−Y ESH/yr", ("u", "nominal_LTAN10/esh_per_year_h/-Y"), "h", "C", ""),
          ("N10-50", "+Z ESH/yr", ("u", "nominal_LTAN10/esh_per_year_h/+Z (zenith)"), "h", "C", ""),
          ("N10-51", "−Z ESH/yr", ("u", "nominal_LTAN10/esh_per_year_h/-Z (nadir)"), "h", "C", ""),
          ("N10-52", "Wing front ESH/yr", ("u", "nominal_LTAN10/esh_per_year_h/wing front"), "h", "C", "/ Sun-normal = 0.882 ≈ mean cos β 0.895 ✓"),
          ("N10-53", "Sun-normal surface ESH/yr", ("u", "check_sun_normal_ESH_per_year"), "h", "C", "= sunlit fraction × 8766 h"),
          ("N10-54", "β min over year", ("u", "nominal_LTAN10/beta_min_deg"), "deg", "C", "O1 −31.2 ✓"),
          ("N10-55", "β max over year", ("u", "nominal_LTAN10/beta_max_deg"), "deg", "C", "O1 −20.8 ✓"),
          ("N10-56", "Mean eclipse fraction", ("p", "derived_text/eclipse_fraction_from_sunlit"), "—", "C", "O1 0.351–0.372 ✓"),
          ("N10-57", "Dawn–dusk −Y ESH/yr", ("u", "dawn_dusk_LTAN06/esh_per_year_h/-Y"), "h", "C", ""),
          ("N10-58", "Dawn–dusk wing front ESH/yr", ("u", "dawn_dusk_LTAN06/esh_per_year_h/wing front"), "h", "C", ""),
          ("N10-58b", "Absorbed increase Δα 0.05 on α 0.17", ("p", "derived_text/absorbed_increase_white_0p05_over_0p17"), "—", "C", "black (0.97) 0.052"),
      ]),
       ("Problems", [
          ("P10.1", "O number fraction 400 km (513: 0.840, 700: 0.484)", ("p", "P10.1_O_number_fraction/400.0"), "—", "C", ""),
          ("P10.2", "Fluence at 60° from ram", ("p", "P10.2_fluence_60deg_F140_cm2"), "cm⁻²", "C", ""),
          ("P10.3", "Kapton erosion F200; days", ("p", "P10.3_kapton_erosion_F200_um"), "µm", "C", "337 d"),
          ("P10.4", "Zenith ESH/yr", ("p", "P10.4_zenith_ESH_per_year_h"), "h", "C", ""),
          ("P10.5a", "Z-93 plate α 0.17", ("p", "P10.5_T_plate_alpha0.17_C"), "°C", "C", ""),
          ("P10.5b", "Z-93 plate α 0.22", ("p", "P10.5_T_plate_alpha0.22_C"), "°C", "C", "[ASSUMPTION Δα 0.05]"),
          ("P10.5c", "ΔT", ("p", "P10.5_delta_T_K"), "K", "C", ""),
          ("P10.6", "−Y ESH nominal / dawn–dusk", ("p", "P10.6_minusY_ESH_dawn_dusk_h"), "h", "C", "nominal 2554"),
          ("P10.7", "Side/ram", ("p", "P10.7_side_over_ram"), "—", "C", "s 7.46"),
          ("P10.8", "Forecast fluence", ("p", "P10.8_forecast_fluence_cm2"), "cm⁻²", "C", ""),
      ])], c10)

# ---------------------------------------------------------------- chapter 11
c11 = {"m": J("ch11_contamination.out.json"), "p": J("ch11_problems.out.json")}
write("11", "vacuum, outgassing, contamination",
      "Scripts: `analysis/ch11_contamination.py`, `analysis/ch11_problems.py`. Assumptions (all A): Ea 80 kJ/mol; "
      "τs(125 °C) 8 h; Ed 100 kJ/mol (90–110 sensitivity); τ0 1e-13 s; organic mass 100 g; CVCM 0.10 %; "
      "transport fraction 1e-3; window 6 cm²; film density 1 g/cm³; α443 1e4 cm⁻¹; window at FPA temperature. "
      "Config: FPA setpoint −15 °C (min −20 °C) from `subsystems/tcs.yaml`; imager +12 °C; decontamination +50 °C.",
      [("§11a Kinetics", [
          ("N11-01", "E595 24 h extracted fraction", ("m", "11a_kinetics/E595_24h_extracted_fraction"), "—", "C", "1−e⁻³ ✓"),
          ("N11-02", "τs at 80 °C", ("m", "11a_kinetics/tau_s_80C_h"), "h", "C", "Arrhenius"),
          ("N11-03", "τs at 60 °C", ("m", "11a_kinetics/tau_s_60C_h"), "h", "C", ""),
          ("N11-04", "τs at 40 °C", ("m", "11a_kinetics/tau_s_40C_h"), "h", "C", ""),
          ("N11-05", "τs at 12 °C", ("p", "derived_text/tau_s_12C_yr"), "yr", "C", ""),
          ("N11-06", "Fraction released in 2 yr at 12 °C", ("m", "11a_kinetics/fraction_released_2yr_at_12C"), "—", "C", ""),
          ("N11-07", "Bake time ratio 60 vs 40 °C", ("m", "11a_kinetics/bake_60_vs_40_time_ratio"), "—", "C", ""),
          ("N11-08", "72 h at 60 °C removes", ("m", "11a_kinetics/bake_72h_60C_removed_fraction"), "—", "C", ""),
          ("N11-09", "72 h at 40 °C removes", ("m", "11a_kinetics/bake_72h_40C_removed_fraction"), "—", "C", ""),
          ("N11-10", "Hours at 60 °C for 90 %", ("m", "11a_kinetics/hours_at_60C_to_remove_90pct"), "h", "C", ""),
          ("N11-11", "Hours at 40 °C for 90 %", ("m", "11a_kinetics/hours_at_40C_to_remove_90pct"), "h", "C", ""),
          ("N11-12", "Remaining after 125 °C 24 h", ("p", "derived_text/bakeB_remaining_fraction"), "—", "C", ""),
      ]),
       ("§11b Residence times", [
          ("N11-13", "τr FPA −15 °C, Ed 100", ("p", "derived_text/tau_r_FPA_Ed100_days"), "d", "C", ""),
          ("N11-14", "τr +12 °C, Ed 100", ("p", "derived_text/tau_r_12C_Ed100_days"), "d", "C", ""),
          ("N11-15", "τr +50 °C, Ed 100", ("p", "derived_text/tau_r_50C_Ed100_min"), "min", "C", ""),
          ("N11-16", "Ratio τr(−15)/τr(12)", ("m", "11b_ratio_tau_r_FPA_over_12C"), "—", "C", ""),
          ("N11-17", "τr +50 °C, Ed 110", ("p", "derived_text/tau_r_50C_Ed110_h"), "h", "C", ""),
          ("N11-18", "Mean free path, 505.8 km F140", ("m", "11d_mean_free_path_km"), "km", "C", "n from ch10 NRLMSIS"),
          ("N11-19", "Total number density used", ("m", "11d_n_total_m3"), "m⁻³", "C", ""),
      ]),
       ("§11c Budget", [
          ("N11-20", "Allocation max deposit", ("m", "11c_alloc_max_deposit_nm"), "nm", "C", "Proposed X-8: 1 % at 443 nm"),
          ("N11-21", "Loss per 10 nm", ("m", "11c_loss_per_10nm"), "—", "C", ""),
          ("N11-22", "Plan A peak deposit, Ed 100, −15 °C", ("m", "11c_plans/A_no_bake/d_max_nm"), "nm", "C", ""),
          ("N11-23", "Plan A loss", ("m", "11c_plans/A_no_bake/loss_443_max"), "—", "C", ""),
          ("N11-24", "Plan A margin factor", ("p", "derived_text/planA_margin_factor"), "—", "C", ""),
          ("N11-25", "Plan B peak deposit", ("m", "11c_plans/B_parts_bake_125C_24h/d_max_nm"), "nm", "C", ""),
          ("N11-26", "Plan C peak deposit", ("m", "11c_plans/C_no_bake_decon_90d/d_max_nm"), "nm", "C", ""),
          ("N11-27", "Plan A, Ed 100, −20 °C", ("m", "11c_sensitivity/Ed100_Tw-20_A/d_max_nm"), "nm", "C", ""),
          ("N11-28", "Plan B, Ed 100, −20 °C", ("m", "11c_sensitivity/Ed100_Tw-20_B/d_max_nm"), "nm", "C", ""),
          ("N11-29", "Plan C, Ed 100, −20 °C", ("m", "11c_sensitivity/Ed100_Tw-20_C/d_max_nm"), "nm", "C", ""),
          ("N11-30", "Plan A, Ed 90", ("m", "11c_sensitivity/Ed90_Tw-15_A/d_max_nm"), "nm", "C", ""),
          ("N11-31", "Plan A, Ed 105", ("m", "11c_sensitivity/Ed105_Tw-15_A/d_max_nm"), "nm", "C", ""),
          ("N11-32", "Plan B, Ed 105", ("m", "11c_sensitivity/Ed105_Tw-15_B/d_max_nm"), "nm", "C", ""),
          ("N11-33", "Plan C, Ed 105", ("m", "11c_sensitivity/Ed105_Tw-15_C/d_max_nm"), "nm", "C", ""),
          ("N11-34", "Plan A, Ed 110", ("m", "11c_sensitivity/Ed110_Tw-15_A/d_max_nm"), "nm", "C", "≤ mass-balance bound 23.5 nm ✓"),
          ("N11-35", "Plan B, Ed 110", ("m", "11c_sensitivity/Ed110_Tw-15_B/d_max_nm"), "nm", "C", ""),
          ("N11-36", "Plan C, Ed 110", ("m", "11c_sensitivity/Ed110_Tw-15_C/d_max_nm"), "nm", "C", ""),
          ("N11-37", "Ed threshold for Plan A at allocation", ("m", "11c_Ed_threshold_planA_kJ_mol"), "kJ/mol", "C", "bisection"),
          ("N11-38", "No-re-evaporation closed form", ("m", "11c_check_no_reevap_closed_form_ug_cm2"), "µg/cm²", "C", "numeric next row ✓"),
          ("N11-39", "No-re-evaporation numeric", ("m", "11c_check_no_reevap_numeric_ug_cm2"), "µg/cm²", "C", ""),
          ("N11-40", "Decon clear to 1e-3, Ed 100 / 110", ("m", "11c_sensitivity/Ed100_decon_clear_1e-3_h"), "h", "C", "Ed 110: 116 h"),
          ("N11-41", "Reservoir; released in 2 yr", ("p", "derived_text/released_2yr_mg"), "mg", "C", "reservoir 100 mg"),
      ]),
       ("Problems", [
          ("P11.2", "Time constant", ("p", "P11.2_tau_h"), "h", "C", ""),
          ("P11.3", "Loss per 10 nm", ("p", "P11.3_loss_per_10nm"), "—", "C", ""),
          ("P11.4a", "Ratio 60 vs 40 °C", ("p", "P11.4_time_ratio_60_vs_40"), "—", "C", ""),
          ("P11.4b", "Hours 90 % at 80 °C", ("p", "P11.4_h_90pct_80C"), "h", "C", "60 °C: 2056 h"),
          ("P11.5", "τr ratio", ("p", "P11.5_ratio_tau_r"), "—", "C", ""),
          ("P11.6", "Max deposit", ("p", "P11.6_max_deposit_ug_cm2"), "µg/cm²", "C", "10.05 nm"),
          ("P11.7a", "Decon Ed 100", ("p", "P11.7_decon_h_Ed100"), "h", "C", ""),
          ("P11.7b", "Decon Ed 110", ("p", "P11.7_decon_h_Ed110"), "h", "C", ""),
          ("P11.8", "Mean free path", ("p", "P11.8_mfp_km"), "km", "C", "P11.1 RML values in ch11_problems.out.json"),
      ])], c11)

# ---------------------------------------------------------------- chapter 12
c12 = {"m": J("ch12_thermal_env.out.json"), "p": J("ch12_problems.out.json")}
write("12", "thermal environment",
      "Scripts: `analysis/ch12_thermal_env.py` (SGP4 year scan, own view-factor integration, simulator view factor "
      "run in a subprocess, read-only) and `analysis/ch12_problems.py`. Environment: `simulation.yaml` (1361 W/m², "
      "albedo 0.30, OLR 237; 218/261) and `docs/plan_2026-11/THERMAL_MODEL.md` (albedo 0.25/0.35). Loads: O1 "
      "NUMBER_LOG. Cell delivered efficiency 292/1361 from `eps.yaml`.",
      [("§12a Year scan", [
          ("N12-01", "β min", ("m", "12a_year/beta_min_deg"), "deg", "C", "O1 −31.2 ✓"),
          ("N12-02", "β max", ("m", "12a_year/beta_max_deg"), "deg", "C", "O1 −20.8 ✓"),
          ("N12-03", "Eclipse fraction min", ("m", "12a_year/eclipse_fraction_min"), "—", "C", "O1 0.351"),
          ("N12-04", "Eclipse fraction max", ("m", "12a_year/eclipse_fraction_max"), "—", "C", "O1 0.372; cylindrical 0.370 ✓"),
          ("N12-05", "Eclipse min duration", ("m", "12a_year/eclipse_min_min"), "min", "C", "O1 33.2"),
          ("N12-06", "Eclipse max duration", ("m", "12a_year/eclipse_max_min"), "min", "C", "O1 35.2"),
          ("N12-07", "β* shadow limit", ("m", "12a_year/beta_star_deg"), "deg", "C", ""),
          ("N12-08", "Perihelion flux", ("m", "12a_solar_flux_extremes/perihelion_W_m2"), "W/m²", "C", ""),
          ("N12-08b", "Aphelion flux", ("m", "12a_solar_flux_extremes/aphelion_W_m2"), "W/m²", "C", ""),
          ("N12-09", "S0 implied by config comment 1414 W/m²", ("m", "12a_solar_flux_extremes/config_comment_implies_S0"), "W/m²", "C", "Comment-only inconsistency"),
          ("N12-09b", "Cylindrical eclipse fraction, β −20.8", ("m", "12a_check_cylindrical/frac_at_beta_longest"), "—", "C", ""),
          ("N12-09c", "Cylindrical eclipse fraction, β −31.1", ("m", "12a_check_cylindrical/frac_at_beta_shortest"), "—", "C", ""),
      ]),
       ("§12b View factors", [
          ("N12-10", "Nadir 1/H²", ("m", "12b_view_factor/nadir_limit_1_over_H2"), "—", "C", ""),
          ("N12-11", "Max |numeric − closed|", ("m", "12b_view_factor/max_abs_diff_numeric_vs_closed"), "—", "C", "Two routes ✓"),
          ("N12-12", "Orientation average", ("m", "12b_view_factor/tumble_closed"), "—", "C", "Simulator 0.3139 identical ✓"),
          ("N12-13", "Simulator tumble value", ("m", "12b_view_factor/simulator_tumble"), "—", "C", ""),
          ("N12-14", "H = a/RE", ("m", "12b_view_factor/H"), "—", "C", ""),
      ]),
       ("§12c Orbit-average incident flux, configuration environment", [
          ("N12-15", "+X total β −20.8", ("m", "12c_orbit_flux_nominal_env/beta_long/faces/+X/total"), "W/m²", "C", ""),
          ("N12-16", "+Y total β −20.8", ("m", "12c_orbit_flux_nominal_env/beta_long/faces/+Y/total"), "W/m²", "C", ""),
          ("N12-17", "−Y solar β −20.8", ("m", "12c_orbit_flux_nominal_env/beta_long/faces/-Y/sol"), "W/m²", "C", ""),
          ("N12-18", "−Y solar β −31.1", ("m", "12c_orbit_flux_nominal_env/beta_short/faces/-Y/sol"), "W/m²", "C", ""),
          ("N12-19", "+Z solar β −20.8", ("m", "12c_orbit_flux_nominal_env/beta_long/faces/+Z/sol"), "W/m²", "C", "albedo, IR 0 ✓"),
          ("N12-20", "−Z IR", ("m", "12c_orbit_flux_nominal_env/beta_long/faces/-Z/ir"), "W/m²", "C", "= 237 × 0.861 ✓"),
          ("N12-21", "−Z albedo", ("m", "12c_orbit_flux_nominal_env/beta_long/faces/-Z/alb"), "W/m²", "C", ""),
          ("N12-22", "Wing front solar", ("m", "12c_orbit_flux_nominal_env/beta_long/faces/wing front/sol"), "W/m²", "C", ""),
          ("N12-23", "Wing front total", ("m", "12c_orbit_flux_nominal_env/beta_long/faces/wing front/total"), "W/m²", "C", ""),
          ("N12-24", "Wing back total", ("m", "12c_orbit_flux_nominal_env/beta_long/faces/wing back/total"), "W/m²", "C", ""),
          ("N12-25", "Wing front solar / S0", ("p", "derived_text/wing_front_solar_over_S0"), "—", "C", ""),
          ("N12-26", "−X total β −20.8", ("m", "12c_orbit_flux_nominal_env/beta_long/faces/-X/total"), "W/m²", "C", ""),
          ("N12-27", "+X total β −31.1", ("m", "12c_orbit_flux_nominal_env/beta_short/faces/+X/total"), "W/m²", "C", ""),
          ("N12-28", "−Y total β −31.1", ("m", "12c_orbit_flux_nominal_env/beta_short/faces/-Y/total"), "W/m²", "C", ""),
          ("N12-29", "+Z total β −31.1", ("m", "12c_orbit_flux_nominal_env/beta_short/faces/+Z/total"), "W/m²", "C", ""),
          ("N12-30", "Wing front total β −31.1", ("m", "12c_orbit_flux_nominal_env/beta_short/faces/wing front/total"), "W/m²", "C", ""),
      ]),
       ("§12d Cases and equilibrium", [
          ("N12-31", "Body absorbed, cold", ("m", "12d_cases/cold/body/Q_abs_body_W"), "W", "C", ""),
          ("N12-32", "Body absorbed, hot", ("m", "12d_cases/hot/body/Q_abs_body_W"), "W", "C", ""),
          ("N12-33", "Body cells export, cold / hot", ("m", "12d_cases/cold/body/P_elec_body_W"), "W", "C", "hot 11.6"),
          ("N12-34", "Body net, cold", ("m", "12d_cases/cold/body/Q_net_W"), "W", "C", ""),
          ("N12-35", "Body net, hot", ("m", "12d_cases/hot/body/Q_net_W"), "W", "C", ""),
          ("N12-36", "Σ εA body", ("m", "12d_cases/hot/body/sum_epsA_body_m2"), "m²", "C", ""),
          ("N12-37", "T body cold", ("m", "12d_cases/cold/body/T_body_C"), "°C", "C", ""),
          ("N12-38", "T body nominal", ("m", "12d_cases/nominal_long/body/T_body_C"), "°C", "C", "Sim network units +8..+22 °C ✓ (2–16 K above)"),
          ("N12-39", "T body hot", ("m", "12d_cases/hot/body/T_body_C"), "°C", "C", ""),
          ("N12-40", "T body without internal, cold / hot", ("m", "12d_cases/cold/body/T_body_no_internal_C"), "°C", "C", "hot −9.9"),
          ("N12-41", "Whole spacecraft absorbed cold / hot", ("m", "12d_cases/cold/Q_abs_orbit_avg_W"), "W", "C", "hot 340.5; Δ 24.5"),
          ("N12-42", "Wing 2-sided peak cold / hot", ("m", "12d_cases/cold/wing_two_sided/T_peak_C"), "°C", "C", "hot 68.4; eps.yaml 65 °C inside ✓"),
          ("N12-43", "−Z plate T at avg flux cold / hot", ("m", "12d_cases/cold/faces/-Z/T_orbit_avg_flux_C"), "°C", "C", "hot −9.9"),
          ("N12-44", "dT/dQ at nominal", ("m", "12e_dT_dQ_K_per_W"), "K/W", "C", "T/(4Q)"),
          ("N12-45", "Body ΔT for Z-93 Δα 0.05", ("m", "12e_spacecraft_dT_K_for_Z93_da0p05"), "K", "C", "ΔQ 1.05 W"),
          ("N12-46", "Imager island τ", ("p", "derived_text/tau_imager_island_h"), "h", "C", ""),
          ("N12-47", "Wing τ", ("p", "derived_text/tau_one_wing_min"), "min", "C", ""),
          ("N12-48", "−Z extra absorbed at albedo 0.5", ("p", "derived_text/minusZ_extra_absorbed_albedo0p5_W_m2"), "W/m²", "C", ""),
          ("N12-49", "Net heat diff hot−cold", ("p", "derived_text/net_heat_diff_hot_cold_W"), "W", "C", ""),
          ("N12-50", "Earth effective T", ("p", "derived_text/earth_effective_T_K"), "K", "C", ""),
      ]),
       ("Problems", [
          ("P12.1a", "Plate front only", ("p", "P12.1_front_only_C"), "°C", "C", ""),
          ("P12.1b", "Plate both sides", ("p", "P12.1_both_sides_C"), "°C", "C", ""),
          ("P12.2", "Albedo flux nadir, sub-solar", ("p", "P12.2_albedo_flux_subsolar_W_m2"), "W/m²", "C", "F 0.861"),
          ("P12.3", "ΔQabs body; ΔT body", ("p", "P12.3_dQabs_body_W"), "W", "C", "ΔT 12.9 K"),
          ("P12.4", "β*", ("p", "P12.4_beta_star_deg"), "deg", "C", ""),
          ("P12.5", "−Z plate ΔT", ("p", "P12.5_dT_K"), "K", "C", "body 0.86 K"),
          ("P12.6", "Cylindrical fraction", ("p", "P12.6_cyl_frac_beta_long"), "—", "C", ""),
          ("P12.7", "Wing τ", ("p", "P12.7_tau_wing_min"), "min", "C", ""),
          ("P12.8", "−Z peak with albedo 0.5", ("p", "P12.8_minusZ_peak_T_alb0p5_C"), "°C", "C", "without: 12.8 °C"),
      ])], c12)
print("wrote NUMBERS_ch09..12.md")
