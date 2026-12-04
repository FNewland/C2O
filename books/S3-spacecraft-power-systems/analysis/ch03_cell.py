#!/usr/bin/env python3
"""S3 chapter 3 -- solar cell I-V model, multi-junction current matching, temperature.

* Single-diode fit of the EOSAT-1 cell (EXT-S3-01, AZUR 3G30-Advanced, SoA2026 Table 3-1)
  to Isc, Voc, MPP and dP/dV = 0 at the MPP, with an assumed shunt resistance.
* Independent solution of the implicit diode equation two ways (Newton iteration
  and the explicit Lambert-W form) as the cross-check the brief asks for.
* Ideal photocurrent available to each junction of an InGaP/GaAs/Ge stack from
  the AM0 spectrum (Willson 1985 composite, Anspaugh 1996 Table 3-1).
* Temperature behaviour: config power coefficient, EXT-S3-02 coefficients, a
  first-principles Voc coefficient, and the diode model run at 28/65/-60 degC.
* Fill factors of the SoA2026 Table 3-1 cells.

Run: python3 books/S3-spacecraft-power-systems/analysis/ch03_cell.py
Writes analysis/out/ch03_cell.json (curves for the figures included).
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, fsolve
from scipy.special import lambertw

import ch02_geometry as g

HERE = Path(__file__).resolve().parent
Q = 1.602176634e-19
KB = 1.380649e-23
H = 6.62607015e-34
C = 2.99792458e8

# EXT-S3-01: AZUR 3G30-Advanced, BOL, AM0, 28 degC (SoA2026 Table 3-1)
VOC, VMP = 2.700, 2.411            # V
JSC, JMP = 17.2, 16.71             # mA/cm^2
PMP_TABLE = 403.0                  # W/m^2 (SoA2026 Table 3-1)
ETA_TABLE = 0.295
AREA_CM2 = 30.18                   # EXT-S3-02 [ASSUMPTION]
T0_C = 28.0
RSH_SPEC = 1.0e5                   # ohm cm^2 [ASSUMPTION: 3.3 kohm per cell; see the Rsh sweep]
DVMP_DT = -6.2e-3                  # V/K per cell, EXT-S3-02 [ASSUMPTION]
DJMP_DT = 0.01                     # mA/cm^2/K, EXT-S3-02 [ASSUMPTION]; used also for Jsc
DVOC_DT = -6.0e-3                  # V/K per cell, EXT-S3-09 [ASSUMPTION] (as the ch05 cell model)
EG = {"InGaP": 1.86, "GaAs": 1.42, "Ge": 0.67}   # eV at ~300 K [ASSUMPTION: nominal bandgaps]

R: dict = {}


def rec(key, val, unit, note=""):
    R[key] = {"value": val, "unit": unit, "note": note}
    v = f"{val:.6g}" if not isinstance(val, (list, tuple)) else ", ".join(f"{x:.5g}" for x in val)
    print(f"{key:<44s} {v:>22s} {unit:<8s} {note}")


def vt(Tc):
    return KB * (Tc + 273.15) / Q


def current_newton(V, p, Tc):
    Iph, I0, n, Rs, Rsh = p
    a = n * vt(Tc)
    I = Iph
    for _ in range(200):
        e = math.exp(min((V + I * Rs) / a, 700))
        f = Iph - I0 * (e - 1) - (V + I * Rs) / Rsh - I
        df = -I0 * e * Rs / a - Rs / Rsh - 1
        dI = -f / df
        I += dI
        if abs(dI) < 1e-13:
            break
    return I


def current_lambertw(V, p, Tc):
    """Explicit single-diode solution with the Lambert W function."""
    Iph, I0, n, Rs, Rsh = p
    a = n * vt(Tc)
    x = Rs * I0 * Rsh / (a * (Rs + Rsh)) * np.exp(Rsh * (Rs * (Iph + I0) + V) / (a * (Rs + Rsh)))
    W = np.real(lambertw(x))
    return (Rsh * (Iph + I0) - V) / (Rs + Rsh) - a / Rs * W


def fit(rsh_spec=None):
    A = AREA_CM2
    Isc, Imp = JSC * A / 1000, JMP * A / 1000
    Rsh = (RSH_SPEC if rsh_spec is None else rsh_spec) / A
    a_t = vt(T0_C)

    def params(n, Rs):
        a = n * a_t
        # Voc and Isc conditions, I0 and Iph together (I0 term at Isc is negligible but kept)
        I0 = 1e-30
        for _ in range(50):
            Iph = Isc * (1 + Rs / Rsh) + I0 * (math.exp(Isc * Rs / a) - 1)
            I0 = (Iph - VOC / Rsh) / (math.exp(VOC / a) - 1)
        return Iph, I0

    def f_mpp_point(n, Rs):
        Iph, I0 = params(n, Rs)
        a = n * a_t
        return Iph - I0 * (math.exp((VMP + Imp * Rs) / a) - 1) - (VMP + Imp * Rs) / Rsh - Imp

    def n_of(Rs):
        return brentq(lambda n: f_mpp_point(n, Rs), 0.3, 12.0, xtol=1e-14)

    def f_slope(Rs):
        n = n_of(Rs)
        Iph, I0 = params(n, Rs)
        a = n * a_t
        g1 = I0 * math.exp((VMP + Imp * Rs) / a) / a + 1 / Rsh
        dIdV = -g1 / (1 + Rs * g1)
        return dIdV + Imp / VMP

    Rs = brentq(f_slope, 0.01, 0.3, xtol=1e-15)
    n = n_of(Rs)
    Iph, I0 = params(n, Rs)
    resid = max(abs(f_mpp_point(n, Rs)) / Isc, abs(f_slope(Rs)) * VMP / Imp,
                abs(Iph - I0 * (math.exp(VOC / (n * a_t)) - 1) - VOC / Rsh) / Isc)
    return (Iph, I0, n, Rs, Rsh), resid


def mpp(p, Tc):
    V = np.linspace(0, 3.6, 3601)
    I = current_lambertw(V, p, Tc)
    P = V * I
    k = int(np.argmax(P))
    # refine
    f = lambda v: v * current_newton(v, p, Tc)
    from scipy.optimize import minimize_scalar
    r = minimize_scalar(lambda v: -f(v), bounds=(V[max(k - 5, 0)], V[min(k + 5, len(V) - 1)]), method="bounded",
                        options={"xatol": 1e-9})
    vm = r.x
    return vm, current_newton(vm, p, Tc), -r.fun


def voc_of(p, Tc):
    return brentq(lambda v: current_newton(v, p, Tc), 0.5, 4.5, xtol=1e-12)


def main():
    p, res = fit()
    Iph, I0, n, Rs, Rsh = p
    A = AREA_CM2
    rec("fit_residual_max", res, "-")
    for lab, rs_ in (("500ohm", 500.0 * AREA_CM2), ("1e4ohmcm2", 1e4), ("1e5ohmcm2", 1e5), ("1e8ohmcm2", 1e8)):
        try:
            q, _ = fit(rs_)
            rec(f"sweep_{lab}_n_total", q[2], "-", f"Rsh {q[4]:.4g} ohm")
            rec(f"sweep_{lab}_Rs_ohm", q[3], "ohm")
        except ValueError:
            rec(f"sweep_{lab}_n_total", float("nan"), "-", "no solution with Rs > 0")
    rec("Iph_A", Iph, "A")
    rec("I0_A", I0, "A")
    rec("n_ideality_total", n, "-", "whole stack; three junctions in series")
    rec("n_per_junction_mean", n / 3, "-")
    rec("Rs_ohm", Rs, "ohm")
    rec("Rs_spec_ohm_cm2", Rs * A, "ohm cm2")
    rec("Rsh_ohm", Rsh, "ohm", "assumed 1e5 ohm cm2")
    Isc, Imp = JSC * A / 1000, JMP * A / 1000
    rec("Isc_A", Isc, "A")
    rec("Imp_A", Imp, "A")
    rec("Pmp_cell_W", VMP * Imp, "W")
    FF = VMP * JMP / (VOC * JSC)
    rec("FF", FF, "-")
    rec("Pmp_areal_W_m2", VMP * JMP * 10, "W/m2", f"SoA table {PMP_TABLE}")
    rec("eta_at_1361", VMP * JMP * 10 / g.S0, "-", "with Kopp-Lean TSI")
    rec("implied_reference_irradiance", PMP_TABLE / ETA_TABLE, "W/m2", "SoA Pmp / SoA efficiency")
    rec("config_cell_power_density", g.S0 * g.eps["cell_efficiency"], "W/m2")
    # cross-check the two solvers and the fitted points
    V = np.linspace(0, VOC, 271)
    In = np.array([current_newton(v, p, T0_C) for v in V])
    Iw = current_lambertw(V, p, T0_C)
    rec("solver_max_diff_A", float(np.max(np.abs(In - Iw))), "A", "Newton vs Lambert-W")
    vm, im, pm = mpp(p, T0_C)
    rec("model_Vmp_V", vm, "V")
    rec("model_Imp_A", im, "A")
    rec("model_Pmp_W", pm, "W")
    rec("model_Voc_V", voc_of(p, T0_C), "V")
    rec("model_Isc_A", current_newton(0.0, p, T0_C), "A")
    # shunt sensitivity: Rsh -10 % and /10
    for lab, fac in (("Rsh_minus10pct", 0.9), ("Rsh_div10", 0.1)):
        q = (Iph, I0, n, Rs, Rsh * fac)
        rec(f"Pmp_change_{lab}", mpp(q, T0_C)[2] / pm - 1, "-")
    # series resistance sensitivity: Rs doubled
    q = (Iph, I0, n, 2 * Rs, Rsh)
    rec("Pmp_change_Rs_x2", mpp(q, T0_C)[2] / pm - 1, "-")
    # reverse bias: current at -5 V in the model (no breakdown modelled)
    rec("I_at_minus5V_A", current_newton(-5.0, p, T0_C), "A", "single-diode, no breakdown term")

    rec("P_Voc_from_diode_eq_V", n * vt(T0_C) * math.log((Iph - VOC / Rsh) / I0 + 1), "V", "n Vt ln((Iph - Voc/Rsh)/I0 + 1)")
    rec("P_Voc_ideal_Iph_over_I0_V", n * vt(T0_C) * math.log(Iph / I0), "V", "neglecting the shunt term")
    rec("P_dVoc_half_sun_per_junction_n1_V", vt(T0_C) * math.log(2), "V")
    rec("P_dVoc_half_sun_fitted_V", n * vt(T0_C) * math.log(2), "V")
    rec("ratio_Imp_Isc_data", Imp / Isc, "-")
    rec("ratio_Vmp_Voc_data", VMP / VOC, "-")
    q3 = (Isc, Isc / (math.exp(VOC / (3 * vt(T0_C))) - 1), 3.0, 1e-9, 1e12)
    vm3, im3, _ = mpp(q3, T0_C)
    rec("ratio_Imp_Isc_ideal_n3", im3 / Isc, "-", "ideal diode n=3, no resistances")
    rec("ratio_Vmp_Voc_ideal_n3", vm3 / VOC, "-")
    # ---------- temperature
    T_hot = g.al["array_temp_sunlit_c"]
    dT = T_hot - T0_C
    rec("power_factor_65C_config", 1 + g.al["temp_coeff_per_c"] * dT, "-")
    rec("Vmp_65C_EXT_V", VMP + DVMP_DT * dT, "V")
    rec("Jmp_65C_EXT_mA_cm2", JMP + DJMP_DT * dT, "mA/cm2")
    implied = DVMP_DT / VMP + DJMP_DT / JMP
    rec("implied_power_coeff_per_K", implied, "1/K", "dVmp/Vmp + dJmp/Jmp")
    rec("Pmp_65C_EXT_ratio", (VMP + DVMP_DT * dT) * (JMP + DJMP_DT * dT) / (VMP * JMP), "-")
    # first-principles Voc coefficient for three ideal junctions
    Tk = T0_C + 273.15
    egsum = sum(EG.values())
    gamma = 3.0
    dvoc_ideal = (VOC - egsum - 3 * gamma * KB * Tk / Q) / Tk
    rec("dVoc_dT_ideal_V_per_K", dvoc_ideal, "V/K", "(Voc - sum Eg - 3*gamma*kT/q)/T, gamma=3, n_i=1")
    rec("dVoc_ideal_over_EXT_S3_09", dvoc_ideal / DVOC_DT, "-")
    rec("dVoc_dT_ideal_without_T3", (VOC - egsum) / Tk, "V/K", "neglecting the T^3 prefactor")
    # temperature-scaled diode model: Iph linear, I0 chosen to give the Voc coefficient
    def at_temp(Tc, dvoc=DVOC_DT):
        Iph_T = Iph + DJMP_DT * A / 1000 * (Tc - T0_C)
        voc_T = VOC + dvoc * (Tc - T0_C)
        a = n * vt(Tc)
        I0_T = (Iph_T - voc_T / Rsh) / (math.exp(voc_T / a) - 1)
        return (Iph_T, I0_T, n, Rs, Rsh)
    curves = {}
    for Tc in (T0_C, T_hot, -60.0):
        q = at_temp(Tc)
        vm_, im_, pm_ = mpp(q, Tc)
        rec(f"T{Tc:+.0f}_Vmp_V", vm_, "V")
        rec(f"T{Tc:+.0f}_Pmp_W", pm_, "W")
        rec(f"T{Tc:+.0f}_Voc_V", voc_of(q, Tc), "V")
        Vv = np.linspace(0, voc_of(q, Tc), 300)
        curves[f"{Tc:+.0f}"] = {"V": Vv.tolist(), "I": current_lambertw(Vv, q, Tc).tolist()}
    q65 = at_temp(T_hot)
    model_coeff = (mpp(q65, T_hot)[2] / pm - 1) / dT
    rec("model_power_coeff_per_K", model_coeff, "1/K", f"config {g.al['temp_coeff_per_c']}")
    model_vmp_coeff = (mpp(q65, T_hot)[0] - vm) / dT
    rec("model_dVmp_dT_V_per_K", model_vmp_coeff, "V/K", f"EXT-S3-02 {DVMP_DT}")
    q65i = at_temp(T_hot, dvoc_ideal)
    rec("model_power_coeff_ideal_dVoc_per_K", (mpp(q65i, T_hot)[2] / pm - 1) / dT, "1/K", "with the ideal dVoc/dT")
    rec("model_dVmp_dT_ideal_dVoc_V_per_K", (mpp(q65i, T_hot)[0] - vm) / dT, "V/K")
    # temperature at which Pmp falls 10 % with the config coefficient
    rec("T_for_minus10pct_Pmp_C", T0_C + (-0.10) / g.al["temp_coeff_per_c"], "degC")
    R["_curves"] = curves

    # ---------- AM0 and current matching (ideal QE = 1 in each band)
    rows = []
    with open(HERE / "data" / "am0_willson1985_anspaugh1996_table3-1.csv", encoding="utf-8") as fh:
        for r in csv.reader(l for l in fh if not l.startswith("#")):
            if r[0].startswith("lambda"):
                continue
            rows.append((float(r[0]), float(r[1])))
    lam = np.array([r[0] for r in rows]) * 1e-6        # m
    E = np.array([r[1] for r in rows]) * 10.0 / 1e-6   # mW/cm2/um -> W/m2/m
    tot = float(np.trapezoid(E, lam))
    rec("am0_table_integral_W_m2", tot, "W/m2", "0.205-2.95 um")
    phot = E * lam / (H * C)                           # photons/s/m2/m
    edges = {k: H * C / (v * Q) for k, v in EG.items()}  # m
    rec("cutoff_InGaP_nm", edges["InGaP"] * 1e9, "nm")
    rec("cutoff_GaAs_nm", edges["GaAs"] * 1e9, "nm")
    rec("cutoff_Ge_nm", edges["Ge"] * 1e9, "nm")
    scale = g.S0 / tot   # scale the tabulated spectrum to 1361 W/m2 (the table stops at 2.95 um)
    def band_current(lo, hi, s=1.0):
        m = (lam >= lo) & (lam < hi)
        return Q * float(np.trapezoid(phot[m] * s, lam[m])) * scale / 10.0   # A/m2 -> mA/cm2
    J = {"InGaP": band_current(0, edges["InGaP"]),
         "GaAs": band_current(edges["InGaP"], edges["GaAs"]),
         "Ge": band_current(edges["GaAs"], edges["Ge"])}
    for k, v in J.items():
        rec(f"J_ideal_{k}_mA_cm2", v, "mA/cm2", "QE = 1 within the band, spectrum scaled to 1361")
    rec("J_ideal_limiting_mA_cm2", min(J["InGaP"], J["GaAs"]), "mA/cm2")
    rec("Jsc_over_ideal_limit", JSC / min(J["InGaP"], J["GaAs"]), "-", "effective EQE of the limiting junction")
    rec("Ge_excess_ratio", J["Ge"] / min(J["InGaP"], J["GaAs"]), "-")
    # Current matching by top-cell thinning: the top junction absorbs a fraction x of the
    # above-gap blue photons, the rest reach the middle junction.
    Jm = 0.5 * (J["InGaP"] + J["GaAs"])
    x = Jm / J["InGaP"]
    rec("J_matched_ideal_mA_cm2", Jm, "mA/cm2", "top thinned so top = middle")
    rec("top_absorbed_fraction_x", x, "-")
    rec("Jsc_over_matched_ideal", JSC / Jm, "-")
    for lab, s_ in (("blue_plus5", 1.05), ("blue_minus5", 0.95)):
        jt = x * J["InGaP"] * s_
        jmid = (1 - x) * J["InGaP"] * s_ + J["GaAs"]
        rec(f"stack_current_change_{lab}", min(jt, jmid) / Jm - 1, "-",
            "+/-5 % irradiance below the InGaP edge, matched stack")
    R["_am0"] = {"lambda_um": (lam * 1e6).tolist(), "E_W_m2_um": (E * 1e-6 * scale).tolist(),
                 "edges_nm": {k: v * 1e9 for k, v in edges.items()}}

    # ---------- SoA2026 Table 3-1 fill factors
    soa = [("AZUR", "3G30-Adv", 29.5, 2.7, 2.411, 17.2, 16.71),
           ("AZUR", "4G32-Adv", 31.5, 3.426, 2.999, 15.2, 14.37),
           ("AZUR", "TJ 3G28C", 28.0, 2.667, 2.37, 16.77, 16.14),
           ("Rocket Lab", "ZTJ", 29.5, 2.726, 2.41, 17.4, 16.5),
           ("Rocket Lab", "ZTJ+", 29.4, 2.69, 2.39, 17.1, 16.65),
           ("Rocket Lab", "ZTJ Omega", 30.2, 2.73, 2.43, 17.4, 16.8),
           ("Rocket Lab", "Z4J", 31.3, 3.95, 3.54, 12.0, 11.5),
           ("Rocket Lab", "IMM-alpha", 32.0, 4.78, 4.28, 10.7, 10.12),
           ("Rocket Lab", "ZTJM", 29.5, 2.72, 2.38, 17.1, 16.5),
           ("Spectrolab", "XTJ", 29.5, 2.633, 2.348, 17.76, 17.02),
           ("Spectrolab", "XTJ-Prime", 30.7, 2.715, 2.39, 18.1, 17.4),
           ("Spectrolab", "XTE-SF", 32.2, 2.75, 2.435, 18.6, 17.8),
           ("Spectrolab", "XTE-HF", 32.1, 2.782, 2.49, 18.0, 17.4),
           ("Spectrolab", "XTE-LILT", 31.6, 2.755, 2.459, 18.1, 17.4),
           ("Spectrolab", "UTJ", 28.4, 2.66, 2.35, 17.14, 16.38),
           ("Spectrolab", "TASC", 27.0, 2.52, 2.19, 32.0, 28.0),
           ("Spectrolab", "ITJ", 26.8, 2.565, 2.27, 16.9, 16.0),
           ("AZUR", "Silicon S 32", 16.8, 0.628, 0.528, 45.8, 43.4)]
    tab = []
    for mf, nm, eta, voc, vmp, jsc, jmp in soa:
        ff = vmp * jmp / (voc * jsc)
        pmp = vmp * jmp * 10
        tab.append({"maker": mf, "cell": nm, "eta": eta, "FF": ff, "Pmp_W_m2": pmp,
                    "ref_irr": pmp / (eta / 100)})
        print(f"  SoA {nm:<13s} FF {ff:.3f}  Pmp {pmp:6.1f} W/m2  Pmp/eta {pmp/(eta/100):7.1f}")
    R["_soa"] = tab
    ffs = [t["FF"] for t in tab]
    rec("soa_FF_range", (min(ffs), max(ffs)), "-")
    # 1U comparison (problem): silicon vs TJ on a 1U face 0.01 m2 x 80 % packing
    for nm, t in (("Si_S32", tab[-1]), ("TJ_3G30", tab[0])):
        rec(f"one_U_face_{nm}_W", t["Pmp_W_m2"] * 0.01 * 0.80, "W", "0.01 m2 face, 80 % packing, BOL 28 C")
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "ch03_cell.json").write_text(json.dumps(R, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
