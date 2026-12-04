#!/usr/bin/env python3
"""S4 Chapter 7 (Attitude from vector observations): every computed number.

  Algorithms: TRIAD (smo_common.attitude.triad and an in-file version),
  Davenport q-method, QUEST (Newton on the characteristic equation), SVD.
  WE7.1  TRIAD and q-method in COARSE_SUN over one EOSAT-1 orbit
  WE7.2  sun-field separation and the simulator's TRIAD gate over a day
  WE7.3  dual star-tracker fusion: analytic covariance and Monte Carlo
  Checks: noise-free agreement of all four solvers; TRIAD covariance formula
  against Monte Carlo; quaternion averaging (MARKLEY-2007) against fusion.
Run: python3 ch07_vector_methods.py [--json out.json]   (about 30 s)
"""
from __future__ import annotations

import argparse
import json
import math

import numpy as np

import ch05_env as E
from smo_common import attitude as att

DEG, ARCSEC = E.DEG, E.ARCSEC
rng = np.random.default_rng(707)
OUT: dict = {}


def rec(key, val, fmt="{:.4g}", unit=""):
    OUT[key] = val
    s = fmt.format(val) if not isinstance(val, str) else val
    print(f"  {key:<46s} {s} {unit}")


def head(t):
    print("\n" + "=" * 72 + "\n" + t + "\n" + "=" * 72)


# ───────────────────────────────────────────────────────── solvers
def unit(v):
    return v / np.linalg.norm(v)


def triad(b1, b2, r1, r2):
    """ECI->body DCM; b1/r1 is the primary (trusted) pair."""
    return att.triad(np.asarray(b1, float), np.asarray(b2, float),
                     np.asarray(r1, float), np.asarray(r2, float))


def profile(bs, rs, ws):
    return sum(w * np.outer(b, r) for b, r, w in zip(bs, rs, ws))


def davenport_K(B):
    S = B + B.T
    z = np.array([B[1, 2] - B[2, 1], B[2, 0] - B[0, 2], B[0, 1] - B[1, 0]])
    s = np.trace(B)
    K = np.zeros((4, 4))
    K[:3, :3] = S - s * np.eye(3)
    K[:3, 3] = z
    K[3, :3] = z
    K[3, 3] = s
    return K


def qmethod(bs, rs, ws):
    K = davenport_K(profile(bs, rs, ws))
    val, vec = np.linalg.eigh(K)
    q = vec[:, -1]
    return att.quat_to_dcm(q if q[3] >= 0 else -q), val[-1]


def quest(bs, rs, ws):
    B = profile(bs, rs, ws)
    S = B + B.T
    z = np.array([B[1, 2] - B[2, 1], B[2, 0] - B[0, 2], B[0, 1] - B[1, 0]])
    s = np.trace(B)
    lam = float(sum(ws))
    kappa = np.trace(np.linalg.det(S) * np.linalg.inv(S).T) if abs(np.linalg.det(S)) > 1e-14 else \
        0.5 * (np.trace(S) ** 2 - np.trace(S @ S))
    delta = np.linalg.det(S)
    a = s * s - kappa
    b = s * s + z @ z
    c = delta + z @ S @ z
    d = z @ S @ S @ z

    def f(l):
        return (l * l - a) * (l * l - b) - c * l + c * s - d

    for _ in range(20):                       # Newton from lambda0 = sum of weights
        h = 1e-7
        lam -= f(lam) / ((f(lam + h) - f(lam - h)) / (2 * h))
    alpha = lam * lam - s * s + kappa
    beta = lam - s
    gamma = (lam + s) * alpha - delta
    x = (alpha * np.eye(3) + beta * S + S @ S) @ z
    q = np.concatenate([x, [gamma]])
    q = q / np.linalg.norm(q)
    return att.quat_to_dcm(q if q[3] >= 0 else -q), lam


