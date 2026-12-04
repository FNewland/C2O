#!/usr/bin/env python3
"""S1 Ch. 14 WE 14.1-14.2 -- synthetic test-analysis correlation and model updating for EOSAT-1.

The 'analysis model' is a planar lateral (body Y) stick model of the stowed spacecraft:
Euler-Bernoulli beam elements along body Z (length 0.366 m, geometry.yaml) carrying the
E-10 unit masses, end springs for the rail/clamp contact (translational k_r, rotational
k_t), the imager on its bracket (SDOF, E-13 target 300 Hz on a rigid base) and the two stowed
wings as SDOFs on their hold-downs.  The 'test' is the SAME model with perturbed joint
stiffnesses and 2 % measurement noise on the mode shapes and 0.3 % scatter on the frequencies -- synthetic data, stated as such.
Metrics: ECSS-E-ST-32-11C Table 5-3 (fundamental: MAC > 0.9, df < 3 %; modes > 10 % effective
mass: MAC > 0.85, df < 5 %; others MAC > 0.8, df < 10 %; cross-orthogonality > 0.9 diagonal,
< 0.1 off-diagonal).  Update: least squares on log stiffness scale factors (scipy).
Writes analysis/out/ch14_correlation.json.
"""
from __future__ import annotations
import json, math
from pathlib import Path
import numpy as np
from scipy.linalg import eigh
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"

import ch05_common as C5
L = C5.L_BUS
NEL = 6                                         # 1U nodes, as Ch. 8 WE 8.1
_c5 = json.loads((OUT / "ch05_beams.json").read_text())
_c8 = json.loads((OUT / "ch08_dynamics.json").read_text())
# Analysis model: Ch. 8 WE 8.1 X-axis model (Timoshenko box beam of Ch. 5, wing, imager and
# propulsion-module oscillators) with the rail-end fixity replaced by springs whose nominal values
# are the analyst's estimate of the rail/clamp contact [ASSUMPTION]; k -> infinity recovers Ch. 8.
PAR = {
    "EI": _c5["box_x"]["EI"], "GA": _c5["box_x"]["GA"],
    "k_r": 5.0e7,         # N/m per rail end, translational contact (analysis estimate)
    "k_t": 2.0e4,         # N m/rad per rail end, rotational restraint (analysis estimate)
    "f_imager": _c8["WE8.1"]["f_imager"], "f_wing": _c8["WE8.1"]["f_wing"], "f_prop": _c8["WE8.1"]["f_prop"],
}
OSC = [("wing_+X", C5.M_WING, "f_wing", 0.0, "k_wing"), ("wing_-X", C5.M_WING, "f_wing", 0.0, "k_wing"),
       ("imager", C5.M_IMAGER, "f_imager", -0.095, "k_imager"),
       ("prop_module", 1.15 + C5.M_PROP, "f_prop", +0.052, "k_prop")]
BEAM = [row for row in C5.LAYOUT if row[0] not in ("imager", "prop_module_wet", "wings")]
TRUE_SCALE = {"k_r": 0.45, "k_t": 0.40, "k_imager": 0.80, "k_wing": 1.10}   # the 'as-built' spacecraft
NOISE = 0.02
FNOISE = 0.003
SEED = 12


def timo_k(EI, GA, Le):
    phi = 12 * EI / (GA * Le ** 2)
    c = EI / ((1 + phi) * Le ** 3)
    return c * np.array([[12, 6 * Le, -12, 6 * Le], [6 * Le, (4 + phi) * Le ** 2, -6 * Le, (2 - phi) * Le ** 2],
                         [-12, -6 * Le, 12, -6 * Le], [6 * Le, (2 - phi) * Le ** 2, -6 * Le, (4 + phi) * Le ** 2]])


