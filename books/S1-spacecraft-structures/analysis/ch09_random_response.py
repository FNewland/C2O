#!/usr/bin/env python3
"""S1 Ch. 9 -- random response of EOSAT-1 units: WE 9.1 (imager on its bracket) and
WE 9.2 (stowed wing panel on two snubbers, modal superposition), plus the Miles-error
map and the peak statistics of Section 9.1/9.4.

Inputs: NUMBERS H3 spectra (ch09_psd.py), H5 imager assumptions (f_n 300 Hz, Q 10,
E-12/E-13), H4/E-06 panel properties, tcs.yaml masses.
Writes analysis/out/ch09_random_response.json.
"""
from __future__ import annotations

import math

import numpy as np
from scipy.sparse import diags, identity, kron
from scipy.sparse.linalg import eigsh, spsolve

from ch09_psd import (G0, T2_abs, envelope, grid, grms_num, load, miles, mpe, save,
                      SPX_F, SPX_P, WM_F, WM_P)


def sdof_case(fn, Q, spec, fq, m):
    asd = spec(fq)
    a_fn = float(np.interp(fn, fq, asd))
    gm = miles(fn, Q, a_fn)
    resp = T2_abs(fq, fn, Q) * asd
    ge = grms_num(fq, resp)
    m0 = np.trapezoid(resp, fq)
    m2 = np.trapezoid(resp * fq**2, fq)
    nu0 = math.sqrt(m2 / m0)
    return {"fn_Hz": fn, "Q": Q, "asd_fn": a_fn, "grms_miles": gm, "grms_exact": ge,
            "err_miles_pct": 100 * (gm / ge - 1), "g3sigma": 3 * gm,
            "F3sigma_N": 3 * gm * G0 * m, "nu0_Hz": nu0}


def peak_stats(nu0, T):
    """Davenport expected largest peak (in sigma) and Rayleigh exceedances of 3 sigma."""
    nT = nu0 * T
    s = math.sqrt(2 * math.log(nT))
    return {"nu0T": nT, "expected_max_sigma": s + 0.5772 / s,
            "p_peak_gt_3sigma": math.exp(-4.5), "n_peaks_gt_3sigma": nT * math.exp(-4.5),
            "p_peak_gt_4sigma": math.exp(-8.0), "n_peaks_gt_4sigma": nT * math.exp(-8.0)}


# --------------------------------------------------------------------------- panel
class RitzPanel:
    """Free rectangular Kirchhoff plate on [0,a]x[0,b], Legendre-product Ritz basis of degree N,
    held at discrete points by linear springs of stiffness ks (the hold-down snubbers).
    Independent implementation of the method of Chapter 6 (WE 6.3)."""

    def __init__(self, a, b, D, nu, rho_h, N=14, nq=40):
        from numpy.polynomial import legendre as Lg
        self.Lg, self.a, self.b, self.N = Lg, a, b, N
        xq, wq = Lg.leggauss(nq)
        E = np.eye(N + 1)
        P = np.array([Lg.legval(xq, E[i]) for i in range(N + 1)])
        P1 = np.array([Lg.legval(xq, Lg.legder(E[i], 1)) for i in range(N + 1)])
        P2 = np.array([Lg.legval(xq, Lg.legder(E[i], 2)) for i in range(N + 1)])
        sx, sy, jac = 2 / a, 2 / b, a * b / 4
        I = lambda A_, B_: (A_ * wq) @ B_.T
        I00, I11, I22, I02, I20 = I(P, P), I(P1, P1), I(P2, P2), I(P, P2), I(P2, P)
        self.K0 = D * jac * (np.kron(I22, I00) * sx**4 + np.kron(I00, I22) * sy**4
                             + (np.kron(I20, I02) + np.kron(I02, I20)) * sx**2 * sy**2 * nu
                             + np.kron(I11, I11) * sx**2 * sy**2 * 2 * (1 - nu))
        self.M = rho_h * jac * np.kron(I00, I00)
        self.e0 = np.zeros((N + 1)**2)
        self.e0[0] = 1.0                       # w = 1 (rigid translation) is P0 P0

    def phi(self, x, y):
        E = np.eye(self.N + 1)
        px = np.array([self.Lg.legval(2 * x / self.a - 1, E[i]) for i in range(self.N + 1)])
        py = np.array([self.Lg.legval(2 * y / self.b - 1, E[j]) for j in range(self.N + 1)])
        return np.kron(px, py)

    def modes(self, pts, ks):
        from scipy.linalg import eigh
        Ph = np.array([self.phi(x, y) for x, y in pts])
        K = self.K0 + ks * Ph.T @ Ph
        lam, V = eigh(K, self.M)               # mass-normalised: V^T M V = I
        return np.sqrt(np.clip(lam, 0, None)), V, Ph, K


