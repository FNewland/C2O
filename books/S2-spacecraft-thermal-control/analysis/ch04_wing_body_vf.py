#!/usr/bin/env python3
"""S2 Chapter 4: wing-body view factors against the solar-array drive angle (WE4.3).

Volume S2, *Spacecraft Thermal Control* (CC BY 4.0).

Geometry (geometry.yaml): body box 100 x 226 x 366 mm centred on the origin
(X, Y, Z). Each wing is two 209 x 342 mm panels in line, 418 mm outward along
+/-Y from the +/-Y face, 342 mm along the in-plane direction d(a) = (-sin a, 0,
cos a), centred on the face centre [ASSUMPTION: no hinge stand-off]. The cell
normal is n(a) = cos a X + sin a Z (eps_basic convention, geometry.yaml
array_drive). One wing (+Y) is traced; the -Y wing mirrors it.

Monte Carlo (ch04_viewfactors ray tracer, 200 000 rays per side per angle):
  * F from each wing side to each body face and to space, a = 0 ... 180 deg;
  * reciprocity gives F from the +Y face to the wing (both sides);
  * the radiative exchange between the wing and the +Y panel,
    Q = sigma (eps A)_eff (T_w^4 - T_p^4), (eps A)_eff ~ eps_w eps_p A_p F_pw
    (single-reflection approximation, both eps 0.85-0.86);
  * the orbit-average effect on the +Y panel using the wing temperature trace of
    ch03_wing_plate.json (nominal, beta -31.2 deg) and the tracked angle, against
    the simulator's assumption of no wing-body radiation (THERMAL_MODEL.md
    section 7).  The space view the panel loses is replaced by the wing.

Run:  python3 ch04_wing_body_vf.py      (about 1 min)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ch04_viewfactors as vf  # noqa: E402

SIGMA = 5.670374419e-8
K0 = 273.15
LX, LY, LZ = 0.100, 0.226, 0.366
WL, WW = 2 * 0.209, 0.342            # outward length (two panels), width
EPS_W, EPS_P = 0.85, 0.8626          # wing (both sides), +Y face (cells + white, ch03)
A_PY = LZ * LX


def body_faces():
    return vf.box_outer_faces(LX, LY, LZ, origin=(-LX / 2, -LY / 2, -LZ / 2), prefix="body")


def wing(a_deg: float) -> vf.Rect:
    a = math.radians(a_deg)
    d = np.array([-math.sin(a), 0, math.cos(a)])
    p0 = np.array([0, LY / 2, 0]) - 0.5 * WW * d
    R = vf.Rect(p0, np.array([0, WL, 0]), WW * d, "wing")
    n_cell = np.array([math.cos(a), 0, math.sin(a)])
    if R.n @ n_cell < 0:
        R = vf.Rect(p0, WW * d, np.array([0, WL, 0]), "wing")
    return R


def main() -> dict:
    rng = np.random.default_rng(7)
    faces = body_faces()
    names = [f.name for f in faces]
    angles = list(range(0, 181, 15))
    rows = []
    for a in angles:
        w = wing(a)
        r_front = vf.mc_factors(w, faces, 200000, rng, side=+1.0)
        r_back = vf.mc_factors(w, faces, 200000, rng, side=-1.0)
        iy = names.index("body+Y")
        F_wf_py = r_front["F"][iy]
        F_wb_py = r_back["F"][iy]
        F_py_w = w.area * (F_wf_py + F_wb_py) / A_PY       # reciprocity, both sides
        rows.append({"a_deg": a, "front": dict(zip(names, r_front["F"])), "back": dict(zip(names, r_back["F"])),
                     "front_space": r_front["F_space"], "back_space": r_back["F_space"],
                     "F_wing_to_body_total": float(sum(r_front["F"]) + sum(r_back["F"])) / 2,
                     "F_front_to_py": F_wf_py, "F_back_to_py": F_wb_py, "F_py_to_wing": F_py_w,
                     "se_front_py": r_front["se"][iy]})
    # check: the +Y face's own view of the wing by direct MC from the face, at a = 0 and 90
    checks = {}
    for a in (0, 90):
        w = wing(a)
        py = faces[names.index("body+Y")]
        r = vf.mc_factors(py, [w], 400000, rng, side=+1.0)
        checks[str(a)] = {"F_py_to_wing_direct": r["F"][0],
                          "F_py_to_wing_reciprocity": next(x["F_py_to_wing"] for x in rows if x["a_deg"] == a)}
    # Earth view of the +Y face blocked by the wing (directions within rho of nadir that hit the wing)
    rho = math.asin(6371.0 / (6371.0 + 513.0))
    py = faces[names.index("body+Y")]
    blocked = []
    for a in angles:
        w = wing(a)
        k = 400000
        uu, vv = rng.random(k), rng.random(k)
        o = py.p0 + uu[:, None] * py.e1 + vv[:, None] * py.e2 + 1e-9 * py.n
        d = vf.cosine_dirs(py.n, k, rng)
        hitw = np.isfinite(vf.hit_distance(o, d, w))
        earth = (-d[:, 2]) > math.cos(rho)
        blocked.append({"a_deg": a, "F_earth": float(earth.mean()), "F_earth_blocked": float((earth & hitw).mean()),
                        "F_wing": float(hitw.mean())})
    # orbit-average effect on the +Y panel, nominal beta -31.2 (ch03 wing trace)
    w3 = json.loads((HERE / "ch03_wing_plate.json").read_text())
    u = np.radians(np.array(w3["fig"]["u_deg"]))
    Tw = np.array(w3["fig"]["T_C"]) + K0
    # tracked angle: front normal follows in-plane sun, n = (-sin u, 0, cos u) = cos a X + sin a Z
    a_t = (np.degrees(np.arctan2(np.cos(u), -np.sin(u)))) % 360
    a_fold = np.where(a_t > 180, 360 - a_t, a_t)          # symmetric about the X-Z mirror
    A_ang = np.array(angles, float)
    Fpw = np.interp(a_fold, A_ang, [r["F_py_to_wing"] for r in rows])
    T_py = 0.0 + K0      # representative +Y panel temperature [ASSUMPTION: orbit mean near 0 C]
    epsA_eff = EPS_W * EPS_P * A_PY * Fpw
    q_wing = SIGMA * epsA_eff * (Tw ** 4 - T_py ** 4)    # into the panel from the wing (net)
    # what the simulator does instead: that solid angle radiates to space (and sees a little Earth)
    q_space_lost = SIGMA * EPS_P * A_PY * Fpw * T_py ** 4
    net_change = q_wing + q_space_lost * 0.0               # q_wing already nets panel emission toward wing
    # the panel's emission into the wing solid angle is lost to space in the sim but returns ~ (1-eps_w) in reality;
    # the net change relative to "sees cold space" is:  sigma eps_p A F (eps_w T_w^4) - absorbed fraction
    dq = SIGMA * EPS_P * A_PY * Fpw * EPS_W * Tw ** 4    # extra irradiation absorbed (vs 0 K space)
    Fb = np.interp(a_fold, A_ang, [b["F_earth_blocked"] for b in blocked])
    F_e = blocked[0]["F_earth"]
    q_earth_py = 2.82                                     # W, orbit-average Earth IR + albedo on +Y (NUMBERS H3)
    dq_earth_lost = q_earth_py * Fb / F_e
    dq_net = dq - dq_earth_lost
    G_py = 1.0 + 0.25 + 4 * SIGMA * 0.015 * T_py ** 3 + 4 * SIGMA * EPS_P * A_PY * T_py ** 3
    effect = {"F_py_to_wing_orbit_mean": float(Fpw.mean()), "F_py_to_wing_range": [float(Fpw.min()), float(Fpw.max())],
              "q_net_wing_to_panel_mean_W": float(q_wing.mean()), "q_net_range_W": [float(q_wing.min()), float(q_wing.max())],
              "dq_irradiation_vs_space_mean_W": float(dq.mean()),
              "G_py_local_W_per_K": G_py, "dT_py_local_K": float(dq.mean()) / G_py,
              "mean_sigmaT4_wing_W_m2": float((SIGMA * Tw ** 4).mean()),
              "F_earth_py_mc": F_e, "F_earth_blocked_mean": float(Fb.mean()),
              "dq_earth_lost_mean_W": float(dq_earth_lost.mean()),
              "dq_net_mean_W": float(dq_net.mean()), "dT_py_local_net_K": float(dq_net.mean()) / G_py}
    # body-level effect if both wings act on their faces
    epsA_body = 0.2470
    T_body = 7.1 + K0
    effect["dT_body_both_wings_K"] = 2 * float(dq_net.mean()) / (4 * SIGMA * epsA_body * T_body ** 3)
    effect["wing_over_face_area"] = WL * WW / A_PY
    effect["check_product_of_means_W"] = EPS_P * A_PY * effect["F_py_to_wing_orbit_mean"] * EPS_W * effect["mean_sigmaT4_wing_W_m2"]
    return {"angles": angles, "rows": rows, "checks": checks, "earth_blocking": blocked, "effect_nominal_beta-31.2": effect,
            "inputs": {"wing_m": [WL, WW], "body_m": [LX, LY, LZ], "eps_w": EPS_W, "eps_p": EPS_P}}


if __name__ == "__main__":
    out = main()
    (HERE / "ch04_wing_body_vf.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    for r in out["rows"]:
        print(f"a {r['a_deg']:3d}: front->+Y {r['F_front_to_py']:.4f} back->+Y {r['F_back_to_py']:.4f} "
              f"(se {r['se_front_py']:.4f}); +Y->wing {r['F_py_to_wing']:.4f}; wing->body mean {r['F_wing_to_body_total']:.4f};"
              f" front->+X {r['front']['body+X']:.4f} front->+Z {r['front']['body+Z']:.4f}")
    print("checks", out["checks"])
    print("earth blocking", [(b['a_deg'], round(b['F_earth'], 4), round(b['F_earth_blocked'], 4)) for b in out["earth_blocking"]])
    print("effect", out["effect_nominal_beta-31.2"])