def build(scale=None, fixed=False):
    s = {"k_r": 1.0, "k_t": 1.0, "k_imager": 1.0, "k_wing": 1.0, "k_prop": 1.0}
    if scale:
        s.update(scale)
    nn = NEL + 1; nb = 2 * nn; no = len(OSC); nd = nb + no
    Le = L / NEL
    zn = np.linspace(-L / 2, L / 2, nn)
    K = np.zeros((nd, nd)); Mv = np.zeros(nd)
    for e in range(NEL):
        idx = [2 * e, 2 * e + 1, 2 * e + 2, 2 * e + 3]
        K[np.ix_(idx, idx)] += timo_k(PAR["EI"], PAR["GA"], Le)
    m_node = np.zeros(nn)
    for _, mass, z, kind in BEAM:
        if kind == "dist":
            m_node += mass / NEL * np.r_[0.5, np.ones(NEL - 1), 0.5]
        else:
            q = (z + L / 2) / Le; i = min(int(math.floor(q)), NEL - 1); fr = q - i
            m_node[i] += mass * (1 - fr); m_node[i + 1] += mass * fr
    Mv[0:nb:2] = m_node
    for j, (name, mass, fkey, z_att, skey) in enumerate(OSC):
        k_loc = mass * (2 * math.pi * PAR[fkey]) ** 2 * s[skey]
        q = (z_att + L / 2) / Le; i = min(int(math.floor(q)), NEL - 1); fr = q - i
        t = np.zeros(nd); t[2 * i] = 1 - fr; t[2 * i + 2] = fr; t[nb + j] = -1.0
        K += k_loc * np.outer(t, t); Mv[nb + j] = mass
    big = 1e14 if fixed else 1.0
    for end in (0, nn - 1):
        K[2 * end, 2 * end] += (PAR["k_r"] * s["k_r"]) if not fixed else big
        K[2 * end + 1, 2 * end + 1] += (PAR["k_t"] * s["k_t"]) if not fixed else big
    M = np.diag(Mv)
    meas = [2 * i for i in range(1, nn - 1)] + list(range(nb, nd))      # 5 beam stations + 4 units
    rig = np.zeros(nd); rig[0:nb:2] = 1.0; rig[nb:] = 1.0
    return K, M, meas, rig, zn


def condense(K, M):
    """Guyan-condense the massless rotations (exact for lumped translational mass)."""
    m = np.diag(M)
    t = [i for i in range(len(m)) if m[i] > 0]; r_ = [i for i in range(len(m)) if m[i] == 0]
    T = np.zeros((len(m), len(t))); T[t, range(len(t))] = 1.0
    T[np.ix_(r_, range(len(t)))] = -np.linalg.solve(K[np.ix_(r_, r_)], K[np.ix_(r_, t)])
    return T


def modes(K, M, n=6):
    T = condense(K, M)
    w2, q = eigh(T.T @ K @ T, T.T @ M @ T)
    phi = T @ q
    f = np.sqrt(np.abs(w2[:n])) / (2 * math.pi)
    return f, phi[:, :n]


def eff_mass(phi, M, rig):
    out = []
    for i in range(phi.shape[1]):
        p = phi[:, i]; L_ = p @ M @ rig; mg = p @ M @ p
        out.append(L_**2 / mg)
    return np.array(out)


def mac(A, B):
    num = np.abs(A.T @ B) ** 2
    den = np.outer(np.sum(A * A, 0), np.sum(B * B, 0))
    return num / den


def guyan(K, M, keep):
    nd = K.shape[0]
    drop = [i for i in range(nd) if i not in keep]
    Kss = K[np.ix_(drop, drop)]; Ksm = K[np.ix_(drop, keep)]
    T = np.zeros((nd, len(keep)))
    T[keep, range(len(keep))] = 1.0
    T[np.ix_(drop, range(len(keep)))] = -np.linalg.solve(Kss, Ksm)
    return T.T @ K @ T, T.T @ M @ T


