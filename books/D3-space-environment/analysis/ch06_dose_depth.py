#!/usr/bin/env python3
"""D3 Chapter 6 -- dose-depth curves for EOSAT-1 (solid sphere, semi-infinite
slab, finite slab) from the Chapter 6 spectra (analysis/data/ch06_spectra.json).

Method (open re-implementation of the SHIELDOSE idea, simplified and stated):
  * protons: straight-ahead continuous-slowing-down transport with NIST PSTAR
    ranges in Al; dose in Si from the residual-energy stopping power; nuclear
    attenuation neglected (conservative by a few per cent at the depths used);
  * electrons: straight-ahead CSDA transport with NIST ESTAR ranges in Al (this
    overstates electron penetration because it ignores multiple scattering,
    so the primary-electron dose is conservative); bremsstrahlung estimated from
    the ESTAR radiation yield: energy radiated in the shield E*Y(E) - E'*Y(E'),
    half directed inward, converted to dose in Si with the NIST mass
    energy-absorption coefficient at 0.3 MeV, photon attenuation neglected
    (upper bound);
  * geometry factors: solid sphere D_sph(x); semi-infinite slab
    D_slab(x) = 1/2 int_0^1 D_sph(x/mu) dmu; finite slab (two opposing thin
    sides) = 2 D_slab(x).
Fluences: AP-8 MIN, AE-8 MAX (3-year design life and 2-year active phase);
solar protons ESP at 90 % and 95 % confidence for the years of high activity,
times the orbit-averaged Stormer transmission.
"""
from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("ch05", HERE / "ch05_range_energy.py")
ch05 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ch05)

RHO_AL = 2.70
MEV_G_TO_RAD = 1.602176634e-8    # rad per (MeV/g)