def grid_points(a, b, nx, ny, e):
    return [(x, y) for x in np.linspace(e, a - e, nx) for y in np.linspace(e, b - e, ny)]


def panel_case(rp, pts, ks, fq, spec, Q, nmodes=60, direct=True):
    wn, V, Ph, K = rp.modes(pts, ks)
    wn, V = wn[:nmodes], V[:, :nmodes]
    fnat = wn / (2 * np.pi)
    gam = V.T @ rp.M @ rp.e0
    meff = gam**2
    m_tot = float(rp.e0 @ rp.M @ rp.e0)
    z = 1 / (2 * Q)
    om = 2 * np.pi * fq
    Hq = -gam[None, :] / (wn[None, :]**2 - om[:, None]**2 + 2j * z * wn[None, :] * om[:, None])
    Wp = Hq @ (Ph @ V).T                       # relative deflection at the supports per unit a_b
    a_in = spec(fq) * G0**2
    F = ks * Wp
    F_rms = np.sqrt(np.trapezoid(np.abs(F)**2 * a_in[:, None], fq, axis=0))
    Fsum = F.sum(axis=1)                       # all supports together = base reaction
    pc = rp.phi(rp.a / 2, rp.b / 2) @ V
    a_c = 1 + (-om**2) * (Hq @ pc)
    acc_c = math.sqrt(np.trapezoid(np.abs(a_c)**2 * spec(fq), fq))
    kmax = int(np.argmax(F_rms))
    resp = np.abs(F[:, kmax])**2 * a_in
    nu0 = math.sqrt(np.trapezoid(resp * fq**2, fq) / np.trapezoid(resp, fq))
    out = {"n_pts": len(pts), "ks_N_per_m": ks, "f_Hz": fnat[:6].tolist(), "meff_kg": meff[:6].tolist(),
           "m_panel_kg": m_tot, "meff_cum_frac": float(meff.sum() / m_tot), "f_max_mode_Hz": float(fnat[-1]),
           "F_rms_N": F_rms.tolist(), "F_rms_max_N": float(F_rms.max()), "F_3sigma_max_N": float(3 * F_rms.max()),
           "pt_max": list(pts[kmax]), "acc_centre_grms": acc_c,
           "F_base_rms_N": math.sqrt(np.trapezoid(np.abs(Fsum)**2 * a_in, fq)), "nu0_max_pt_Hz": nu0,
           "F_hinge_side_rms_N": math.sqrt(np.trapezoid(np.abs(F[:, [i for i, p in enumerate(pts) if p[0] < rp.a / 3]].sum(axis=1))**2 * a_in, fq))}
    if direct:   # independent route: direct solution in the full Ritz space with structural damping 2 zeta
        fs = np.geomspace(20, 2000, 2001)
        Fd = []
        for f in fs:
            o = 2 * np.pi * f
            c = np.linalg.solve(K * (1 + 2j * z) - o**2 * rp.M, -rp.M @ rp.e0)
            Fd.append(abs(ks * (Ph[kmax] @ c))**2)
        out["F_rms_max_direct_N"] = math.sqrt(np.trapezoid(np.array(Fd) * spec(fs) * G0**2, fs))
    return out