def main():
    nm = 5
    Kf_, Mf_, *_ = build(fixed=True)
    f_fixed, _ = modes(Kf_, Mf_, nm)
    f_ch8 = [m["f"] for m in _c8["WE8.1"]["models"]["x"]["modes"][:nm]]
    K, M, meas, rig, zn = build()
    fa, pa = modes(K, M, nm)
    me_a = eff_mass(pa, M, rig)
    Mtot = rig @ M @ rig
    Kt, Mt, _, _, _ = build(TRUE_SCALE)
    ft, pt = modes(Kt, Mt, nm)
    rng = np.random.default_rng(SEED)
    ft = ft * (1 + FNOISE * rng.standard_normal(nm))      # frequency measurement scatter
    pt_meas = pt[meas, :].copy()
    pt_meas += NOISE * rng.standard_normal(pt_meas.shape) * np.max(np.abs(pt_meas), 0)
    pa_meas = pa[meas, :]
    MAC0 = mac(pa_meas, pt_meas)
    _, Mr = guyan(K, M, meas)
    # mass-normalise test shapes with the reduced analysis mass matrix
    def mnorm(P, Mr_):
        return P / np.sqrt(np.einsum("ij,jk,ki->i", P.T, Mr_, P))
    Pt_n, Pa_n = mnorm(pt_meas, Mr), mnorm(pa_meas, Mr)
    XOR0 = Pt_n.T @ Mr @ Pa_n
    df0 = 100 * (fa - ft) / ft

    keys = list(TRUE_SCALE)
    def resid(x):
        sc = dict(zip(keys, np.exp(x)))
        Ku, Mu, *_ = build(sc)
        fu, _ = modes(Ku, Mu, nm)
        return (fu - ft) / ft
    sol = least_squares(resid, np.zeros(len(keys)), xtol=1e-12, ftol=1e-12)
    sc_up = dict(zip(keys, np.exp(sol.x)))
    Ku, Mu, *_ = build(sc_up)
    fu, pu = modes(Ku, Mu, nm)
    me_u = eff_mass(pu, Mu, rig)
    MAC1 = mac(pu[meas, :], pt_meas)
    _, Mr_u = guyan(Ku, Mu, meas)
    XOR1 = mnorm(pt_meas, Mr_u).T @ Mr_u @ mnorm(pu[meas, :], Mr_u)
    df1 = 100 * (fu - ft) / ft
    # sensitivity (Jacobian at the start) to show which parameters the frequencies see
    J0 = least_squares(resid, np.zeros(len(keys)), max_nfev=1).jac
    def crit(i, me_frac):
        if i == 0:
            return 0.9, 3.0
        return (0.85, 5.0) if me_frac > 0.10 else (0.8, 10.0)
    table = []
    for i in range(nm):
        c_mac, c_df = crit(i, me_a[i] / Mtot)
        table.append({"mode": i + 1, "f_test": ft[i], "f_ana": fa[i], "df_pct": df0[i], "MAC": MAC0[i, i],
                      "meff_frac": me_a[i] / Mtot, "crit_MAC": c_mac, "crit_df": c_df,
                      "pass": bool(MAC0[i, i] > c_mac and abs(df0[i]) < c_df),
                      "f_upd": fu[i], "df_upd_pct": df1[i], "MAC_upd": MAC1[i, i],
                      "pass_upd": bool(MAC1[i, i] > c_mac and abs(df1[i]) < c_df)})
    return {"f_fixed_limit": f_fixed.tolist(), "f_ch8_x": f_ch8, "params": PAR, "true_scale": TRUE_SCALE, "noise": NOISE, "fnoise": FNOISE, "rms_resid_pct": float(100 * np.sqrt(np.mean(np.array(sol.fun) ** 2))), "M_total_kg": Mtot,
            "f_analysis": fa.tolist(), "f_test": ft.tolist(), "f_updated": fu.tolist(),
            "meff_frac_analysis": (me_a / Mtot).tolist(), "meff_sum_frac_5": float(np.sum(me_a) / Mtot),
            "meff_frac_updated": (me_u / Mtot).tolist(),
            "MAC_before": MAC0.tolist(), "MAC_after": MAC1.tolist(),
            "XOR_before": XOR0.tolist(), "XOR_after": XOR1.tolist(),
            "update_scale": sc_up, "jacobian": J0.tolist(), "table": table,
            "max_offdiag_XOR_before": float(np.max(np.abs(XOR0 - np.diag(np.diag(XOR0))))),
            "max_offdiag_XOR_after": float(np.max(np.abs(XOR1 - np.diag(np.diag(XOR1))))),
            "meas_dofs": len(meas)}


if __name__ == "__main__":
    r = main()
    OUT.mkdir(exist_ok=True)
    (OUT / "ch14_correlation.json").write_text(json.dumps(r, indent=2, default=float))
    print("fixed", np.round(r["f_fixed_limit"], 2), "ch8", np.round(r["f_ch8_x"], 2))
    print("f_analysis", np.round(r["f_analysis"], 1)); print("f_test", np.round(r["f_test"], 1))
    print("f_upd", np.round(r["f_updated"], 2)); print("meff", np.round(r["meff_frac_analysis"], 3), r["meff_sum_frac_5"])
    for t in r["table"]:
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in t.items()})
    print("scale", r["update_scale"]); print("XOR offdiag", r["max_offdiag_XOR_before"], r["max_offdiag_XOR_after"])