def svd_method(bs, rs, ws):
    B = profile(bs, rs, ws)
    U, _, Vt = np.linalg.svd(B)
    d = np.linalg.det(U) * np.linalg.det(Vt)
    return U @ np.diag([1, 1, d]) @ Vt


def ang_err(Ca, Cb):
    return att.quat_angle_deg(att.dcm_to_quat(Ca), att.dcm_to_quat(Cb))


def rand_dcm():
    q = rng.normal(size=4)
    return att.quat_to_dcm(q / np.linalg.norm(q))


# ───────────────────────────────────────────────────────── noise-free check
head("Noise-free agreement")
Ct = rand_dcm()
rs = [unit(rng.normal(size=3)) for _ in range(3)]
bs = [Ct @ r for r in rs]
ws = [0.5, 0.3, 0.2]
res = {"TRIAD": triad(bs[0], bs[1], rs[0], rs[1]), "q-method": qmethod(bs, rs, ws)[0],
       "QUEST": quest(bs, rs, ws)[0], "SVD": svd_method(bs, rs, ws)}
for k, Cs in res.items():
    rec(f"noisefree_{k}_frob", float(np.linalg.norm(Cs - Ct)), "{:.1e}", "(Frobenius norm of C - C_true)")
# worked hand example (Problem 2): body = 90 deg about z
Cz = att.quat_to_dcm(np.array([0, 0, math.sin(math.pi / 4), math.cos(math.pi / 4)]))
r3 = [np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0])]
b3 = [Cz @ r for r in r3]
Cq, lmax = qmethod(b3, r3, [1 / 3] * 3)
qh = att.dcm_to_quat(Cq)
rec("P2_q_xyzw", "[" + ", ".join(f"{x:.4f}" for x in qh) + "]")
rec("P2_lambda_max", lmax, "{:.4f}", "(= sum of weights for noise-free data)")
rec("P2_B_trace", np.trace(profile(b3, r3, [1 / 3] * 3)), "{:.4f}", "")

# ───────────────────────────────────────────────────────── TRIAD covariance
head("TRIAD covariance: formula against Monte Carlo")


def triad_cov(s1, s2, th):
    """Covariance of the TRIAD error in the frame e1 = b1, e2 in the b1-b2 plane."""
    c, s = math.cos(th), math.sin(th)
    P = np.diag([(s2 ** 2 + s1 ** 2 * c * c) / (s * s), s1 ** 2, s1 ** 2])
    P[0, 1] = P[1, 0] = 0.0
    # rotation about e2 leaves b2 in the plane; about e3 moves it out-of-plane by -cos
    P[0, 2] = P[2, 0] = s1 ** 2 * c / s
    return P


def mc_triad(s1, s2, th, n=20000):
    r1 = np.array([1.0, 0, 0]); r2 = np.array([math.cos(th), math.sin(th), 0])
    errs = []
    for _ in range(n):
        def pert(v, sg):
            e = rng.normal(0, sg, 3); e -= (e @ v) * v
            return unit(v + e)
        Cm = triad(pert(r1, s1), pert(r2, s2), r1, r2)
        # small-angle error vector of Cm (true attitude identity)
        Em = Cm - np.eye(3)
        errs.append(np.array([Em[1, 2], Em[2, 0], Em[0, 1]]))
    return np.cov(np.array(errs).T)


s1, s2 = 2.0 * DEG, 2.0 * DEG
for thd in (90.0, 30.0, 10.0):
    Pa = triad_cov(s1, s2, thd * DEG)
    Pm = mc_triad(s1, s2, thd * DEG)
    rec(f"triad_rss_analytic_{int(thd)}deg", math.degrees(math.sqrt(np.trace(Pa))), "{:.2f}", "deg (1-sigma RSS)")
    rec(f"triad_rss_mc_{int(thd)}deg", math.degrees(math.sqrt(np.trace(Pm))), "{:.2f}", "deg")
    rec(f"triad_roll_about_b1_analytic_{int(thd)}", math.degrees(math.sqrt(Pa[0, 0])), "{:.2f}", "deg")
    rec(f"triad_roll_about_b1_mc_{int(thd)}", math.degrees(math.sqrt(Pm[0, 0])), "{:.2f}", "deg")