def main():
    fq = grid()
    tcs = {n["name"]: n for n in load("subsystems/tcs.yaml")["network"]["nodes"]}
    m_img = float(tcs["payload"]["mass_kg"])
    res = {"inputs": {"m_imager_kg": m_img, "m_imager_E14_kg": 1.26}}

    # ---- WE 9.1 baseline and sensitivity
    base = sdof_case(300.0, 10.0, envelope, fq, m_img)
    res["we91"] = base
    res["we91_E14_force_N"] = 3 * base["grms_miles"] * G0 * 1.26
    res["we91_mpe_only"] = sdof_case(300.0, 10.0, mpe, fq, m_img)
    sens = []
    for fn in (150.0, 300.0, 600.0):
        for Q in (10.0, 25.0):
            sens.append(sdof_case(fn, Q, envelope, fq, m_img))
    res["we91_sensitivity"] = sens
    res["we91_bracket_allocation"] = sdof_case(384.7, 10.0, envelope, fq, m_img)   # Ch. 6/8 bracket allocation
    res["we91_peaks_60s"] = peak_stats(base["nu0_Hz"], 60.0)
    res["we91_peaks_60s_at_fn"] = peak_stats(300.0, 60.0)

    # ---- Miles error map (Q = 10) over the two spectra
    fns = np.geomspace(20, 2000, 400)
    err = {}
    for name, spec in (("mpe", mpe), ("envelope", envelope)):
        e = []
        for fn in fns:
            c = sdof_case(fn, 10.0, spec, fq, 1.0)
            e.append(c["err_miles_pct"])
        e = np.array(e)
        bad = fns[np.abs(e) > 10.0]
        err[name] = {"fn": fns.tolist(), "err_pct": e.tolist(),
                     "fn_err_gt10": bad.tolist()}
        # bands where |err| > 10 % inside 25-1900 Hz
        segs = []
        flag = np.abs(e) > 10.0
        start = None
        for k, fl in enumerate(flag):
            if fl and start is None:
                start = fns[k]
            if (not fl or k == len(flag) - 1) and start is not None:
                segs.append([float(start), float(fns[k - 1] if not fl else fns[k])])
                start = None
        err[name]["bands_err_gt10"] = segs
    res["miles_error"] = err
    # worst interior errors on the MPE between 100 and 1500 Hz
    e_m = np.array(err["mpe"]["err_pct"])
    sel = (fns > 100) & (fns < 1500)
    res["miles_error_mpe_interior"] = {"max_pct": float(e_m[sel].max()), "f_at_max": float(fns[sel][e_m[sel].argmax()]),
                                        "min_pct": float(e_m[sel].min()), "f_at_min": float(fns[sel][e_m[sel].argmin()])}

    # ---- WE 9.2 stowed wing panel: free FR-4 plate on the 12-point (3 x 4) hold-down grid of
    # Chapter 6 (S1-DR-22 option 1, baseline of Chapter 8), points 10 mm in from the edges
    pa, pb, nu = 0.209, 0.342, 0.13
    D = 20e9 * 1.6e-3**3 / (12 * (1 - nu**2))
    rho_h = 0.535 / (pa * pb)
    rp = RitzPanel(pa, pb, D, nu, rho_h, N=14)
    pts = grid_points(pa, pb, 3, 4, 0.010)
    fq_p = np.geomspace(20, 2000, 6001)
    k_rigid = 1.0e8      # effectively rigid support (reproduces Chapter 6's point constraints)
    k_snub = 1.0e6       # [ASSUMPTION] realistic snubber stiffness for the sensitivity
    base = panel_case(rp, pts, k_rigid, fq_p, envelope, 10.0)
    soft = panel_case(rp, pts, k_snub, fq_p, envelope, 10.0, direct=False)
    q25 = panel_case(rp, pts, k_rigid, fq_p, envelope, 25.0, direct=False)
    mpe_ = panel_case(rp, pts, k_rigid, fq_p, mpe, 10.0, direct=False)
    rp12 = RitzPanel(pa, pb, D, nu, rho_h, N=12)
    n12 = panel_case(rp12, pts, k_rigid, fq_p, envelope, 10.0, direct=False)
    res["we92"] = {"pa": pa, "pb": pb, "D": D, "rho_h": rho_h, "pts": pts, "k_rigid": k_rigid, "k_snub": k_snub,
                   "rigid": base, "snubber_1e6": soft, "rigid_Q25": q25, "rigid_mpe": mpe_, "rigid_N12": n12,
                   "f1_ch06_reference_Hz": 127.97,
                   "f1_4corner": panel_case(rp, grid_points(pa, pb, 2, 2, 0.010), k_rigid, fq_p, envelope, 10.0, nmodes=6, direct=False)["f_Hz"][0]}
    # bounds and hand figures quoted in the text (WE 9.2 sanity check, Section 9.7)
    g_b = miles(189.5, 10.0, 0.04)
    res["we92"]["bound_whole_panel_189Hz"] = {"grms": g_b, "F_rms_N": g_b * 0.535 * G0}
    res["we92"]["avg_point_rms_N"] = base["F_base_rms_N"] / len(pts)
    res["we92"]["F_base_3sigma_N"] = 3 * base["F_base_rms_N"]
    res["plateau_rule"] = {"coef": math.sqrt(math.pi / 2 * 0.04 * 10),
                           "g100": miles(100, 10, 0.04), "g200": miles(200, 10, 0.04), "g400": miles(400, 10, 0.04)}
    res["ratio_env_over_mpe_300"] = base_ratio = res["we91"]["grms_miles"] / res["we91_mpe_only"]["grms_miles"]
    save("ch09_random_response", res)
    return res


