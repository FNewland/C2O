#!/usr/bin/env python3
"""S1 Ch. 13 WE 13.2 / Fig 13.3 -- synthetic signature sweeps before and after a random run.

Uses the planar stick model of ch14_correlation.py (same masses, joints and modal damping
zeta = 0.05, E-12) under base excitation in body Y.  'After' = imager bracket joint stiffness
reduced by 15 % (a loosened joint), the kind of change a signature sweep exists to catch.
Base-excitation transmissibility at DOF j: T_j(w) = 1 + sum_r phi_jr Gamma_r w^2 / (w_r^2 - w^2 + 2 i zeta w_r w)
with Gamma_r = phi_r^T M 1 / phi_r^T M phi_r (relative-motion modal superposition).
Criteria: ECSS-E-ST-10-03C Rev.1 6.5.2.7 (frequency shift < 5 %, amplitude shift < 20 %, modes > 10 % eff. mass).
Writes analysis/out/ch13_signature.json.
"""
from __future__ import annotations
import json, math
from pathlib import Path
import numpy as np
from scipy.linalg import eigh
import importlib.util

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("c14", HERE / "ch14_correlation.py")
c14 = importlib.util.module_from_spec(spec); spec.loader.exec_module(c14)
ZETA = 0.05


def transmissibility(scale, f):
    K, M, meas, rig, zn = c14.build(scale)
    T = c14.condense(K, M)
    w2, q = eigh(T.T @ K @ T, T.T @ M @ T)
    phi = T @ q
    w = 2 * math.pi * f
    wr = np.sqrt(np.abs(w2))
    gam = (phi.T @ M @ rig) / np.einsum("ij,jk,ki->i", phi.T, M, phi)
    H = np.ones((K.shape[0], len(f)), complex)
    gam = (phi.T @ M @ rig) / np.einsum("ij,jk,ki->i", phi.T, M, phi)
    for r in range(len(wr)):
        H += np.outer(phi[:, r] * gam[r], w**2 / (wr[r]**2 - w**2 + 2j * ZETA * wr[r] * w))
    return np.abs(H), wr / (2 * math.pi), meas


def peak_near(f, T, f0, band=0.25):
    sel = (f > f0 * (1 - band)) & (f < f0 * (1 + band))
    i = np.argmax(T[sel]); return f[sel][i], T[sel][i]


def main():
    f = np.geomspace(5, 2000, 20000)
    Tb, fb, meas = transmissibility(None, f)
    Ta, fa, _ = transmissibility({"k_imager": 0.85}, f)
    iI = meas[7]                     # imager DOF (5 beam stations, 2 wings, imager, prop)
    # identify imager-dominated mode from the analysis model
    f0 = 300.0
    f0 = fb[3]                      # imager-dominated mode of the stick model
    pb = peak_near(f, Tb[iI], f0, 0.08); pa = peak_near(f, Ta[iI], fa[3], 0.08)
    p3b = peak_near(f, Tb[iI], fb[2], 0.08); p3a = peak_near(f, Ta[iI], fa[2], 0.08)
    shift = 100 * (pa[0] - pb[0]) / pb[0]
    amp = 100 * (pa[1] - pb[1]) / pb[1]
    # first (primary) mode at the top node
    itop = meas[2]
    p1b = peak_near(f, Tb[itop], fb[0], 0.3); p1a = peak_near(f, Ta[itop], fb[0], 0.3)
    res = {"f_modes_before": fb[:5].tolist(), "f_modes_after": fa[:5].tolist(),
           "imager_peak_before": pb, "imager_peak_after": pa, "imager_shift_pct": shift, "imager_amp_change_pct": amp,
           "mode3_peak_before": p3b, "mode3_peak_after": p3a, "mode3_shift_pct": 100 * (p3a[0] - p3b[0]) / p3b[0],
           "mid_node_peak_before": p1b, "mid_node_peak_after": p1a,
           "k_drop_pct": 15.0, "f_ratio_sqrt": math.sqrt(0.85)}
    np.savez(HERE / "out" / "ch13_signature.npz", f=f, Tb=Tb[iI], Ta=Ta[iI], Tb_mid=Tb[itop], Ta_mid=Ta[itop])
    return res


if __name__ == "__main__":
    r = main()
    (HERE / "out" / "ch13_signature.json").write_text(json.dumps(r, indent=2, default=float))
    print(json.dumps(r, indent=1, default=float))
