#!/usr/bin/env python3
"""S3 chapter 4 -- radiation and environmental degradation of the EOSAT-1 array.

JPL equivalent-fluence method (Tada et al. 1982; Anspaugh 1996) for the EOSAT-1
orbit, from the open tables of Anspaugh (1996), JPL Publication 96-9
(NTRS 19970010878):

  * Tables 9-44..9-48 (80 deg) and 9-49..9-53 (90 deg): annual 1 MeV electron
    equivalent fluence for GaAs cells, trapped electrons (AE8 MAX / AE8 MIN) and
    trapped protons (AP8 MAX; Isc, Voc and Pmax columns), infinite backshielding,
    as a function of altitude and fused-silica shield thickness. Values were read
    from the scanned NTRS PDF on 2026-12-01 (page images 9-49..9-58).
  * Tables 6-1 and 6-2: least-square fits Y = sum a_i (ln phi)^i of normalised
    Isc, Voc, Pmax, Imp, Vmp versus 1 MeV electron fluence for ASEC and
    Spectrolab GaAs/Ge cells (valid to 1e16 e/cm^2).

EOSAT-1 flies at i = 97.39 deg; the trapped-particle geometry of a retrograde
orbit equals that of the prograde orbit at 180 - i = 82.61 deg, so the tables are
interpolated between 80 and 90 deg, and in altitude between 463 and 555 km.

Also: linear vs compounded ageing (WE4.2), coverglass trade, the fluence the
config's 2.75 %/yr factor would imply, and a benchmark against Anspaugh's own
worked interpolation (handbook p. 9-8).

Run: python3 books/S3-spacecraft-power-systems/analysis/ch04_array_fluence.py
Writes analysis/out/ch04_array_fluence.json.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

import ch02_geometry as g

HERE = Path(__file__).resolve().parent

THK_CM = np.array([0.0, 2.54e-3, 7.64e-3, 1.52e-2, 3.05e-2, 5.09e-2, 7.64e-2, 1.52e-1])  # fused silica, 2.2 g/cm3
RHO_FS = 2.2      # g/cm3, density basis of the tables (Anspaugh 1996 p. 9-7)
RHO_CMG = 2.554   # g/cm3, ceria-doped microsheet (Anspaugh 1996 p. 9-7 / Table A-5)

# Anspaugh (1996) tables: TAB[inc][kind][alt_km] -> 8 values (e/cm^2/yr)
TAB = {
    90: {
        "e_max": {277: [6.45e10, 5.77e10, 5.00e10, 4.24e10, 3.27e10, 2.48e10, 1.85e10, 8.97e9],
                  463: [1.32e11, 1.16e11, 9.83e10, 8.18e10, 6.19e10, 4.64e10, 3.43e10, 1.64e10],
                  555: [1.85e11, 1.61e11, 1.35e11, 1.11e11, 8.33e10, 6.19e10, 4.56e10, 2.16e10],
                  833: [4.58e11, 3.84e11, 3.10e11, 2.46e11, 1.77e11, 1.28e11, 9.25e10, 4.30e10]},
        "e_min": {463: [6.06e10, 5.40e10, 4.67e10, 3.95e10, 3.04e10, 2.30e10, 1.71e10, 8.12e9],
                  555: [8.60e10, 7.62e10, 6.55e10, 5.50e10, 4.20e10, 3.16e10, 2.34e10, 1.11e10]},
        "p_voc": {463: [3.71e14, 9.89e11, 2.87e11, 1.94e11, 1.45e11, 1.24e11, 1.07e11, 9.21e10],
                  555: [9.08e14, 2.59e12, 8.14e11, 5.35e11, 3.80e11, 3.17e11, 2.68e11, 2.26e11]},
        "p_pmax": {277: [2.74e13, 5.93e10, 1.02e10, 5.27e9, 3.70e9, 3.14e9, 2.76e9, 2.43e9],
                   463: [2.65e14, 7.06e11, 2.05e11, 1.39e11, 1.04e11, 8.86e10, 7.64e10, 6.58e10],
                   555: [6.49e14, 1.85e12, 5.81e11, 3.82e11, 2.72e11, 2.27e11, 1.91e11, 1.61e11],
                   833: [4.02e15, 1.39e13, 4.70e12, 2.85e12, 1.84e12, 1.45e12, 1.16e12, 9.34e11]},
        "p_isc": {463: [3.11e14, 3.61e11, 7.88e10, 4.49e10, 2.85e10, 2.20e10, 1.69e10, 1.35e10],
                  555: [7.70e14, 9.45e11, 2.32e11, 1.31e11, 7.88e10, 5.91e10, 4.39e10, 3.40e10]},
    },
    80: {
        "e_max": {277: [7.34e10, 6.56e10, 5.68e10, 4.81e10, 3.71e10, 2.81e10, 2.10e10, 1.01e10],
                  463: [1.49e11, 1.30e11, 1.11e11, 9.24e10, 6.99e10, 5.23e10, 3.87e10, 1.84e10],
                  555: [2.06e11, 1.79e11, 1.51e11, 1.24e11, 9.33e10, 6.93e10, 5.10e10, 2.41e10],
                  833: [4.92e11, 4.14e11, 3.36e11, 2.67e11, 1.92e11, 1.39e11, 1.01e11, 4.68e10]},
        "e_min": {463: [7.00e10, 6.24e10, 5.39e10, 4.55e10, 3.50e10, 2.64e10, 1.96e10, 9.27e9],
                  555: [9.81e10, 8.69e10, 7.47e10, 6.27e10, 4.79e10, 3.59e10, 2.66e10, 1.25e10]},
        "p_voc": {463: [4.15e14, 1.05e12, 2.97e11, 2.01e11, 1.51e11, 1.29e11, 1.11e11, 9.58e10],
                  555: [9.79e14, 2.69e12, 8.28e11, 5.45e11, 3.88e11, 3.24e11, 2.73e11, 2.31e11]},
        "p_pmax": {277: [3.36e13, 6.71e10, 1.08e10, 5.60e9, 4.00e9, 3.47e9, 3.06e9, 2.71e9],
                   463: [2.96e14, 7.48e11, 2.12e11, 1.44e11, 1.08e11, 9.23e10, 7.95e10, 6.85e10],
                   555: [6.99e14, 1.92e12, 5.91e11, 3.89e11, 2.77e11, 2.32e11, 1.95e11, 1.65e11],
                   833: [4.46e15, 1.48e13, 4.89e12, 2.93e12, 1.88e12, 1.48e12, 1.18e12, 9.47e11]},
        "p_isc": {463: [3.48e14, 3.84e11, 8.13e10, 4.64e10, 2.96e10, 2.29e10, 1.76e10, 1.40e10],
                  555: [8.31e14, 9.82e11, 2.36e11, 1.33e11, 8.04e10, 6.03e10, 4.49e10, 3.48e10]},
    },
}

# Anspaugh (1996) Tables 6-1 (ASEC) and 6-2 (Spectrolab): Y = sum a_i (ln phi)^i
FIT = {
    "ASEC": {"Isc": [-3.21012e1, 2.87190, -7.16821e-3, -6.15155e-3, 2.13215e-4, -2.19063e-6],
             "Voc": [-6.93638, 1.06168, -5.38317e-2, 1.23296e-3, -1.08219e-5],
             "Pmax": [-2.63101e2, 4.08797e1, -2.50093, 7.53995e-2, -1.11568e-3, 6.43817e-6],
             "Imp": [-9.23637e1, 1.27738e1, -6.54682e-1, 1.49083e-2, -1.27378e-4],
             "Vmp": [1.40839e2, -2.28925e1, 1.49427, -4.86444e-2, 7.90489e-4, -5.13603e-6]},
    "Spectrolab": {"Isc": [-2.61758e2, 4.08147e1, -2.50241, 7.55032e-2, -1.11673e-3, 6.43804e-6],
                   "Voc": [2.59327e2, -4.19118e1, 2.70466, -8.67942e-2, 1.38569e-3, -8.81256e-6],
                   "Pmax": [-1.46904e2, 2.39582e1, -1.53609, 4.86061e-2, -7.56180e-4, 4.59927e-6],
                   "Imp": [-3.94407e2, 6.25491e1, -3.91923, 1.21426e-1, -1.85668e-3, 1.11787e-5],
                   "Vmp": [4.60191e2, -7.37150e1, 4.70944, -1.49715e-1, 2.36935e-3, -1.49430e-5]},
}
FIT_MIN, FIT_MAX = 1e13, 1e16   # range used here (fits are valid to 1e16; non-monotonic below ~1e13 for ASEC)

COVER_UM = 100.0          # EXT-S3-06 ceria-doped coverglass
REAR_FR4_MM = 1.6         # [ASSUMPTION: wing substrate = 1.6 mm FR-4 PCB]
RHO_FR4 = 1.85            # g/cm3 [ASSUMPTION: FR-4 laminate density]
YEARS = g.eps["array_losses"]["design_life_years"]
ALT_KM = 513.0            # orbit.yaml mean geodetic altitude
I_EFF = 180.0 - g.INC     # retrograde -> prograde equivalent

R: dict = {}


def rec(key, val, unit, note=""):
    R[key] = {"value": val, "unit": unit, "note": note}
    v = f"{val:.5g}" if not isinstance(val, (list, tuple)) else ", ".join(f"{x:.4g}" for x in val)
    print(f"{key:<46s} {v:>20s} {unit:<10s} {note}")


def interp_thk(vals, t_cm, mode="loglog"):
    vals = np.asarray(vals, float)
    if mode == "linear":
        return float(np.interp(t_cm, THK_CM, vals))
    # log fluence vs log thickness, excluding the bare (t=0) column
    if t_cm <= THK_CM[1]:
        return float(np.interp(t_cm, THK_CM[:2], vals[:2]))
    return float(np.exp(np.interp(np.log(t_cm), np.log(THK_CM[1:]), np.log(vals[1:]))))


def fluence(kind, t_cm, alt=ALT_KM, inc=I_EFF, mode="loglog"):
    out = {}
    for i in (80, 90):
        tab = TAB[i][kind]
        alts = sorted(tab)
        lo = max(a for a in alts if a <= alt) if alt >= alts[0] else alts[0]
        hi = min(a for a in alts if a >= alt) if alt <= alts[-1] else alts[-1]
        flo, fhi = interp_thk(tab[lo], t_cm, mode), interp_thk(tab[hi], t_cm, mode)
        if hi == lo:
            out[i] = flo
        else:
            w = (alt - lo) / (hi - lo)
            out[i] = math.exp(math.log(flo) + w * (math.log(fhi) - math.log(flo)))
    w = (inc - 80.0) / 10.0
    return math.exp(math.log(out[80]) + w * (math.log(out[90]) - math.log(out[80])))


def rf(param, phi, cell="ASEC"):
    """Remaining factor from the Anspaugh fits; below FIT_MIN the value at FIT_MIN is
    used as a conservative floor (more damage than the fit's low-fluence region shows)."""
    x = math.log(min(max(phi, FIT_MIN), FIT_MAX))
    return sum(a * x**k for k, a in enumerate(FIT[cell][param]))


def eq_thk_cm(t_um, rho):
    return t_um * 1e-4 * rho / RHO_FS


def total_fluence(t_front_cm, t_rear_cm=None, param="pmax", solar="e_max", years=YEARS, alt=ALT_KM, mode="loglog"):
    e = fluence(solar, t_front_cm, alt, mode=mode)
    p = fluence(f"p_{param}", t_front_cm, alt, mode=mode)
    tot = e + p
    if t_rear_cm is not None:
        tot += fluence(solar, t_rear_cm, alt, mode=mode) + fluence(f"p_{param}", t_rear_cm, alt, mode=mode)
    return years * tot, years * e, years * p


def main():
    t_front = eq_thk_cm(COVER_UM, RHO_CMG)
    t_rear = REAR_FR4_MM * 0.1 * RHO_FR4 / RHO_FS
    rec("i_effective_deg", I_EFF, "deg", "180 - 97.39")
    rec("front_equiv_fused_silica_um", t_front * 1e4, "um", "100 um CMG x 2.554/2.2")
    rec("rear_equiv_fused_silica_mm", t_rear * 10, "mm", "1.6 mm FR-4 x 1.85/2.2 [ASSUMPTION]")

    # ---- benchmark: Anspaugh p. 9-8 worked interpolation (12 mil -> 1.56e16, 20 mil -> 6.26e15; 13.9 mil -> 1.34e16)
    bench = 1.56e16 + (13.9 - 12.0) / (20.0 - 12.0) * (6.26e15 - 1.56e16)
    rec("benchmark_anspaugh_interp", bench, "e/cm2", "handbook quotes 1.34e16")

    # ---- annual components at 513 km, 82.6 deg
    for kind in ("e_max", "e_min", "p_pmax", "p_voc", "p_isc"):
        rec(f"annual_{kind}_front", fluence(kind, t_front), "e/cm2/yr")
        rec(f"annual_{kind}_rear", fluence(kind, t_rear), "e/cm2/yr")
    rec("annual_e_max_bare", fluence("e_max", 0.0), "e/cm2/yr")
    rec("annual_p_pmax_bare", fluence("p_pmax", 0.0), "e/cm2/yr")

    cases = {}
    for life in ("BODY", "WING"):
        rear = None if life == "BODY" else t_rear
        for solar in ("e_max", "e_min"):
            for param in ("pmax", "voc", "isc"):
                tot, e, p = total_fluence(t_front, rear, param, solar)
                cases[(life, solar, param)] = tot
                rec(f"phi3yr_{life}_{solar}_{param}", tot, "e/cm2", f"electrons {e:.3g} + protons {p:.3g}")
    # sensitivity: linear interpolation in thickness (Anspaugh's own practice)
    tot_lin = total_fluence(t_front, t_rear, "pmax", "e_max", mode="linear")[0]
    rec("phi3yr_WING_e_max_pmax_linear_thk", tot_lin, "e/cm2", "linear thickness interpolation")
    # sensitivity: TLE-implied altitude 494 km
    rec("phi3yr_WING_e_max_pmax_494km", total_fluence(t_front, t_rear, "pmax", "e_max", alt=g.H_KM)[0], "e/cm2")

    # ---- remaining factors (radiation only)
    phi_p = cases[("WING", "e_max", "pmax")]
    phi_v = cases[("WING", "e_max", "voc")]
    phi_i = cases[("WING", "e_max", "isc")]
    for cell in ("ASEC", "Spectrolab"):
        rec(f"RF_Pmax_{cell}_fit_at_phi", rf("Pmax", phi_p, cell), "-", f"phi {phi_p:.3g} (floored at {FIT_MIN:.0e})")
        rec(f"RF_Voc_{cell}", rf("Voc", phi_v, cell), "-")
        rec(f"RF_Isc_{cell}", rf("Isc", phi_i, cell), "-")
        rec(f"RF_Pmax_{cell}_at_1e13", rf("Pmax", 1e13, cell), "-")
    # Spectrolab fit is monotonic below 1e13: evaluate it at the actual fluence too
    x = math.log(phi_p)
    rf_sp_actual = sum(a * x**k for k, a in enumerate(FIT["Spectrolab"]["Pmax"]))
    rec("RF_Pmax_Spectrolab_unfloored", rf_sp_actual, "-", "fit extrapolated below 1e13 (monotonic for this cell)")

    # ---- config ageing law
    a = g.eps["array_losses"]["annual_degradation"]
    lin = 1 - a * YEARS
    comp = (1 - a) ** YEARS
    rec("age_linear_3yr", lin, "-")
    rec("age_compounded_3yr", comp, "-")
    rec("age_difference_pct_points", (comp - lin) * 100, "%")
    yr = g.beta_year()
    betas = [b for _, b, _ in yr]
    ab = [abs(b) for b in betas]
    bw = betas[ab.index(max(ab))]
    fw = g.eclipse_fraction_cyl(math.radians(bw))
    G_lin = g.gen_closed(bw, fw, g.K_BOL * lin)["total"]
    G_comp = g.gen_closed(bw, fw, g.K_BOL * comp)["total"]
    rec("gen_EOL_linear_W", G_lin, "W")
    rec("gen_EOL_compounded_W", G_comp, "W")
    rec("gen_difference_W", G_comp - G_lin, "W")
    for yrs in (5.0,):
        rec(f"age_linear_{yrs:.0f}yr", 1 - a * yrs, "-")
        rec(f"age_compounded_{yrs:.0f}yr", (1 - a) ** yrs, "-")
    # sim per-sunlit-hour rate (eps.yaml comment) check
    rate_h = a / (8760 * 0.65)
    rec("sim_rate_per_sunlit_hour", rate_h, "1/h", "eps.yaml: 4.83e-6 /h")

    # ---- what fluence would the config's 3-yr factor imply on Pmax? (radiation-only reading)
    target = lin
    phi_implied = math.exp(brentq(lambda xx: sum(c * xx**k for k, c in enumerate(FIT["ASEC"]["Pmax"])) - target,
                                  math.log(1e13), math.log(1e16)))
    rec("phi_implied_by_config_ASEC", phi_implied, "e/cm2", f"Pmax RF = {target}")
    rec("ratio_implied_to_trapped", phi_implied / phi_p, "-")
    # non-radiation allowance left inside the config factor
    rf_rad = rf("Pmax", phi_p, "ASEC")
    rec("nonradiation_allowance_3yr", lin / rf_rad, "-", "config factor / radiation remaining factor")
    rec("nonradiation_allowance_per_yr", 1 - (lin / rf_rad) ** (1 / YEARS), "1/yr")

    # ---- problem support: EOL I-V at 1e15, DDD, SPE allowance, 5-year area
    for k in ("Isc", "Voc", "Imp", "Vmp", "Pmax"):
        rec(f"P_RF_{k}_ASEC_1e15", rf(k, 1e15), "-")
    rec("P_Pmp_from_Imp_Vmp_1e15", rf("Imp", 1e15) * rf("Vmp", 1e15), "-", "product vs direct Pmax fit")
    cell = {"Isc": 0.519096, "Voc": 2.700, "Imp": 0.504308, "Vmp": 2.411}   # ch03 WE3.1
    for k, v in cell.items():
        rec(f"P_EOL_1e15_{k}", v * rf(k, 1e15), "A or V")
    ff_eol = 0.867524 * rf("Imp", 1e15) * rf("Vmp", 1e15) / (rf("Isc", 1e15) * rf("Voc", 1e15))
    rec("P_EOL_1e15_FF", ff_eol, "-")
    rec("P_area_ratio_5yr_vs_3yr_compounded", (1 - a) ** 3 / (1 - a) ** 5, "-")
    rec("P_DDD_1MeV_eq_MeV_per_g", phi_p * 26.5 * 1e-6, "MeV/g", "phi x NIEL(1 MeV e, GaAs) 26.5 eV cm2/g (Summers 1994)")
    rec("P_2MeV_to_1MeV_factor_quadratic", (44.2 / 26.5) ** 2, "-", "p-type GaAs, quadratic NIEL (Summers 1994)")
    rec("P_2MeV_to_1MeV_factor_linear", 44.2 / 26.5, "-")
    phi95 = math.exp(brentq(lambda xx: sum(c * xx**k for k, c in enumerate(FIT["ASEC"]["Pmax"])) - 0.95,
                            math.log(1e13), math.log(1e16)))
    rec("P_phi_for_RF095_ASEC", phi95, "e/cm2")
    rec("P_extra_fluence_for_RF095", phi95 - phi_p, "e/cm2")
    rec("P_area_ratio_5yr_vs_3yr", (1 - a * 3) / (1 - a * 5), "-", "linear law, same EOL generation")

    # ---- coverglass trade (wing, solar max, Pmax), mass on the whole array
    A_cells = g.A_BODY + g.A_W
    trade = []
    for t_um in (50.0, 75.0, 100.0, 150.0, 300.0):
        tf = eq_thk_cm(t_um, RHO_CMG)
        phi = total_fluence(tf, t_rear, "pmax", "e_max")[0]
        m_g = RHO_CMG * 1e3 * (t_um * 1e-6) * A_cells * 1e3   # g  (kg/m3 * m * m2 -> kg -> g)
        x = math.log(phi)
        rf_sp = sum(c * x**k for k, c in enumerate(FIT["Spectrolab"]["Pmax"]))
        trade.append({"t_um": t_um, "phi": phi, "RF_floor_ASEC": rf("Pmax", phi), "RF_Spectrolab": rf_sp,
                      "mass_g": m_g})
        rec(f"cover_{t_um:.0f}um_phi", phi, "e/cm2", f"mass {m_g:.1f} g on {A_cells:.3f} m2; RF(Spectrolab) {rf_sp:.4f}")
    R["_cover_trade"] = trade
    # bare-cell (no coverglass) fluence: why coverglass exists
    rec("phi3yr_bare_front_pmax", total_fluence(0.0, None, "pmax", "e_max")[0], "e/cm2")
    rec("RF_Pmax_bare_ASEC", rf("Pmax", total_fluence(0.0, None, "pmax", "e_max")[0]), "-")

    # ---- altitude scaling (Pmax, solar max, 100 um CMG, infinite backshielding)
    alt_series = []
    for alt in (277.0, 400.0, 463.0, 513.0, 555.0, 700.0, 800.0, 833.0):
        e = fluence("e_max", t_front, alt) * YEARS
        p = fluence("p_pmax", t_front, alt) * YEARS
        alt_series.append({"alt": alt, "e": e, "p": p, "tot": e + p})
        rec(f"alt_{alt:.0f}km_phi3yr", e + p, "e/cm2", f"e {e:.3g} p {p:.3g}")
    R["_alt_series"] = alt_series
    # fit curves for figure
    phis = np.logspace(13, 16, 61)
    R["_rf_curves"] = {"phi": phis.tolist(),
                       **{f"{c}_{k}": [sum(a_ * math.log(p_)**j for j, a_ in enumerate(FIT[c][k])) for p_ in phis]
                          for c in FIT for k in ("Pmax", "Voc", "Isc")}}
    # coverglass curve (front only, infinite backshielding) for figure
    ts = np.linspace(25, 300, 56)
    R["_cover_curve"] = {"t_um": ts.tolist(),
                         "phi_e": [fluence("e_max", eq_thk_cm(t, RHO_CMG)) * YEARS for t in ts],
                         "phi_p": [fluence("p_pmax", eq_thk_cm(t, RHO_CMG)) * YEARS for t in ts]}
    # ---- string voltage relevant to arcing: adjacent-string difference, worst case cold Voc
    voc_cold_cell = 2.700 + (-6.0e-3) * (-60.0 - 28.0)     # EXT-S3-09 dVoc/dT; EXT-S3-07 -60 C
    rec("voc_cell_cold_V", voc_cold_cell, "V", "Voc at -60 C, EXT-S3-09 coefficient")
    rec("voc_string18_cold_V", 18 * voc_cold_cell, "V", "18 cells, EXT-S3-03")
    rec("vmp_string18_hot_BOL_V", 18 * (2.411 - 6.2e-3 * 37), "V", "18 cells at 65 C, EXT-S3-02")
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "ch04_array_fluence.json").write_text(json.dumps(R, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