ths = np.linspace(5, 175, 69)
OUT["triad_th"] = ths.tolist()
OUT["triad_rss_an"] = [math.degrees(math.sqrt(np.trace(triad_cov(s1, s2, t * DEG)))) for t in ths]
OUT["triad_rss_mc_th"] = [10, 20, 30, 45, 60, 90, 120, 150, 170]
OUT["triad_rss_mc"] = [math.degrees(math.sqrt(np.trace(mc_triad(s1, s2, t * DEG, 4000))))
                       for t in OUT["triad_rss_mc_th"]]
# swapped order with unequal accuracy (Problem 1): mag 0.1 deg, sun 2 deg, 60 deg apart
s_mag, s_sun = 0.1 * DEG, 2.0 * DEG
for lbl, (a, b) in (("mag_first", (s_mag, s_sun)), ("sun_first", (s_sun, s_mag))):
    Pa = triad_cov(a, b, 60 * DEG)
    rec(f"P1_triad_{lbl}_rss_deg", math.degrees(math.sqrt(np.trace(Pa))), "{:.2f}", "deg")
# q-method covariance for two vectors: P = (sum w_i (I - b_i b_i^T))^-1 with w = 1/sigma^2
def qm_cov(sig, bvecs):
    F = sum((1 / s ** 2) * (np.eye(3) - np.outer(b, b)) for s, b in zip(sig, bvecs))
    return np.linalg.inv(F)
b1 = np.array([1.0, 0, 0]); b2 = np.array([math.cos(60 * DEG), math.sin(60 * DEG), 0])
rec("P1_qmethod_rss_deg", math.degrees(math.sqrt(np.trace(qm_cov([s_mag, s_sun], [b1, b2])))), "{:.2f}", "deg")
rec("P4_triad_30deg_equal2deg_rss", math.degrees(math.sqrt(np.trace(triad_cov(s1, s2, 30 * DEG)))), "{:.2f}", "deg")
rec("P4_qmethod_30deg_equal2deg_rss", math.degrees(math.sqrt(np.trace(qm_cov([s1, s2], [b1, np.array([math.cos(30 * DEG), math.sin(30 * DEG), 0])])))), "{:.2f}", "deg")

# ───────────────────────────────────────────────────────── WE7.1 / WE7.2
head("WE7.1 / WE7.2 COARSE_SUN coarse determination over an orbit and a day")
sig_h = 0.02                       # CSS head noise (aocs_basic._tick_css)
sig_mag = 50.0e-9                  # T (AOCSState.mag_noise)
normals = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float)


def css(sb):
    hds = np.maximum(0.0, np.maximum(0.0, normals @ sb) + rng.normal(0, sig_h, 6))
    v = np.array([hds[0] - hds[1], hds[2] - hds[3], hds[4] - hds[5]])
    return unit(v)