if __name__ == "__main__":
    r = main()
    b = r["we91"]
    print(f"WE9.1 Miles {b['grms_miles']:.2f} exact {b['grms_exact']:.2f} 3s {b['g3sigma']:.1f} g F {b['F3sigma_N']:.0f} N nu0 {b['nu0_Hz']:.0f}")
    print("E14 force", round(r["we91_E14_force_N"]), "MPE only", round(r["we91_mpe_only"]["grms_miles"], 2))
    for s in r["we91_sensitivity"]:
        print(f"  fn {s['fn_Hz']:.0f} Q {s['Q']:.0f}: asd {s['asd_fn']:.4f} miles {s['grms_miles']:.2f} exact {s['grms_exact']:.2f} err {s['err_miles_pct']:.2f}% 3s {s['g3sigma']:.1f} F {s['F3sigma_N']:.0f}")
    print("peaks", r["we91_peaks_60s"], r["we91_peaks_60s_at_fn"])
    for k in ("mpe", "envelope"):
        print(k, "bands |err|>10%:", r["miles_error"][k]["bands_err_gt10"])
    print("mpe interior", r["miles_error_mpe_interior"])
    p = r["we92"]
    for k in ("rigid", "snubber_1e6", "rigid_Q25", "rigid_mpe", "rigid_N12"):
        q = p[k]
        print(k, [round(x, 2) for x in q["f_Hz"][:4]], "meff", [round(x, 4) for x in q["meff_kg"][:4]], "cum", round(q["meff_cum_frac"], 3),
              "Fmax", round(q["F_rms_max_N"], 2), "3s", round(q["F_3sigma_max_N"], 1), "pt", q["pt_max"], "acc", round(q["acc_centre_grms"], 2),
              "Fb", round(q["F_base_rms_N"], 1), "Fh", round(q["F_hinge_side_rms_N"], 1), "nu0", round(q["nu0_max_pt_Hz"]), "direct", q.get("F_rms_max_direct_N"))
    print("4corner", p["f1_4corner"])
