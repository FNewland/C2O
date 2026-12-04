#!/usr/bin/env python3
"""D3 Chapter 8 -- displacement damage: solar-array end-of-life factor and
imager-detector displacement-damage-equivalent fluence for EOSAT-1.

NIEL: ECSS-E-HB-10-12A Tables 8-10 (worst-case columns; protons 1-220 MeV,
electrons 0.2-200 MeV, Si and GaAs).  The GaAs proton worst-case entry printed
as 0.0422 at 40 MeV is a misprint for 0.00422 (both source columns give ~0.004).
Cells: AZUR SPACE 3G30-Advanced CIC (data sheet DB 00010893-02, 2026): 100 um
coverglass; Pmp = Vmp x Imp at 1 MeV electron fluences 0, 5e13, 2.5e14, 5e14,
1e15, 1e16 e/cm^2.
Transport: semi-infinite slab per side (path t/mu), straight-ahead CSDA through
the coverglass (NIST PSTAR/ESTAR "Glass, Pyrex", rho 2.23 g/cm^3, standing in for
ceria-doped borosilicate [ASSUMPTION]) on the front and an Al-equivalent
substrate on the rear (wing: 0.625 g/cm^2, sensitivity 0.15 g/cm^2 [ASSUMPTION]).
DDD (MeV/g) = sum_sides (1/2) int dPhi/dE int_0^1 NIEL(E'(E, t/mu)) dmu dE.
Equivalent 1 MeV electron fluence = DDD / NIEL_e(GaAs, 1 MeV) (ECSS-E-ST-10-12
8.5.2.1 a.1, linear NIEL hypothesis).
Remaining power: fit P/P0 = 1 - C log10(1 + Phi/Phi_x) to the data sheet.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
from scipy.optimize import curve_fit

HERE = Path(__file__).resolve().parent


def _load(name, fn):
    s = importlib.util.spec_from_file_location(name, HERE / fn)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


ch05 = _load("ch05", "ch05_range_energy.py")
dd = _load("dd", "ch06_dose_depth.py")

# ECSS-E-HB-10-12A NIEL tables (MeV cm^2/g), worst-case columns
NIEL_P_E = np.array([1, 2, 3, 5, 10, 20, 30, 40, 50, 60, 80, 100, 120, 150, 180, 200, 220.0])
NIEL_P_SI = np.array([0.0638, 0.0329, 0.0273, 0.0167, 0.00962, 0.0068, 0.00563, 0.00444, 0.00388,
                      0.0035, 0.00289, 0.00260, 0.00222, 0.0021, 0.002, 0.00194, 0.0015])
NIEL_P_GAAS = np.array([0.054, 0.0289, 0.0199, 0.0125, 0.00659, 0.0047, 0.0043, 0.00422, 0.00416,
                        0.00403, 0.00386, 0.0037, 0.0038, 0.0038, 0.0038, 0.004, 0.0041])
NIEL_E_E = np.array([0.2, 0.4, 0.6, 0.8, 1, 2, 4, 6, 8, 10, 20, 40, 60, 80, 100, 150, 200.0])
NIEL_E_SI = np.array([4.56e-6, 1.28e-5, 2.02e-5, 2.66e-5, 3.21e-5, 5.22e-5, 7.58e-5, 9.05e-5, 1.01e-4,
                      1.09e-4, 1.34e-4, 1.54e-4, 1.62e-4, 1.67e-4, 1.69e-4, 1.73e-4, 1.73e-4])
NIEL_E_GAAS = np.array([1.77e-6, 7.52e-6, 1.37e-5, 1.92e-5, 2.40e-5, 4.10e-5, 5.93e-5, 7.04e-5, 7.84e-5,
                        8.94e-5, 1.06e-4, 1.29e-4, 1.42e-4, 1.52e-4, 1.58e-4, 1.73e-4, 1.73e-4])
# AZUR 3G30A CIC data sheet
FLU = np.array([0, 5e13, 2.5e14, 5e14, 1e15, 1e16])
VMP = np.array([2400, 2326, 2287, 2251, 2220, 2117.0])
IMP = np.array([1170, 1163, 1161, 1157, 1124, 835.0])
COVER_UM = 100.0
RHO_GLASS = 2.23


def niel(E, table_E, table_v, low_hold=True):
    E = np.asarray(E, float)
    v = np.exp(np.interp(np.log(np.clip(E, table_E[0], table_E[-1])), np.log(table_E), np.log(table_v)))
    return np.where(E > 0, v, 0.0)


def slab_ddd(sp_key, sp, t, Tp, Te, nielp, niele, nmu=200):
    mu = (np.arange(nmu) + 0.5) / nmu
    Eg, dF, _ = sp[sp_key]
    tot = 0.0
    for m in mu:
        if sp_key in ("p", "s"):
            Er = Tp.residual(Eg, t / m)
            # protons stopping inside the cell: held at the 1 MeV NIEL (table floor), only if E'>0.1 MeV
            v = np.where(Er > 0.1, niel(Er, NIEL_P_E, nielp), 0.0)
        else:
            Er = Te.residual(Eg, t / m)
            v = np.where(Er > NIEL_E_E[0], niel(Er, NIEL_E_E, niele), 0.0)
        tot += np.trapezoid(dF * v, Eg)
    return 0.5 * tot / nmu


def rf_model(phi, C, phix):
    return 1 - C * np.log10(1 + phi / phix)


def rf_interp(phi, rf):
    """Data-sheet remaining factor: linear in fluence from BOL to 5e13, then linear in
    log10(fluence) between the published points."""
    phi = float(phi)
    if phi <= FLU[1]:
        return float(1 - (1 - rf[1]) * phi / FLU[1])
    return float(np.interp(np.log10(phi), np.log10(FLU[1:]), rf[1:]))


def main():
    res = {}
    P = VMP * IMP
    rf = P / P[0]
    popt, _ = curve_fit(rf_model, FLU, rf, p0=(0.2, 1e14))
    res["datasheet_rf"] = dict(zip([f"{f:.1e}" for f in FLU], rf.round(4).tolist()))
    res["fit_C_phix"] = popt.tolist()
    res["fit_residual_max"] = float(np.max(np.abs(rf_model(FLU, *popt) - rf)))
    res["eta_bol_cic_1367"] = 28.8
    gP, gE = ch05.table("pstar", "Pyrex"), ch05.table("estar", "Pyrex")
    aP, aE = ch05.table("pstar", "Al"), ch05.table("estar", "Al")
    t_front = COVER_UM * 1e-4 * RHO_GLASS
    res["coverglass_g_cm2"] = t_front
    out = {}
    for dur in ("3yr", "2yr"):
        for cl in ("0.95", "0.9"):
            sp = dd.spectra(dur, cl)
            for rear in (0.625, 0.15):
                comp = {}
                for k in ("p", "s", "e"):
                    front = slab_ddd(k, sp, t_front, gP, gE, NIEL_P_GAAS, NIEL_E_GAAS)
                    back = slab_ddd(k, sp, rear, aP, aE, NIEL_P_GAAS, NIEL_E_GAAS)
                    comp[k] = {"front": front, "rear": back}
                ddd = sum(v["front"] + v["rear"] for v in comp.values())
                phi_eq = ddd / 2.40e-5
                out[f"{dur}_{cl}_rear{rear}"] = {
                    "components_MeV_g": comp, "DDD_MeV_g": ddd, "phi_1MeV_eq": phi_eq,
                    "remaining_factor": rf_interp(phi_eq, rf),
                    "remaining_factor_logfit": float(rf_model(phi_eq, *popt)),
                    "share": {k: (v["front"] + v["rear"]) / ddd for k, v in comp.items()}}
    res["cases"] = out
    h = out["3yr_0.95_rear0.625"]
    res["head"] = {"DDD": h["DDD_MeV_g"], "phi_eq": h["phi_1MeV_eq"], "rf_3yr": h["remaining_factor"],
                   "rf_2yr": out["2yr_0.95_rear0.625"]["remaining_factor"],
                   "eps_yaml_3yr": 1 - 3 * 0.0275, "eps_yaml_2yr": 1 - 2 * 0.0275,
                   "equiv_annual_loss_pct": (1 - h["remaining_factor"]) / 3 * 100}
    # sensitivity: proton damage weighted k x NIEL relative to electrons (bounding the
    # known departure of GaAs cells from the linear NIEL hypothesis)
    sens = {}
    for k in (1, 3, 10, 30):
        c = h["components_MeV_g"]
        dd_k = k * sum(c[q]["front"] + c[q]["rear"] for q in ("p", "s")) + c["e"]["front"] + c["e"]["rear"]
        ph = dd_k / 2.40e-5
        sens[k] = {"phi_eq": ph, "rf_3yr": rf_interp(ph, rf), "rf_3yr_logfit": float(rf_model(ph, *popt))}
    res["proton_weight_sensitivity"] = sens
    # check: 10 MeV proton to 1 MeV electron damage ratio in GaAs from NIEL
    res["ratio_10MeVp_to_1MeVe_GaAs"] = 0.00659 / 2.40e-5
    # second route for the dominant term: trapped protons through the glass, mean NIEL x fluence
    sp = dd.spectra("3yr", "0.95")
    Eg, dF, Fg = sp["p"]
    Er = gP.residual(Eg, t_front)
    m = Er > 0.1
    res["check_front_p_normal_incidence"] = float(0.5 * np.trapezoid(dF[m] * niel(Er[m], NIEL_P_E, NIEL_P_GAAS), Eg[m]))
    # bare-cell limiting case: no coverglass on the front
    res["no_cover_front_p_MeV_g"] = float(slab_ddd("p", sp, 1e-6, gP, gE, NIEL_P_GAAS, NIEL_E_GAAS))
    # coverglass thickness that halves the front-side proton+electron DDD
    def front(t):
        return sum(slab_ddd(k, sp, t, gP, gE, NIEL_P_GAAS, NIEL_E_GAAS) for k in ("p", "s", "e"))
    f100 = front(t_front)
    ths = np.array([100, 150, 200, 300, 400, 500, 750, 1000]) * 1e-4 * RHO_GLASS
    fr = [front(t) for t in ths]
    res["front_vs_cover_um"] = dict(zip([100, 150, 200, 300, 400, 500, 750, 1000], fr))
    half = np.interp(np.log(0.5 * f100), np.log(fr[::-1]), ths[::-1])
    res["cover_um_halving_front"] = float(half / RHO_GLASS * 1e4)

    # Imager CCD: Si TNID behind a solid-sphere shield, 10 MeV proton-equivalent fluence
    def sphere_tnid(x, sp):
        tot = 0.0
        for k in ("p", "s"):
            Eg, dF, _ = sp[k]
            Er = aP.residual(Eg, x)
            tot += np.trapezoid(dF * np.where(Er > 0.1, niel(Er, NIEL_P_E, NIEL_P_SI), 0), Eg)
        Eg, dF, _ = sp["e"]
        Er = aE.residual(Eg, x)
        tot += np.trapezoid(dF * np.where(Er > 0.2, niel(Er, NIEL_E_E, NIEL_E_SI), 0), Eg)
        return tot
    for dur in ("2yr", "3yr"):
        sp = dd.spectra(dur, "0.95")
        for mm in (2.5, 5.0, 10.0):
            tn = sphere_tnid(mm / 10 * 2.70, sp)
            res[f"ccd_{dur}_{mm}mm"] = {"TNID_MeV_g": tn, "DDEF_10MeV_p_cm2": tn / 0.00962,
                                         "DDEF_50MeV_p_cm2": tn / 0.00388}
    (HERE / "ch08_ddd_solar.out.json").write_text(json.dumps(res, indent=1, default=float))
    for k, v in res.items():
        print(k, v)


if __name__ == "__main__":
    main()