def coarse_run(t0, dur, step, attitude="sun"):
    rows = []
    for t in np.arange(t0, t0 + dur, step):
        e = E.env(t)
        sh, B = e["sun"], e["B"]
        Bh = unit(B)
        geom = np.linalg.norm(np.cross(sh, Bh))
        sep = math.degrees(math.acos(np.clip(sh @ Bh, -1, 1)))
        row = {"t": t, "ecl": e["eclipse"], "geom": geom, "sep": sep}
        if not e["eclipse"]:
            Ct = E.sun_dcm(sh, e["r"]) if attitude == "sun" else E.nadir_dcm(e["r"], e["v"])
            sm = css(Ct @ sh)
            bm = Ct @ B + rng.normal(0, sig_mag, 3)
            Ctr = triad(bm, sm, B, sh)                    # simulator order: field first
            Ctr2 = triad(sm, bm, sh, B)                   # sun first
            sig_b = sig_mag / np.linalg.norm(B)
            Cq, _ = qmethod([unit(bm), sm], [Bh, sh], [1 / sig_b ** 2, 1 / (2 * DEG) ** 2])
            wts = [1 / sig_b ** 2, 1 / (2 * DEG) ** 2]
            lam0 = sum(wts)
            _, lmx = qmethod([unit(bm), sm], [Bh, sh], wts)
            row.update({"triad": ang_err(Ctr, Ct), "triad_sunfirst": ang_err(Ctr2, Ct),
                        "qm": ang_err(Cq, Ct), "loss2": 2 * (lam0 - lmx)})
        rows.append(row)
    return rows


rows = coarse_run(94 * 86400.0, E.PERIOD, 5.0)
sun = [r for r in rows if not r["ecl"]]
ok = [r for r in sun if r["geom"] > 0.17]
for k in ("triad", "triad_sunfirst", "qm"):
    v = np.array([r[k] for r in ok])
    rec(f"we71_{k}_rms_deg", float(np.sqrt(np.mean(v ** 2))), "{:.2f}", "deg (sunlit, gate passed)")
    rec(f"we71_{k}_p95_deg", float(np.percentile(v, 95)), "{:.2f}", "deg")
l2 = np.array([r["loss2"] for r in ok])
rec("we71_2L_mean", float(l2.mean()), "{:.2f}", "(chi2 with 1 dof has mean 1)")
rec("we71_2L_p95", float(np.percentile(l2, 95)), "{:.2f}", "(chi2_1 95 % = 3.84)")
rec("we71_2L_expected_mean_facenormal", (1.35 / math.sqrt(2) / 2.0) ** 2, "{:.2f}", "((1.35/sqrt2 / 2)^2: CSS with the Sun on +X, weighted as 2 deg)")
rec("we71_sunlit_frac", len(sun) / len(rows) * 100, "{:.1f}", "% of orbit")
rec("we71_gate_reject_frac_of_sunlit", (1 - len(ok) / len(sun)) * 100, "{:.1f}", "%")
rec("we71_sep_min_deg", min(r["sep"] for r in rows), "{:.1f}", "deg")
rec("we71_sep_max_deg", max(r["sep"] for r in rows), "{:.1f}", "deg")
OUT["we71_t"] = [r["t"] - 94 * 86400.0 for r in rows]
OUT["we71_sep"] = [r["sep"] for r in rows]
OUT["we71_ecl"] = [bool(r["ecl"]) for r in rows]
OUT["we71_triad"] = [r.get("triad", float("nan")) for r in rows]
OUT["we71_qm"] = [r.get("qm", float("nan")) for r in rows]
rec("gate_angle_deg", math.degrees(math.asin(0.17)), "{:.1f}", "deg (|s x B| > 0.17)")
# a whole day, both beta extremes
for lbl, day in (("lo", 94), ("hi", 344)):
    rd = coarse_run(day * 86400.0, 86400.0, 30.0)
    ecl = np.mean([r["ecl"] for r in rd])
    rej = np.mean([(not r["ecl"]) and r["geom"] <= 0.17 for r in rd])
    rec(f"we72_day_{lbl}_eclipse_frac", ecl * 100, "{:.1f}", "%")
    rec(f"we72_day_{lbl}_gate_reject_frac", rej * 100, "{:.2f}", "% of day (sunlit, rejected)")
    rec(f"we72_day_{lbl}_no_fix_frac", (ecl + rej) * 100, "{:.1f}", "% of day without a TRIAD fix")
    rec(f"we72_day_{lbl}_sep_min_deg", min(r["sep"] for r in rd), "{:.1f}", "deg")
    if lbl == "lo":
        OUT["we72_t"] = [r["t"] - day * 86400.0 for r in rd]
        OUT["we72_sep"] = [r["sep"] for r in rd]
        OUT["we72_ecl"] = [bool(r["ecl"]) for r in rd]

