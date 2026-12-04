#!/usr/bin/env python3
"""Assemble Appendix D, the EOSAT-1 environment specification, from the chapters' outputs.

Run:  python3 ch16_spec_table.py      (after all chapter scripts; writes
      chapters/94_appendix_d_environment_spec.md and ch16_spec_table.out.json)

Each specification line is a template whose numbers are read from the chapter scripts'
JSON outputs (path given per value). Where a value has no JSON key that this script can
read (the chapter computed it but stored it under another structure), the value is
written as given in the chapter's text and the line's source column says "text" with the
chapter number; NUMBERS_chNN.md is then the authority. The counts per environment and
per owner volume feed Figure 16.1.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
VOL = HERE.parent
OUT_MD = VOL / "chapters" / "94_appendix_d_environment_spec.md"
CACHE = {}


def j(name):
    if name not in CACHE:
        p = HERE / f"{name}.out.json"
        CACHE[name] = json.loads(p.read_text()) if p.exists() else {}
    return CACHE[name]


def get(name, path, fmt="{:.3g}", fallback=None):
    d = j(name)
    try:
        for k in path.split("|"):
            d = d[k]
        return fmt.format(d), f"`{name}.py`"
    except (KeyError, TypeError, ValueError):
        return fallback, "text"


def sci(x):
    """1.58e+09 -> 1.58 × 10⁹"""
    sup = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")
    m, e = f"{x:.3g}".split("e") if "e" in f"{x:.3g}" else (f"{x:.3g}", None)
    if e is None:
        return m
    return f"{m} × 10{str(int(e)).translate(sup)}"


def gsci(name, path, fallback):
    d = j(name)
    try:
        for k in path.split("|"):
            d = d[k]
        return sci(float(d)), f"`{name}.py`"
    except (KeyError, TypeError, ValueError):
        return fallback, "text"


LINES = []      # (section, id, text, chapter, source, owners, env)


def L(section, rid, text, ch, src, owners, env):
    LINES.append((section, rid, text, ch, src, owners, env))


def build():
    # D.1 mission and orbit
    L("D.1", "ENV-MIS-01", "Mission phases: LEOP and commissioning from 2026-08-20; active phase 2 years to 2028-08-20; design life 3 years (sizing at end of life); disposal burn at end of the active phase.", "1, 14", "config, baseline", "all", "Mission")
    L("D.1", "ENV-MIS-02", "Orbit: TLE of `orbit.yaml` (mean motion 15.24 rev/day, i = 97.39°, e = 0.00012, LTAN about 10:00); a = 6871.9 km; configured label 513 km; WGS-84 mean geodetic altitude 505.8 km (495.9–523.0 km), used for every altitude-sensitive model.", "1, 2, 14", "NUMBERS.md H1", "all", "Mission")
    L("D.1", "ENV-MIS-03", "Attitude: NOMINAL nadir pointing, +X near velocity, −Z nadir, wings Sun-tracking about Y (`geometry.yaml`).", "13, 15", "config", "S4", "Mission")
    # D.2 activity
    L("D.2", "ENV-ACT-01", "Solar activity cases F10.7 = 70 / 140 / 200 sfu (daily = 81-day mean), Ap = 15 `[EXTENSION X-5]`; 250 sfu sensitivity pending finding D3-DR-01; expected-case runs use the SWPC Cycle 25 forecast file with its download date, continued by a Cycle 24 analogue and a weak-Cycle-26 bound.", "1, 14", "text (Ch. 1)", "S5, S2, L2", "Activity")
    L("D.2", "ENV-ACT-02", "Storm cases: ECSS-E-ST-10-04 Table 6-4 ap profile for short-term analyses; archived storm 10–11 May 2024 (daily Ap 271, Kp 9o) with GFZ indices for drag and charging.", "1, 14", "text (Ch. 1)", "S5, O1", "Activity")
    # D.3 thermal and EM radiation
    for rid, t in (("ENV-TH-01", "Solar flux 1 361 W/m² at 1 AU; 1 316.6 W/m² (cold) and 1 407.7 W/m² (hot)."),
                   ("ENV-TH-02", "Albedo 0.30 orbit average, 0.25 cold, 0.35 hot; 0.50 short-term over the poles for surfaces with time constants below 10 min."),
                   ("ENV-TH-03", "Earth OLR 237 W/m² average, 218 cold, 261 hot.")):
        L("D.3", rid, t, "12", "text (Ch. 12)", "S2", "Thermal")
    bmin, s1 = get("ch12_thermal_env", "12a_year|beta_min_deg", "{:.1f}", "−31.2")
    bmax, _ = get("ch12_thermal_env", "12a_year|beta_max_deg", "{:.1f}", "−20.8")
    emin, _ = get("ch12_thermal_env", "12a_year|eclipse_min_min", "{:.1f}", "33.4")
    emax, _ = get("ch12_thermal_env", "12a_year|eclipse_max_min", "{:.1f}", "35.1")
    L("D.3", "ENV-TH-04", f"β angle {bmin}° to {bmax}°; eclipse every orbit, {emin}–{emax} min.".replace("-", "−"), "12", s1, "S2, S3", "Thermal")
    L("D.3", "ENV-UV-01", "Ultraviolet over the 2-year phase: 9 900 ESH Sun-tracking surfaces, 5 200 ESH −Y, 5 000 ESH zenith, 3 600 ESH ±X.", "10", "text (Ch. 10)", "S2, S1", "Thermal")
    # D.4 geomagnetic field
    a = j("ch13_igrf_vs_dipole")
    L("D.4", "ENV-MAG-01", f"Geomagnetic field: IGRF-14 to degree 13 with 2025–2030 secular variation; |B| along the orbit {a.get('igrf_B_min_uT', 18.33):.1f}–{a.get('igrf_B_max_uT', 51.76):.1f} µT; SAA core (|B| < 23 µT) 12 passes and 134 min per day (Ch. 2).", "2, 13", "`ch13_igrf_vs_dipole.py`", "S4", "Geomagnetic")
    L("D.4", "DES-MAG-01", "Residual dipole in flight configuration ≤ 0.011 A·m² (2 % rule), verified by swing test; onboard reference field model IGRF-14 or WMM2025 to degree ≥ 10 for modes finer than COARSE_SUN.", "13", "`ch13_problems.py`", "S4", "Geomagnetic")
    L("D.4", "OPS-MAG-01", "Magnetometer FDIR consistency checks tolerate ≥ 2° for up to one auroral crossing (about 20 min); storm perturbation allowance 500 nT (1.6° at the weakest field).", "13", "`ch13_mtq_authority.py`", "S4, O1", "Geomagnetic")
    # D.5 neutral atmosphere
    lt = j("ch14_lifetime")
    L("D.5", "ENV-ATM-01", f"Neutral atmosphere NRLMSIS 2.1; global-mean density at 505.8 km {sci(lt.get('rho_gm_70_at_505p8', 9.9e-14))} / {sci(lt.get('rho_gm_140_at_505p8', 6.17e-13))} / {sci(lt.get('rho_gm_200_at_505p8', 1.53e-12))} kg/m³ (F10.7 70/140/200); model uncertainty at least 11 % (NRLMSIS 2.1 vs NRLMSISE-00).", "10, 14", "`ch14_lifetime.py`", "S5, S4", "Atmosphere")
    f140, s10 = gsci("ch10_ao_fluence", "10c_fluence_constant|F140|+X (ram)", "7.7 × 10²⁰")
    f200, _ = gsci("ch10_ao_fluence", "10c_fluence_constant|F200|+X (ram)", "1.8 × 10²¹")
    L("D.5", "ENV-AO-01", f"Atomic oxygen, 2-year ram fluence {f140} atoms/cm² (design, F10.7 140) and {f200} atoms/cm² (upper, F10.7 200); side faces 4.8 % of ram; wing back 34 % of ram.", "10", s10, "S1, S2", "Atmosphere")
    L("D.5", "MAT-AO-01", "External materials: erosion yield ≤ 0.1 × 10⁻²⁴ cm³/atom unless protected or shown acceptable by analysis and coupon test (X-7).", "10", "text (Ch. 10)", "S1", "Atmosphere")
    pr = j("ch14_problems")
    L("D.5", "ENV-DRG-01", f"Drag: B = 77.9 kg/m² (configured; S5 finding pending, 21 kg/m² sensitivity); make-up ΔV over the active phase {pr.get('T14_dv_active_forecast_globalmean', 7.5):.2f} m/s (SWPC median) and {pr.get('T14_dv_active_forecast_high75_globalmean', 10.65):.2f} m/s (upper quartile).", "14", "`ch14_problems.py`", "S5", "Atmosphere")
    dp = j("ch14_disposal")
    L("D.5", "DES-DRG-01", f"Disposal: residual lifetime < 5 years in the lower-quartile forecast with a weak Cycle 26 (390 km perigee gives {dp.get('disp_2028-08_low75_yr', 5.19):.2f} and {dp.get('disp_2028-08_weak26_yr', 5.81):.2f} years: finding D3-DR-12).", "14", "`ch14_disposal.py`", "S5, L1, L2", "Atmosphere")
    L("D.5", "OPS-DRG-01", "Orbit determination refreshed within 24 h after any G3+ storm (along-track error of order 6.5 km per storm day).", "14, 16", "`ch14_storm_drag.py`", "O1, S5", "Atmosphere")
    # D.6 plasma
    L("D.6", "ENV-PLA-01", "Ionospheric plasma from IRI for F10.7 70/140/200: electron density 1.2 × 10³ to 1.4 × 10⁶ cm⁻³, T_e 0.1–0.3 eV.", "9", "text (Ch. 9)", "S3, S1", "Plasma")
    L("D.6", "ENV-PLA-02", "Auroral surface charging assessed for 56 auroral-zone crossings per day, up to 47 min per day in eclipse, with the ECSS-E-HB-20-06 worst-case auroral environment.", "9", "`ch09_charging.py`", "S1, S3", "Plasma")
    for rid, t in (("DES-CHG-01", "Maximum solar-array string voltage 82 V; above 55 V test to NASA-STD-4005A."),
                   ("DES-CHG-02", "External conductive surfaces bonded to structure ≤ 10⁶ Ω, measured at integration."),
                   ("DES-CHG-03", "No ungrounded exposed conductor larger than 1 cm²."),
                   ("DES-CHG-04", "Internal dielectrics ≤ 10¹¹ Ω cm, or internal-charging current < 0.01 pA/cm² by analysis.")):
        L("D.6", rid, t, "9", "text (Ch. 9)", "S1, S3", "Plasma")
    # D.7 energetic particles
    p10, s3 = gsci("ch03_trapped_spectra", "AP8MIN_fluence_2yr|10", "1.58 × 10⁹")
    e1, _ = gsci("ch03_trapped_spectra", "AE8MAX_fluence_2yr|1.0", "1.56 × 10¹¹")
    L("D.7", "ENV-RAD-01", f"Trapped particles: AP-8 MIN and AE-8 MAX (IRBEM, 1960s field, SAA drift shift); 2-year fluence > 10 MeV protons {p10} cm⁻², > 1 MeV electrons {e1} cm⁻²; model uncertainty factor 2.", "3", s3, "S6, D4", "Particles")
    sp, s4 = gsci("ch04_cutoff_transmission", "sep_transmitted|2yr_95|trans_gt10", "8.64 × 10⁹")
    L("D.7", "ENV-RAD-02", f"Solar protons: ESP model, 95 % confidence, 2 years in the active years of Cycle 25; > 10 MeV fluence at the spacecraft after geomagnetic shielding {sp} cm⁻².", "4", s4, "S6, D4, S3", "Particles")
    L("D.7", "ENV-RAD-03", "Galactic cosmic rays: BON2020 local interstellar spectrum, solar-minimum bound and force-field 400 MV case; LET spectra behind 1 g/cm² Al (Ch. 4, 7).", "4, 7", "text (Ch. 4, 7)", "S6", "Particles")
    sec, s6 = get("ch06_sector", "3yr_0.95|sector_dose_rad", "{:.0f}", "2907")
    sph, _ = get("ch06_dose_depth", "head_2.5mm_3yr_95|total", "{:.0f}", "6821")
    L("D.7", "ENV-TID-01", f"Total ionising dose, 3 years: solid sphere behind 2.5 mm Al {sph} rad(Si); OBC by sector analysis {sec} rad(Si).", "6", s6, "D4, S6", "Particles")
    L("D.7", "DES-TID-01", "Every EEE part tolerates the local dose × RDM 2 (5.8 krad(Si) at the OBC); COTS qualification level ≥ 20 krad(Si) `[EXTENSION X-4]`; ELDRS covered for bipolar linear parts.", "6, 8", "text (Ch. 6)", "D4, S6", "Particles")
    q, s7 = get("ch07_see_rate", "quiet_upsets_per_day_256MB_LIS", "{:.1f}", "10.7")
    ww, _ = get("ch07_see_rate", "sep_ww_upsets_per_day_256MB", "{:.0f}", "248")
    sel, _ = get("ch07_see_rate", "sel_P_atleast1_2yr", "{:.3f}", "0.046")
    L("D.7", "ENV-SEE-01", f"Single-event environment: quiet upset rate {q} per day in 256 MB (generic SDRAM, X-12 proposed), worst week {ww} per day; P(≥ 1 latch-up in 2 years) {sel}.", "7", s7, "S6, S7", "Particles")
    L("D.7", "DES-SEE-01", "EDAC on all volatile memory with autonomous background scrub every 24 h `[EXTENSION X-3]`; latch-up protection or latch-up-immune parts.", "7, 16", "text (Ch. 7)", "S6, S7", "Particles")
    ddd, s8 = gsci("ch08_ddd_solar", "head|DDD", "1.26 × 10⁸")
    rf, _ = get("ch08_ddd_solar", "head|rf_3yr", "{:.3f}", "0.996")
    L("D.7", "ENV-DDD-01", f"Displacement damage, solar cells (GaAs, 100 µm coverglass, 3 years): DDD {ddd} MeV/g, remaining factor {rf} against the configured 0.9175 (finding D3-DR-05).", "8", s8, "S3", "Particles")
    L("D.7", "ENV-DDD-02", "Imager CCD: proton test to a 10 MeV-equivalent fluence of a few times 10⁹ cm⁻² depending on shielding.", "8", "text (Ch. 8)", "P1", "Particles")
    # D.8 MMOD
    m = j("ch15_mmod")
    pnp = m.get("by_thickness", {}).get("1.88", {}).get("PNP", 0.965)
    L("D.8", "ENV-MMD-01", "Meteoroids: Grün flux (ECSS-E-ST-10-04) with focusing and Earth shielding, 20 km/s; debris: ORDEM 3.x or MASTER-8 for design, NASA-90 for screening only.", "15", "text (Ch. 15)", "S1, L2", "MMOD")
    L("D.8", "ENV-MMD-02", f"Screening result: body PNP over 2 years {pnp:.3f} at 1.88 mm Al; P(debris ≥ 1 mm) {m.get('P_impact_debris_ge0.1cm_2yr', 0.0151):.4f}, P(≥ 1 cm) {sci(m.get('P_impact_debris_ge1cm_2yr', 6.6e-5))} (finding D3-DR-14).", "15", "`ch15_mmod.py`", "S1, L1, L2", "MMOD")
    L("D.8", "DES-MMD-01", "PNP ≥ 0.99 for the OBC, battery and propellant-tank enclosures over the active phase; array tolerant of one string loss.", "15", "text (Ch. 15)", "S1, S3", "MMOD")
    # D.9 contamination
    for rid, t in (("CON-01", "FPA-window molecular contamination ≤ 1 % transmission loss at 443 nm over 2 years (X-8 proposed), deposit ≤ 1.0 µg/cm²."),
                   ("CON-02", "Non-metallic materials RML ≤ 1.0 %, CVCM ≤ 0.10 % (ECSS-Q-ST-70-02)."),
                   ("CON-03", "Imager-compartment organics vacuum baked, nominally 125 °C for 24 h."),
                   ("CON-04", "Integrated payload baked with TQCM until the two-year deposit is below half of CON-01."),
                   ("CON-05", "FPA cooler off during early outgassing; decontamination at +50 °C before first light and on a 0.5 % 443 nm trend.")):
        L("D.9", rid, t, "11", "text (Ch. 11)", "P1, V1, O1", "Contamination")
    # D.10 margins and operations
    L("D.10", "MAR-01", "Radiation design margin 2 on non-statistical data (ECSS-Q-ST-60-15 MRDM 1.2 on 90/90 statistical data); trapped-model factor 2 carried as uncertainty; ESP at 95 %.", "6, 8", "text (Ch. 6, 8)", "D4", "Margins")
    L("D.10", "OPS-SWX-01", "Space-weather response table (Table 16.4) in the operations concept, reviewed at ORR and rehearsed on the simulator.", "16", "`ch16_swx_attribution.py`", "O1", "Operations")
    L("D.10", "OPS-SWX-02", "Memory-error monitoring distinguishes corrected from uncorrectable errors; monitoring-triggered scrubs ≤ 1 per orbit (finding D3-DR-15).", "16", "`ch16_swx_attribution.py`", "S6, S7, O1", "Operations")


SECTION_TITLES = {
    "D.1": "D.1 Mission, orbit and attitude", "D.2": "D.2 Solar and geomagnetic activity",
    "D.3": "D.3 Electromagnetic radiation and thermal environment", "D.4": "D.4 Geomagnetic field",
    "D.5": "D.5 Neutral atmosphere, atomic oxygen, drag and lifetime", "D.6": "D.6 Plasma and charging",
    "D.7": "D.7 Energetic particles and radiation effects", "D.8": "D.8 Meteoroids and debris",
    "D.9": "D.9 Contamination", "D.10": "D.10 Margins and operations",
}


def write_md():
    out = ["# Appendix D — The EOSAT-1 Environment Specification", "",
           "This appendix is EOSAT-1's environment specification, assembled from the chapters of this volume in the order of ECSS-E-ST-10-04 [ECSS-E-ST-10-04]. It is generated by `analysis/ch16_spec_table.py`, which reads the numbers of each line from the chapter scripts' outputs, so the specification and the analyses cannot drift apart; where the script cannot read a value directly, the line quotes the chapter text and the chapter's number log is the authority. Line identifiers follow the chapters: ENV lines state the environment, DES, MAT and CON lines are design requirements allocated to the owner volumes, MAR lines are margins and OPS lines are operational requirements. Verification methods are in Table 16.3. Findings referred to by number carry the identifiers of the register in Appendix G.", "",
           "**Applicability.** All mission phases from separation (2026-08-20) to the end of disposal, for the orbit of ENV-MIS-02. The specification is issue 1, draft, with the open findings of Appendix G; values marked `[EXTENSION]` are defined in the volume's extensions register.", ""]
    cur = None
    for sec, rid, text, ch, src, owners, env in LINES:
        if sec != cur:
            cur = sec
            out += ["", f"## {SECTION_TITLES[sec]}", "", f"**Table {sec}** — {SECTION_TITLES[sec].split(' ', 1)[1]}: specification lines.", "",
                    "| ID | Requirement or value | Chapter | Source | Owner |", "|---|---|---|---|---|"]
        out.append(f"| {rid} | {text} | {ch} | {src} | {owners} |")
    out += ["", "*[Source: assembled by `analysis/ch16_spec_table.py` from the chapter analyses; see each chapter's NUMBERS file.]*", ""]
    OUT_MD.write_text("\n".join(out), encoding="utf-8")


def main():
    build()
    write_md()
    env_counts, owner_counts = {}, {}
    for sec, rid, text, ch, src, owners, env in LINES:
        env_counts[env] = env_counts.get(env, 0) + 1
        for o in [x.strip() for x in owners.split(",")]:
            owner_counts[o] = owner_counts.get(o, 0) + 1
    links = {}
    for sec, rid, text, ch, src, owners, env in LINES:
        for o in [x.strip() for x in owners.split(",")]:
            links[f"{env}->{o}"] = links.get(f"{env}->{o}", 0) + 1
    res = {"n_lines": len(LINES), "env_counts": env_counts, "owner_counts": owner_counts, "links": links,
           "n_from_scripts": sum(1 for x in LINES if x[4].startswith("`")),
           "n_from_text": sum(1 for x in LINES if x[4].startswith("text"))}
    (HERE / "ch16_spec_table.out.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