def mu_en_si(E=0.3):
    txt = (HERE / "data" / "nist" / "xray_z14.html").read_text(errors="replace")
    nums = re.findall(r"\d\.\d+E[-+]\d\d", re.sub(r"<[^>]*>", " ", txt))
    a = np.array([float(x) for x in nums])
    a = a[: (len(a) // 3) * 3].reshape(-1, 3)
    a = a[a[:, 0] >= 0.01]
    return float(np.exp(np.interp(np.log(E), np.log(a[:, 0]), np.log(a[:, 2]))))


def differential(E, F, Emax):
    """Differential spectrum on a fine log grid from integral values F(>E)."""
    m = F > 0
    Eg = np.logspace(np.log10(E[m][0]), np.log10(min(Emax, E[m][-1])), 600)
    lF = np.interp(np.log(Eg), np.log(E[m]), np.log(F[m]))
    Fg = np.exp(lF)
    dF = -np.gradient(Fg, Eg)
    return Eg, np.clip(dF, 0, None), Fg


def spectra(dur="3yr", cl="0.95"):
    d = json.loads((HERE / "data" / "ch06_spectra.json").read_text())
    EP, EE = np.array(d["EP"]), np.array(d["EE"])
    p = differential(EP, np.array(d[f"flu_p_{dur}"]), 400)
    e = differential(EE, np.array(d[f"flu_e_{dur}"]), 7)
    Es = np.array(d["Esep"])
    Fs = np.array(d["esp"][cl][dur]) * np.array(d["sep_trans"])
    s = differential(Es, Fs, 300)
    return {"p": p, "e": e, "s": s, "d": d}


def sphere_dose_components(x_list, sp):
    pAl, pSi = ch05.table("pstar", "Al"), ch05.table("pstar", "Si")
    eAl, eSi = ch05.table("estar", "Al"), ch05.table("estar", "Si")
    muen = mu_en_si(0.3)
    out = {"p": [], "e": [], "s": [], "brem": []}
    for x in x_list:
        for key in ("p", "s"):
            Eg, dF, _ = sp[key]
            Er = pAl.residual(Eg, x)
            m = Er > 0
            out[key].append(np.trapezoid(dF[m] * pSi.stopping(Er[m]), Eg[m]) * MEV_G_TO_RAD)
        Eg, dF, _ = sp["e"]
        Er = eAl.residual(Eg, x)
        m = Er > 0
        out["e"].append(np.trapezoid(dF[m] * eSi.stopping(Er[m]), Eg[m]) * MEV_G_TO_RAD)
        Y = np.interp(np.log(Eg), eAl.lE, eAl.Y)
        Yr = np.where(m, np.interp(np.log(np.where(m, Er, 1)), eAl.lE, eAl.Y), 0)
        rad = Eg * Y - np.where(m, Er, 0) * Yr      # MeV radiated per electron in the shield
        psi = 0.5 * np.trapezoid(dF * rad, Eg)        # MeV/cm^2 inward energy fluence
        out["brem"].append(psi * muen * MEV_G_TO_RAD)
    return {k: np.array(v) for k, v in out.items()}


def total(c):
    return c["p"] + c["e"] + c["s"] + c["brem"]


def slab_from_sphere(xg, Dsph, x, n=400):
    mu = (np.arange(n) + 0.5) / n
    path = x / mu
    Dp = np.exp(np.interp(np.log(path), np.log(xg), np.log(np.maximum(Dsph, 1e-30)),
                          right=np.log(max(Dsph[-1], 1e-30))))
    return 0.5 * np.mean(Dp)


def main():
    mm = np.array([0.1, 0.2, 0.3, 0.5, 0.75, 1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10, 12, 15, 20])
    xg_mm = np.logspace(np.log10(0.05), np.log10(200), 160)
    res = {"mm": mm.tolist(), "muen_si_0.3MeV": mu_en_si(0.3)}
    for dur in ("3yr", "2yr"):
        for cl in ("0.95", "0.9"):
            sp = spectra(dur, cl)
            c = sphere_dose_components(mm / 10 * RHO_AL, sp)
            cg = sphere_dose_components(xg_mm / 10 * RHO_AL, sp)
            Dg = total(cg)
            slab = [slab_from_sphere(xg_mm / 10 * RHO_AL, Dg, m / 10 * RHO_AL) for m in mm]
            res[f"{dur}_{cl}"] = {k: v.tolist() for k, v in c.items()}
            res[f"{dur}_{cl}"]["total"] = total(c).tolist()
            res[f"{dur}_{cl}"]["slab_semi"] = slab
            res[f"{dur}_{cl}"]["slab_finite"] = [2 * s for s in slab]
            res[f"{dur}_{cl}"]["grid_mm"] = xg_mm.tolist()
            res[f"{dur}_{cl}"]["grid_total"] = Dg.tolist()
    # Headline: 3 yr, 95 %, at 2.5 mm
    r = res["3yr_0.95"]
    i = mm.tolist().index(2.5)
    h = {k: r[k][i] for k in ("p", "e", "s", "brem", "total", "slab_semi", "slab_finite")}
    res["head_2.5mm_3yr_95"] = h
    # shares at 1 and 5 mm
    for x in (1.0, 5.0):
        j = mm.tolist().index(x)
        tot = r["total"][j]
        res[f"shares_{x}mm"] = {k: r[k][j] / tot for k in ("p", "e", "s", "brem")}
    # sanity: limiting case x -> 0.1 mm dose dominated by electrons
    # second route for the proton term at 2.5 mm: integral fluence above threshold x mean LET
    sp = spectra("3yr", "0.95")
    Eg, dF, Fg = sp["p"]
    pAl, pSi = ch05.table("pstar", "Al"), ch05.table("pstar", "Si")
    Er = pAl.residual(Eg, 0.675)
    m = Er > 0
    N = np.trapezoid(dF[m], Eg[m])
    Smean = np.trapezoid(dF[m] * pSi.stopping(Er[m]), Eg[m]) / N
    res["check_proton_2.5"] = {"N_penetrating": N, "S_mean": Smean,
                               "dose_rad": N * Smean * MEV_G_TO_RAD,
                               "rough_N_x_S50": N * float(pSi.stopping(50.0)) * MEV_G_TO_RAD}
    # 2 yr vs 3 yr ratio
    res["ratio_2yr_3yr_2.5mm"] = res["2yr_0.95"]["total"][i] / r["total"][i]
    res["ratio_cl90_cl95_2.5mm"] = res["3yr_0.9"]["total"][i] / r["total"][i]
    (HERE / "ch06_dose_depth.out.json").write_text(json.dumps(res, indent=1))
    print("muen", res["muen_si_0.3MeV"])
    print("mm   p      e      sep    brem   total(rad, 3yr 95%)  slab_semi")
    for j, x in enumerate(mm):
        print(f"{x:5.2f} {r['p'][j]:9.1f} {r['e'][j]:9.1f} {r['s'][j]:8.1f} {r['brem'][j]:7.1f} {r['total'][j]:10.1f} {r['slab_semi'][j]:10.1f}")
    print("head", h)
    print({k: res[k] for k in res if k.startswith("shares") or k.startswith("check") or k.startswith("ratio")})


if __name__ == "__main__":
    main()