# other local times of the node: gate rejections over one day
for ltan in (6.0, 12.0):
    raan_dd = E.RAAN0 + (ltan - 10.0) * 15.0 * DEG
    rej, sun_n, mins = 0, 0, 180.0
    for t in np.arange(94 * 86400.0, 95 * 86400.0, 30.0):
        r, v, hh = E.orbit_state(t, raan0=raan_dd)
        jd = E.JD0 + t / 86400.0
        sh = E.sun_eci(jd)
        pr = float(r @ sh)
        if pr < 0 and np.linalg.norm(r - pr * sh) < E.RE:
            continue
        Bh = unit(att.igrf_dipole_eci(r, E.gmst(jd)))
        sun_n += 1
        g_ = np.linalg.norm(np.cross(sh, Bh))
        mins = min(mins, math.degrees(math.acos(np.clip(sh @ Bh, -1, 1))))
        rej += g_ <= 0.17
    tag = f"ltan{int(ltan):02d}"
    rec(f"{tag}_sunlit_frac", sun_n / 2880 * 100, "{:.1f}", "% of day")
    rec(f"{tag}_gate_reject_frac_of_sunlit", rej / sun_n * 100, "{:.2f}", "%")
    rec(f"{tag}_sep_min_deg", mins, "{:.1f}", "deg")

# ───────────────────────────────────────────────────────── WE7.3
head("WE7.3 Dual star-tracker fusion")
sc = E.AOCS["sensors"]["star_tracker"]
sx, sr = sc["nea_cross_arcsec"] * ARCSEC, sc["nea_roll_arcsec"] * ARCSEC


def st_frame(bore):
    z = unit(np.asarray(bore, float))
    x = np.array([1.0, 0, 0]) if abs(z[0]) < 0.9 else np.array([0, 1.0, 0])
    x = unit(x - (x @ z) * z)
    y = np.cross(z, x)
    return np.vstack([x, y, z]).T      # columns: tracker axes in body


def st_cov(bore, sx=sx, sr=sr):
    M = st_frame(bore)
    return M @ np.diag([sx ** 2, sx ** 2, sr ** 2]) @ M.T


def fused(cant_deg):
    b2 = [0, math.sin(cant_deg * DEG), math.cos(cant_deg * DEG)]
    P1, P2 = st_cov([0, 0, 1]), st_cov(b2)
    return P1, P2, np.linalg.inv(np.linalg.inv(P1) + np.linalg.inv(P2))


P1, P2, Pf = fused(45.0)
for nm, P in (("ST1", P1), ("ST2", P2), ("fused", Pf)):
    sd = np.sqrt(np.diag(P)) / ARCSEC
    rec(f"we73_{nm}_sigma_xyz_arcsec", "[" + ", ".join(f"{x:.2f}" for x in sd) + "]")
    rec(f"we73_{nm}_worst_axis_arcsec", float(np.sqrt(np.linalg.eigvalsh(P).max()) / ARCSEC), "{:.2f}", "arcsec")
    rec(f"we73_{nm}_rss_arcsec", float(math.sqrt(np.trace(P)) / ARCSEC), "{:.2f}", "arcsec")
