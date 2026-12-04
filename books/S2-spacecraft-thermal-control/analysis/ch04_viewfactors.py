#!/usr/bin/env python3
"""S2 Chapter 4: configuration factors, closed forms and Monte Carlo ray tracing.

Volume S2, *Spacecraft Thermal Control* (CC BY 4.0).

Also imported by ch04_internal_exchange.py and ch04_wing_body_vf.py as the
volume's ray tracer (the C2O `tools/viewfactor` package proposed in TOOLS.md
does not exist yet, so the book computes with this script).

Contents
  * Closed forms (Howell's catalogue cases, re-derived and coded here):
    parallel, directly opposed rectangles; perpendicular rectangles with a
    common edge; differential plate to sphere (Earth), via c2o_core.
  * Monte Carlo ray tracing between planar rectangles: uniform emission points,
    cosine-weighted directions, nearest-hit tally; standard error
    sqrt(F(1-F)/N).
  * Convergence study for perpendicular unit squares (Figure 4.2) and the ray
    count for +/-0.005 at 95 % confidence.
  * Earth view factors at 513 km (NUMBERS.md H2) and the plate factor against
    tilt (Figure 2.5 data).
  * Linearised radiative conductance 4 sigma T^3 against the exact secant form.

Checks: equal squares with a common edge F = 0.2000 (catalogue value), summation
of a closed cube to 1, reciprocity A1 F12 = A2 F21 from two independent Monte
Carlo runs, Monte Carlo errors within 3 standard errors of the closed forms.

Run:  python3 ch04_viewfactors.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.dont_write_bytecode = True  # no __pycache__ outside the volume
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.orbit import albedo_view_factor_plate, earth_view_factor_tumbling  # noqa: E402

SIGMA = 5.670374419e-8


# ---------------------------------------------------------------------------
# Closed forms
# ---------------------------------------------------------------------------
def f_parallel(a: float, b: float, c: float) -> float:
    """Directly opposed parallel rectangles a x b separated by c."""
    X, Y = a / c, b / c
    t1 = math.log(math.sqrt((1 + X * X) * (1 + Y * Y) / (1 + X * X + Y * Y)))
    t2 = X * math.sqrt(1 + Y * Y) * math.atan(X / math.sqrt(1 + Y * Y))
    t3 = Y * math.sqrt(1 + X * X) * math.atan(Y / math.sqrt(1 + X * X))
    return 2 / (math.pi * X * Y) * (t1 + t2 + t3 - X * math.atan(X) - Y * math.atan(Y))


def f_perpendicular(l: float, w: float, h: float) -> float:
    """From rectangle 1 (l x w) to rectangle 2 (l x h), perpendicular, common edge l."""
    W, H = w / l, h / l
    a = W * math.atan(1 / W) + H * math.atan(1 / H) - math.sqrt(H * H + W * W) * math.atan(1 / math.sqrt(H * H + W * W))
    q1 = (1 + W * W) * (1 + H * H) / (1 + W * W + H * H)
    q2 = (W * W * (1 + W * W + H * H) / ((1 + W * W) * (W * W + H * H))) ** (W * W)
    q3 = (H * H * (1 + H * H + W * W) / ((1 + H * H) * (H * H + W * W))) ** (H * H)
    return (a + 0.25 * math.log(q1 * q2 * q3)) / (math.pi * W)


# ---------------------------------------------------------------------------
# Monte Carlo ray tracer for rectangles
# ---------------------------------------------------------------------------
class Rect:
    def __init__(self, p0, e1, e2, name="", two_sided=False):
        self.p0 = np.asarray(p0, float)
        self.e1 = np.asarray(e1, float)
        self.e2 = np.asarray(e2, float)
        n = np.cross(self.e1, self.e2)
        self.area = float(np.linalg.norm(n))
        self.n = n / self.area
        self.name = name
        self.two_sided = two_sided


def cosine_dirs(n: np.ndarray, k: int, rng) -> np.ndarray:
    """k cosine-weighted unit vectors in the hemisphere about unit normal n."""
    u1, u2 = rng.random(k), rng.random(k)
    r, phi = np.sqrt(u1), 2 * math.pi * u2
    x, y, z = r * np.cos(phi), r * np.sin(phi), np.sqrt(1 - u1)
    a = np.array([1.0, 0, 0]) if abs(n[0]) < 0.9 else np.array([0, 1.0, 0])
    t1 = np.cross(n, a)
    t1 /= np.linalg.norm(t1)
    t2 = np.cross(n, t1)
    return x[:, None] * t1 + y[:, None] * t2 + z[:, None] * n


def hit_distance(o: np.ndarray, d: np.ndarray, R: Rect) -> np.ndarray:
    """Distance along each ray to rectangle R (inf if missed)."""
    den = d @ R.n
    with np.errstate(divide="ignore", invalid="ignore"):
        t = ((R.p0 - o) @ R.n) / den
    p = o + t[:, None] * d - R.p0
    s = (p @ R.e1) / (R.e1 @ R.e1)
    q = (p @ R.e2) / (R.e2 @ R.e2)
    ok = (t > 1e-9) & (s >= 0) & (s <= 1) & (q >= 0) & (q <= 1) & (np.abs(den) > 1e-12)
    return np.where(ok, t, np.inf)


def mc_factors(src: Rect, scene: list[Rect], n_rays: int, rng, side: float = 1.0,
               batch: int = 200000) -> dict:
    """Fraction of diffuse rays from one side of src that hit each scene rect first."""
    counts = np.zeros(len(scene) + 1)
    nrm = side * src.n
    done = 0
    while done < n_rays:
        k = min(batch, n_rays - done)
        u, v = rng.random(k), rng.random(k)
        o = src.p0 + u[:, None] * src.e1 + v[:, None] * src.e2 + 1e-9 * nrm
        d = cosine_dirs(nrm, k, rng)
        dist = np.stack([hit_distance(o, d, R) if R is not src else np.full(k, np.inf) for R in scene], axis=1)
        idx = np.argmin(dist, axis=1)
        missed = ~np.isfinite(dist[np.arange(k), idx])
        idx = np.where(missed, len(scene), idx)
        counts += np.bincount(idx, minlength=len(scene) + 1)
        done += k
    F = counts / n_rays
    return {"F": F[:-1].tolist(), "F_space": float(F[-1]), "names": [R.name for R in scene],
            "se": np.sqrt(F[:-1] * (1 - F[:-1]) / n_rays).tolist()}


def box_inner_faces(lx, ly, lz, origin=(0, 0, 0), prefix="") -> list[Rect]:
    """Six faces of an axis-aligned box with normals pointing INTO the box."""
    x0, y0, z0 = origin
    X, Y, Z = np.array([lx, 0, 0]), np.array([0, ly, 0]), np.array([0, 0, lz])
    o = np.array([x0, y0, z0], float)
    return [Rect(o + X, Z, Y, prefix + "+X"), Rect(o, Y, Z, prefix + "-X"),
            Rect(o + Y, X, Z, prefix + "+Y"), Rect(o, Z, X, prefix + "-Y"),
            Rect(o + Z, Y, X, prefix + "+Z"), Rect(o, X, Y, prefix + "-Z")]


def box_outer_faces(lx, ly, lz, origin=(0, 0, 0), prefix="") -> list[Rect]:
    """Six faces of a box with OUTWARD normals."""
    x0, y0, z0 = origin
    X, Y, Z = np.array([lx, 0, 0]), np.array([0, ly, 0]), np.array([0, 0, lz])
    o = np.array([x0, y0, z0], float)
    return [Rect(o + X, Y, Z, prefix + "+X"), Rect(o, Z, Y, prefix + "-X"),
            Rect(o + Y, Z, X, prefix + "+Y"), Rect(o, X, Z, prefix + "-Y"),
            Rect(o + Z, X, Y, prefix + "+Z"), Rect(o, Y, X, prefix + "-Z")]


def main() -> dict:
    rng = np.random.default_rng(20261201)
    out: dict = {}
    # closed-form checks
    out["closed"] = {"perp_unit_squares": f_perpendicular(1, 1, 1),
                     "parallel_unit_squares_c1": f_parallel(1, 1, 1),
                     "parallel_2x1_c0.5": f_parallel(2, 1, 0.5),
                     "perp_l1_w1_h2": f_perpendicular(1, 1, 2), "perp_l1_w2_h1": f_perpendicular(1, 2, 1)}
    out["closed"]["reciprocity_perp"] = [1 * 1 * f_perpendicular(1, 1, 2), 1 * 2 * f_perpendicular(1, 2, 1)]
    # cube summation: one face to opposite (parallel) + 4 adjacent (perpendicular)
    out["closed"]["cube_sum"] = f_parallel(1, 1, 1) + 4 * f_perpendicular(1, 1, 1)

    # MC: perpendicular unit squares sharing the edge along z at x=y=0
    A1 = Rect([0, 0, 0], [0, 0, 1], [1, 0, 0], "A1")     # in x-z plane, normal +y? check below
    if A1.n[1] < 0:
        A1 = Rect([0, 0, 0], [1, 0, 0], [0, 0, 1], "A1")
    A2 = Rect([0, 0, 0], [0, 1, 0], [0, 0, 1], "A2")
    if A2.n[0] < 0:
        A2 = Rect([0, 0, 0], [0, 0, 1], [0, 1, 0], "A2")
    exact = f_perpendicular(1, 1, 1)
    conv = []
    for n in (100, 300, 1000, 3000, 10000, 30000, 100000, 300000, 1000000):
        reps = [mc_factors(A1, [A2], n, rng)["F"][0] for _ in range(20 if n <= 100000 else 5)]
        conv.append({"N": n, "mean": float(np.mean(reps)), "rms_err": float(np.sqrt(np.mean((np.array(reps) - exact) ** 2))),
                     "se_theory": math.sqrt(exact * (1 - exact) / n)})
    out["mc_convergence"] = {"exact": exact, "rows": conv}
    out["rays_for_0.005_95pct"] = (1.96 / 0.005) ** 2 * exact * (1 - exact)
    out["rays_for_0.005_95pct_worst"] = (1.96 / 0.005) ** 2 * 0.25

    # MC parallel squares and reciprocity with unequal rectangles
    P1 = Rect([0, 0, 0], [1, 0, 0], [0, 1, 0], "P1")           # normal +z
    P2 = Rect([0, 0, 1], [0, 1, 0], [1, 0, 0], "P2")           # normal -z
    mp = mc_factors(P1, [P2], 400000, rng)
    out["mc_parallel"] = {"F": mp["F"][0], "se": mp["se"][0], "exact": f_parallel(1, 1, 1)}
    B1 = Rect([0, 0, 0], [1, 0, 0], [0, 0, 1], "B1")
    if B1.n[1] < 0:
        B1 = Rect([0, 0, 0], [0, 0, 1], [1, 0, 0], "B1")       # 1 x 1 in x-z, normal +y
    B2 = Rect([0, 0, 0], [0, 2, 0], [0, 0, 1], "B2")
    if B2.n[0] < 0:
        B2 = Rect([0, 0, 0], [0, 0, 1], [0, 2, 0], "B2")       # 2 x 1 in y-z, normal +x
    f12 = mc_factors(B1, [B2], 400000, rng)["F"][0]
    f21 = mc_factors(B2, [B1], 400000, rng)["F"][0]
    out["mc_reciprocity"] = {"A1F12": 1.0 * f12, "A2F21": 2.0 * f21,
                             "exact_F12": f_perpendicular(1, 1, 2), "exact_F21": f_perpendicular(1, 2, 1)}
    # MC cube enclosure summation
    faces = box_inner_faces(1, 1, 1)
    mcube = mc_factors(faces[0], faces, 200000, rng)
    out["mc_cube"] = {"F_row": mcube["F"], "sum": float(sum(mcube["F"])), "F_space": mcube["F_space"]}

    # Earth view factors at 513 km (6371 km)
    rho_r = 6371.0 / (6371.0 + 513.0)
    th = np.linspace(0, 180, 361)
    out["earth"] = {"nadir": albedo_view_factor_plate(1.0, rho_r), "side": albedo_view_factor_plate(0.0, rho_r),
                    "tilt45": albedo_view_factor_plate(math.cos(math.pi / 4), rho_r),
                    "tilt60": albedo_view_factor_plate(0.5, rho_r),
                    "sphere": earth_view_factor_tumbling(rho_r),
                    "rho_deg": math.degrees(math.asin(rho_r)),
                    "full_view_limit_deg": 90 - math.degrees(math.asin(rho_r)),
                    "no_view_limit_deg": 90 + math.degrees(math.asin(rho_r)),
                    "curve_theta_deg": th.tolist(),
                    "curve_F": [albedo_view_factor_plate(math.cos(math.radians(t)), rho_r) for t in th],
                    "check_mean_over_cos": float(np.mean([albedo_view_factor_plate(m, rho_r) for m in np.linspace(-1, 1, 20001)]))}
    # numerical quadrature at 60 deg tilt (problem 4)
    rho = math.asin(rho_r)
    n = 1500
    a = np.linspace(0, rho, n)[:, None] + 0.5 * rho / n
    p = np.linspace(0, 2 * math.pi, 2 * n, endpoint=False)[None, :]
    dx, dz = np.sin(a) * np.cos(p), -np.cos(a)
    th60 = math.radians(60)
    cosg = np.clip(dx * math.sin(th60) + dz * (-math.cos(th60)), 0, None)
    out["earth"]["tilt60_quadrature"] = float(np.sum(cosg * np.sin(a)) * (rho / n) * (math.pi / n) / math.pi)

    # Linearised radiative conductance (problem 5): exchange between T and 290 K
    Tref = 290.0
    lin = {}
    for T in (250.0, 330.0):
        h_exact = SIGMA * (T ** 4 - Tref ** 4) / (T - Tref)
        h_lin_ref = 4 * SIGMA * Tref ** 3
        Tm = 0.5 * (T + Tref)
        h_lin_mean = 4 * SIGMA * Tm ** 3
        lin[str(T)] = {"h_exact": h_exact, "h_lin_at_ref": h_lin_ref, "err_ref_pct": 100 * (h_lin_ref / h_exact - 1),
                       "h_lin_at_mean": h_lin_mean, "err_mean_pct": 100 * (h_lin_mean / h_exact - 1)}
    out["linearisation_vs_290K"] = lin

    # Problems 4.1, 4.3, 4.4
    prob = {"hemisphere_cavity_F_to_opening": (math.pi * 1.0) / (2 * math.pi * 1.0)}
    e = 0.85
    prob["cavity_apparent_eps_hemisphere_e0.85"] = e / (e + (1 - e) * prob["hemisphere_cavity_F_to_opening"])
    # 3-surface cube: 1 = top (eps 0.9), 2 = bottom (eps 0.1), 3 = four sides (eps 0.5)
    Fp, Fa = f_parallel(1, 1, 1), f_perpendicular(1, 1, 1)
    A = np.array([1.0, 1.0, 4.0])
    F = np.array([[0, Fp, 4 * Fa], [Fp, 0, 4 * Fa], [0, 0, 0.0]])
    F[2, 0] = A[0] * F[0, 2] / A[2]
    F[2, 1] = A[1] * F[1, 2] / A[2]
    F[2, 2] = 1 - F[2, 0] - F[2, 1]
    eps = np.array([0.9, 0.1, 0.5])
    B = np.linalg.solve(np.eye(3) - F * (1 - eps)[None, :], F * eps[None, :])
    prob["cube3"] = {"F": F.tolist(), "B": B.tolist(), "B_row_sums": B.sum(axis=1).tolist(),
                     "eA": ((eps * A)[:, None] * B).tolist()}
    out["problems"] = prob
    return out


if __name__ == "__main__":
    out = main()
    (HERE / "ch04_viewfactors.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print("closed", {k: (round(v, 5) if isinstance(v, float) else v) for k, v in out["closed"].items()})
    for r in out["mc_convergence"]["rows"]:
        print(f"  N {r['N']:8d} mean {r['mean']:.5f} rms {r['rms_err']:.5f} se {r['se_theory']:.5f}")
    print(f"rays for 0.005@95%: {out['rays_for_0.005_95pct']:.0f} (worst {out['rays_for_0.005_95pct_worst']:.0f})")
    print("parallel", out["mc_parallel"], "\nreciprocity", out["mc_reciprocity"], "\ncube", out["mc_cube"])
    e = out["earth"]
    print(f"earth nadir {e['nadir']:.4f} side {e['side']:.4f} t45 {e['tilt45']:.4f} t60 {e['tilt60']:.4f} (quad {e['tilt60_quadrature']:.4f}) "
          f"sphere {e['sphere']:.4f} mean {e['check_mean_over_cos']:.4f} rho {e['rho_deg']:.2f} limits {e['full_view_limit_deg']:.2f}/{e['no_view_limit_deg']:.2f}")
    print("linearisation", out["linearisation_vs_290K"])
    print("problems", out["problems"])
