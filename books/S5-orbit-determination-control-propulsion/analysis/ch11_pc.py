#!/usr/bin/env python3
"""S5 Ch 11: short-encounter probability of collision for a synthetic EOSAT-1 conjunction.

The synthetic CDM (invented for teaching, no real object): TCA in the local horizontal plane, both
objects on near-circular orbits at the same altitude, crossing angle phi = 140 deg; covariances in
each object's own RTN frame; combined hard-body radius 1.0 m (EOSAT-1 0.6 m, X5, plus an assumed
0.4 m secondary). Pc = integral over the HBR disc of the 2-D Gaussian of the combined covariance
projected on the encounter plane (perpendicular to the relative velocity).
Checks: (1) polar-grid quadrature vs (2) small-HBR approximation vs (3) Monte Carlo sampling;
circular-covariance case vs the closed-form series (Rice) result.
Manoeuvre: tangential burn dv at lead time t before TCA moves the primary by the CW displacement
(radial x, along-track y) at TCA; the new miss vector is projected on the encounter plane.
Run: python3 -I ch11_pc.py
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ch09_common import MU, tle_elements, dump

tle = tle_elements()
T = tle["period_s"]; n = 2 * math.pi / T
v = math.sqrt(MU / tle["a_kepler"])
phi = math.radians(140.0)
HBR = 1.0
# frames: primary RTN = (R, T, N); horizontal plane spanned by T and N
R = np.array([1.0, 0, 0]); Tp = np.array([0, 1.0, 0]); Np = np.array([0, 0, 1.0])
v1 = v * Tp
Ts = math.cos(phi) * Tp + math.sin(phi) * Np          # secondary along-track
Ns = np.cross(R, Ts)
v2 = v * Ts
vr = v2 - v1
ez = vr / np.linalg.norm(vr)
e1 = R
e2 = np.cross(ez, e1)
E = np.vstack([e1, e2])                                 # 2x3 projection onto encounter plane
sig1 = (10.0, 200.0, 5.0)                             # primary R, T, N 1-sigma [m]
sig2 = (20.0, 150.0, 15.0)                             # secondary R, T, N 1-sigma [m]
C1 = np.diag(np.square(sig1))
Rs = np.vstack([R, Ts, Ns]).T                           # columns: secondary RTN in primary RTN
C2 = Rs @ np.diag(np.square(sig2)) @ Rs.T
P = E @ (C1 + C2) @ E.T
miss3 = np.array([5.0, 0.0, 0.0]) + 20.0 * e2          # relative position at TCA (in plane)
m = E @ miss3


def pc_quad(m, P, hbr=HBR, nr=400, nt=720):
    Pi = np.linalg.inv(P); det = np.linalg.det(P)
    rr = (np.arange(nr) + 0.5) / nr * hbr
    tt = (np.arange(nt) + 0.5) / nt * 2 * math.pi
    Rg, Tg = np.meshgrid(rr, tt)
    X = Rg * np.cos(Tg) - m[0]; Y = Rg * np.sin(Tg) - m[1]
    q = Pi[0, 0] * X**2 + 2 * Pi[0, 1] * X * Y + Pi[1, 1] * Y**2
    f = np.exp(-0.5 * q) / (2 * math.pi * math.sqrt(det))
    return float((f * Rg).sum() * (hbr / nr) * (2 * math.pi / nt))


def pc_small(m, P, hbr=HBR):
    Pi = np.linalg.inv(P)
    return float(math.pi * hbr**2 * math.exp(-0.5 * m @ Pi @ m) / (2 * math.pi * math.sqrt(np.linalg.det(P))))


def pc_mc(m, P, hbr=HBR, N=4_000_000, seed=1):
    rng = np.random.default_rng(seed)
    s = rng.multivariate_normal(np.zeros(2), P, size=N)
    return float(np.mean(np.sum((s - m) ** 2, axis=1) < hbr**2))


def pc_circ_series(d, s, hbr=HBR, terms=60):
    # Pc for isotropic sigma s: 1 - Marcum Q1(d/s, hbr/s), by series
    a, b = d / s, hbr / s
    tot = 0.0
    for k in range(terms):
        # P(chi'^2 noncentral) via Poisson mixture of central chi2(2+2k)
        pk = math.exp(-a * a / 2) * (a * a / 2) ** k / math.factorial(k)
        x = b * b / 2
        cdf = 1 - math.exp(-x) * sum(x**j / math.factorial(j) for j in range(k + 1))
        tot += pk * cdf
    return tot


def after_burn(dv, t_lead, kind="tangential"):
    nt = n * t_lead
    if kind == "tangential":
        x = 2 * dv / n * (1 - math.cos(nt)); y = dv / n * (4 * math.sin(nt) - 3 * nt)
    else:
        x = dv / n * math.sin(nt); y = 2 * dv / n * (math.cos(nt) - 1)
    # the primary moves by (x, y, 0) in its RTN; relative position secondary - primary changes by minus that
    dm = E @ np.array([-x, -y, 0.0])
    return m + dm




def main():
    evals, evecs = np.linalg.eigh(P)
    out = {"phi_deg": 140.0, "v_rel_m_s": float(np.linalg.norm(vr)), "HBR_m": HBR,
           "sigma_major_m": float(math.sqrt(evals[1])), "sigma_minor_m": float(math.sqrt(evals[0])),
           "miss_m": float(np.linalg.norm(m)), "miss_radial_m": float(m[0]), "miss_horizontal_m": float(m[1]),
           "T_projection_factor": float(abs(Tp @ e2)), "cos_half_phi": math.cos(phi / 2)}
    pc0 = pc_quad(m, P)
    out["pc_quad"] = pc0
    out["pc_small"] = pc_small(m, P)
    out["pc_mc"] = pc_mc(m, P)
    out["pc_mc_sigma"] = math.sqrt(out["pc_mc"] * (1 - out["pc_mc"]) / 4_000_000)
    # circular benchmark
    out["circ_check"] = {"d": 200.0, "s": 150.0, "quad": pc_quad(np.array([200.0, 0]), np.diag([150.0**2] * 2)),
                         "series": pc_circ_series(200.0, 150.0)}
    # maximum Pc over covariance scale (dilution) for this geometry
    scales = np.logspace(-2, 1.5, 300)
    pcs = [pc_small(m, P * s**2) for s in scales]
    imax = int(np.argmax(pcs))
    out["dilution"] = {"scale_at_max": float(scales[imax]), "pc_max": float(pcs[imax]),
                       "pc_at_scale_0p5": pc_small(m, P * 0.25), "pc_at_scale_2": pc_small(m, P * 4)}


    target = 3e-6
    res = {}
    for orbits in (0.5, 1.0, 2.0, 3.0, 6.0, 15.0):
        lo, hi = 0.0, 2.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            pcs = [pc_quad(after_burn(s * mid, orbits * T), P) for s in (1.0, -1.0)]
            if min(pcs) <= target:
                hi = mid
            else:
                lo = mid
        sgn = 1.0 if pc_quad(after_burn(hi, orbits * T), P) <= target else -1.0
        res[orbits] = {"dv_mm_s": hi * 1e3, "sign": sgn,
                       "pc_after": pc_quad(after_burn(sgn * hi, orbits * T), P),
                       "pc_after_29mm": min(pc_quad(after_burn(s * 0.0294, orbits * T), P) for s in (1, -1))}
    out["cam_to_3e-6"] = res
    # radial-burn alternative at quarter orbit
    dvr = {}
    for orbits in (0.25, 0.75, 1.25):
        pcs = min(pc_quad(after_burn(s * 0.0294, orbits * T, "radial"), P) for s in (1, -1))
        dvr[orbits] = pcs
    out["radial_29mm"] = dvr
    dump("ch11_pc", out)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