OUT["we73_P1"], OUT["we73_P2"], OUT["we73_Pf"] = P1.tolist(), P2.tolist(), Pf.tolist()
# Monte Carlo: information-weighted small-angle fusion and Markley quaternion averaging
n = 20000
L1, L2 = np.linalg.cholesky(P1), np.linalg.cholesky(P2)
W1, W2 = np.linalg.inv(P1), np.linalg.inv(P2)
Wf = np.linalg.inv(W1 + W2)
ef, ea = [], []
for _ in range(n):
    e1 = L1 @ rng.normal(size=3); e2 = L2 @ rng.normal(size=3)
    ef.append(Wf @ (W1 @ e1 + W2 @ e2))
    # quaternion averaging, equal scalar weights (MARKLEY-2007 eigenvector method)
    q1 = np.concatenate([e1 / 2, [1.0]]); q1 /= np.linalg.norm(q1)
    q2 = np.concatenate([e2 / 2, [1.0]]); q2 /= np.linalg.norm(q2)
    M = np.outer(q1, q1) + np.outer(q2, q2)
    qa = np.linalg.eigh(M)[1][:, -1]
    qa = qa if qa[3] >= 0 else -qa
    ea.append(2 * qa[:3])
Pmc = np.cov(np.array(ef).T); Pav = np.cov(np.array(ea).T)
rec("we73_mc_fused_sigma_xyz_arcsec", "[" + ", ".join(f"{x:.2f}" for x in np.sqrt(np.diag(Pmc)) / ARCSEC) + "]")
rec("we73_mc_vs_analytic_rss_err_pct", (math.sqrt(np.trace(Pmc)) / math.sqrt(np.trace(Pf)) - 1) * 100, "{:.1f}", "%")
rec("we73_avg_equal_sigma_xyz_arcsec", "[" + ", ".join(f"{x:.2f}" for x in np.sqrt(np.diag(Pav)) / ARCSEC) + "]")
rec("we73_avg_equal_rss_arcsec", float(math.sqrt(np.trace(Pav)) / ARCSEC), "{:.2f}", "arcsec")
# floor: LF + misalignment per tracker (not reduced by fusing NEA)
fl = math.sqrt(sc["lf_bias_arcsec"] ** 2 + sc["misalign_arcsec"] ** 2)
rec("we73_bias_floor_per_axis_arcsec", fl, "{:.1f}", "arcsec (filter R_bias)")
# relative alignment of the two trackers from simultaneous fixes
Prel = P1 + P2
w_rel = math.sqrt(np.linalg.eigvalsh(Prel).max()) / ARCSEC
rec("rel_align_per_fix_worst_arcsec", w_rel, "{:.1f}", "arcsec (1 sigma, one pair of fixes)")
rec("rel_align_fixes_for_1arcsec", w_rel ** 2, "{:.0f}", "fixes (1 Hz -> seconds)")
# time skew between the two vectors of a coarse fix at the detumble exit rate
rec("skew_err_100ms_at_0p5dps_deg", 0.5 * 0.1, "{:.3f}", "deg")
# Problem 5: cant sweep with sun and limb limits
cants = np.arange(0, 91, 1.0)
worst = [math.sqrt(np.linalg.eigvalsh(fused(c)[2]).max()) / ARCSEC for c in cants]
OUT["p5_cants"], OUT["p5_worst"] = cants.tolist(), worst
rho = math.degrees(math.asin(E.RE / E.R_ORB))
rec("P5_min_cant_sun45_deg", 45.0 - 20.75, "{:.1f}", "deg (ST2 never blinded at 45 deg)")
rec("P5_max_cant_limb25_deg", 180.0 - rho - 25.0, "{:.1f}", "deg (25 deg Earth exclusion)")
for c in (24.0, 45.0, 60.0, 87.0, 90.0):
    rec(f"P5_worst_axis_cant{int(c)}_arcsec", math.sqrt(np.linalg.eigvalsh(fused(c)[2]).max()) / ARCSEC, "{:.2f}", "arcsec")
# Problem 3: operation counts (multiplies) for one solution, order of magnitude
rec("P3_note", "q-method: 4x4 symmetric eigen-decomposition; QUEST: ~5 Newton steps + one 3x3 solve")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--json")
    a = ap.parse_args()
    if a.json:
        with open(a.json, "w") as f:
            json.dump(OUT, f)
