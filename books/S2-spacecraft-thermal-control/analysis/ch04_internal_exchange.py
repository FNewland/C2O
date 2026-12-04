#!/usr/bin/env python3
"""S2 Chapter 4: EOSAT-1 internal radiative exchange, radiosity and Gebhart (WE4.2).

Volume S2, *Spacecraft Thermal Control* (CC BY 4.0).

Geometry: the 6U envelope 100 x 226 x 366 mm (geometry.yaml bus.size_m). The
inside of each body panel is one surface; the internal hardware (frame, decks,
stack, units) is lumped into a central box ("core") separated from every wall
by a gap g [ASSUMPTION: g = 10 mm, with 5 and 20 mm as sensitivity]. View
factors among the 7 surfaces by Monte Carlo ray tracing (ch04_viewfactors);
the core's own row from reciprocity and summation.

Exchange: grey diffuse surfaces with inner-panel emittance eps_p and core
emittance eps_c [ASSUMPTION: both 0.85, black-anodised / solder-masked
interiors; -Z inner face low-e 0.05 as the configured "VDA back"]. Two routes:
  (1) radiosity: solve (I - rho F) J = eps sigma T^4 for unit temperature
      perturbations and form the radiative exchange factors (eps A)_ij;
  (2) Gebhart: B = (I - F rho)^-1 F eps, (eps A)_ij = eps_i A_i B_ij.
The two must agree; reciprocity and the row sum of B (= 1) are checked.

Compared with the configured (eps A)_eff panel-to-structure couplings of
tcs.yaml (0.03 / 0.015 / 0.01 / 0.003 m2) and inverted for the interior
emittance each configured value implies.

Run:  python3 ch04_internal_exchange.py      (about 30 s)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ch04_viewfactors as vf  # noqa: E402

REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
geom = yaml.safe_load(open(CFG / "geometry.yaml", encoding="utf-8"))
tcs = yaml.safe_load(open(CFG / "subsystems" / "tcs.yaml", encoding="utf-8"))
LX, LY, LZ = geom["bus"]["size_m"]
CONFIG = {r["a"]: r["ea_m2"] for r in tcs["network"]["radiative"] if r["b"] == "structure" and r["a"].startswith("panel")}
NAMES = ["+X", "-X", "+Y", "-Y", "+Z", "-Z"]
NODE = {"+X": "panel_px", "-X": "panel_mx", "+Y": "panel_py", "-Y": "panel_my", "+Z": "panel_pz", "-Z": "panel_mz"}


def view_matrix(gap: float, n_rays: int, rng) -> tuple[np.ndarray, np.ndarray]:
    walls = vf.box_inner_faces(LX, LY, LZ)
    core = vf.box_outer_faces(LX - 2 * gap, LY - 2 * gap, LZ - 2 * gap, origin=(gap, gap, gap), prefix="core")
    scene = walls + core
    A = np.array([w.area for w in walls] + [sum(c.area for c in core)])
    F = np.zeros((7, 7))
    for i, w in enumerate(walls):
        r = vf.mc_factors(w, scene, n_rays, rng)
        Fi = np.array(r["F"])
        F[i, :6] = Fi[:6]
        F[i, 6] = Fi[6:].sum()
    # core row by reciprocity; core-to-core (concave? no: convex box -> 0) by summation check
    for j in range(6):
        F[6, j] = A[j] * F[j, 6] / A[6]
    F[6, 6] = 0.0
    return F, A


def exchange(F: np.ndarray, A: np.ndarray, eps: np.ndarray) -> dict:
    n = len(A)
    rho = 1 - eps
    # Route 1: radiosity. Net heat Q_i = A_i eps_i/rho_i (Eb_i - J_i); with unit Eb_j, others 0.
    M = np.eye(n) - rho[:, None] * F
    EA_rad = np.zeros((n, n))
    for j in range(n):
        Eb = np.zeros(n)
        Eb[j] = 1.0
        J = np.linalg.solve(M, eps * Eb)
        # heat absorbed by surface i (i != j) from j: q_i = A_i * (sum_k F_ik J_k - J_i ... ) use irradiation balance
        G_irr = F @ J
        q_abs = A * eps * G_irr          # absorbed by each surface from radiation arriving
        EA_rad[:, j] = q_abs             # (eps A)_ji * Eb_j absorbed at i
    # Route 2: Gebhart
    B = np.linalg.solve(np.eye(n) - F * rho[None, :], F * eps[None, :])
    EA_geb = (eps * A)[:, None] * B
    return {"EA_radiosity": EA_rad.T, "EA_gebhart": EA_geb, "B": B}


def run(gap: float, eps_p: float, eps_c: float, eps_mz: float, n_rays: int, rng, F_A=None) -> dict:
    F, A = F_A if F_A is not None else view_matrix(gap, n_rays, rng)
    eps = np.array([eps_p] * 5 + [eps_mz] + [eps_c])
    ex = exchange(F, A, eps)
    EA = ex["EA_gebhart"]
    res = {"gap_m": gap, "eps_panel": eps_p, "eps_core": eps_c, "eps_mz_inner": eps_mz,
           "F": F.tolist(), "A": A.tolist(),
           "row_sums_F": F.sum(axis=1).tolist(), "row_sums_B": ex["B"].sum(axis=1).tolist(),
           "max_diff_radiosity_gebhart": float(np.max(np.abs(ex["EA_radiosity"] - EA))),
           "reciprocity_max_asym": float(np.max(np.abs(EA - EA.T))),
           "panel_to_core": {}}
    for i, nm in enumerate(NAMES):
        res["panel_to_core"][nm] = {"F_to_core": float(F[i, 6]), "eA_to_core": float(EA[i, 6]),
                                    "eA_to_other_panels": float(EA[i, :6].sum() - EA[i, i]),
                                    "configured": CONFIG.get(NODE[nm]),
                                    "ratio_config_over_calc": (CONFIG.get(NODE[nm]) / EA[i, 6]) if CONFIG.get(NODE[nm]) else None}
    return res, (F, A)


if __name__ == "__main__":
    rng = np.random.default_rng(42)
    out = {"inputs": {"bus_m": [LX, LY, LZ], "configured_eA_m2": CONFIG}}
    base, FA10 = run(0.010, 0.85, 0.85, 0.05, 200000, rng)
    out["base_gap10_eps085"] = base
    sens = {}
    for gap in (0.005, 0.020):
        r, _ = run(gap, 0.85, 0.85, 0.05, 100000, rng)
        sens[f"gap{gap*1000:.0f}mm"] = {k: v["eA_to_core"] for k, v in r["panel_to_core"].items()}
    # implied interior emittance (panel and core equal) to reproduce each configured value, gap 10 mm
    implied = {}
    for i, nm in enumerate(NAMES[:5]):
        target = CONFIG[NODE[nm]]
        lo, hi = 0.01, 0.99
        for _ in range(40):
            m = 0.5 * (lo + hi)
            r, _ = run(0.010, m, m, 0.05, 0, rng, F_A=FA10)
            v = r["panel_to_core"][nm]["eA_to_core"]
            lo, hi = (m, hi) if v < target else (lo, m)
        implied[nm] = 0.5 * (lo + hi)
    # -Z: inner low-e emittance implied with eps_core 0.85
    lo, hi = 0.001, 0.9
    for _ in range(40):
        m = 0.5 * (lo + hi)
        r, _ = run(0.010, 0.85, 0.85, m, 0, rng, F_A=FA10)
        v = r["panel_to_core"]["-Z"]["eA_to_core"]
        lo, hi = (m, hi) if v < CONFIG["panel_mz"] else (lo, m)
    implied["-Z (inner low-e, core 0.85)"] = 0.5 * (lo + hi)
    out["sensitivity_gap"] = sens
    out["implied_interior_eps"] = implied
    # simple parallel-plate check for a wall facing the core across the gap: eA = A/(1/e1+1/e2-1)
    out["check_parallel_plate_+X"] = base["A"][0] / (1 / 0.85 + 1 / 0.85 - 1)
    SIG = 5.670374419e-8
    Ts, Ti = 283.15, 263.15
    pc = base["panel_to_core"]
    out["derived"] = {
        "G_rad_per_m2_283K": 4 * SIG * 283.15 ** 3,
        "mz_leak_configured_W_dT20": SIG * 0.003 * (Ts ** 4 - Ti ** 4),
        "mz_leak_computed_W_dT20": SIG * pc["-Z"]["eA_to_core"] * (Ts ** 4 - Ti ** 4),
        "mz_conduction_W_dT20": 0.04 * 20.0,
        "panel_to_panel_over_core": {k: v["eA_to_other_panels"] / v["eA_to_core"] for k, v in pc.items()},
        "px_view_not_core": 1 - pc["+X"]["F_to_core"],
    }
    (HERE / "ch04_internal_exchange.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    b = base
    print(f"F row sums {np.round(b['row_sums_F'], 4)}; B row sums {np.round(b['row_sums_B'], 6)}; "
          f"radiosity-Gebhart {b['max_diff_radiosity_gebhart']:.2e}; asym {b['reciprocity_max_asym']:.2e}")
    for nm, r in b["panel_to_core"].items():
        print(f"  {nm}: F_core {r['F_to_core']:.3f} eA_core {r['eA_to_core']:.4f} m2 (others {r['eA_to_other_panels']:.4f});"
              f" configured {r['configured']} ratio {r['ratio_config_over_calc']}")
    print("gap sensitivity", {k: {kk: round(vv, 4) for kk, vv in v.items()} for k, v in sens.items()})
    print("implied eps", {k: round(v, 3) for k, v in implied.items()})
    print("derived", out["derived"])
    print(f"parallel-plate check +X {out['check_parallel_plate_+X']:.4f}")
