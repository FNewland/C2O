#!/usr/bin/env python3
"""D3 Chapter 6 -- sector (ray-trace) dose at the EOSAT-1 OBC.

Geometry: 6U bus 0.100 x 0.226 x 0.366 m (geometry.yaml).  Panel areal densities
from the thermal-model node masses (subsystems/tcs.yaml) divided by the face
areas, treated as aluminium-equivalent (ECSS-E-ST-10-12 6.2.3a.1).  Internal
units as homogeneous boxes, masses from tcs.yaml / prop.yaml, positions an
[ASSUMPTION] layout (Chapter 6 Table 6.3).  The 3.2 kg structure node, harness
and wings are not modelled (conservative: ECSS-E-ST-10-12 5.4b).
Dose point: OBC centroid at the bus centre [EXTENSION X-1].
Method: SLANT path with the solid-sphere dose-depth curve
(ECSS-E-ST-10-12 6.2.3a.5(b)), 10 000 rays on a Fibonacci sphere (>= 1800 rays,
6.2.3a.8).  D = (1/N) sum_i D_sph(x_i).
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("dd", HERE / "ch06_dose_depth.py")
dd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dd)

HX, HY, HZ = 0.050, 0.113, 0.183
# panel masses kg (tcs.yaml) and face areas m^2
PANELS = {"px": (0.42, 0.226 * 0.366), "mx": (0.42, 0.226 * 0.366),
          "py": (0.19, 0.100 * 0.366), "my": (0.19, 0.100 * 0.366),
          "pz": (0.12, 0.100 * 0.226), "mz": (0.15, 0.100 * 0.226)}
# internal boxes: name, mass kg, (xmin,xmax), (ymin,ymax), (zmin,zmax)  [ASSUMPTION layout]
BOXES = [
    ("payload (imager)", 1.10, (-0.045, 0.045), (-0.050, 0.050), (-0.183, -0.083)),
    ("AOCS (wheels, MTQ)", 0.90, (-0.045, 0.045), (-0.050, 0.050), (-0.083, -0.043)),
    ("propulsion + propellant", 1.55, (-0.050, -0.020), (-0.100, 0.100), (-0.050, 0.050)),
    ("battery (BPX)", 0.50, (-0.0465, 0.0465), (-0.043, 0.043), (0.040, 0.081)),
    ("TT&C", 0.30, (-0.045, 0.045), (-0.045, 0.045), (0.120, 0.150)),
]


def fib_dirs(n):
    i = np.arange(n) + 0.5
    phi = np.arccos(1 - 2 * i / n)
    th = np.pi * (1 + 5**0.5) * i
    return np.c_[np.cos(th) * np.sin(phi), np.sin(th) * np.sin(phi), np.cos(phi)]


def box_chord(p, d, lo, hi):
    with np.errstate(divide="ignore", invalid="ignore"):
        t1 = (lo - p) / d
        t2 = (hi - p) / d
    tmin = np.nanmax(np.minimum(t1, t2), axis=1)
    tmax = np.nanmin(np.maximum(t1, t2), axis=1)
    tmin = np.maximum(tmin, 0)
    return np.clip(tmax - tmin, 0, None)


def areal_density(p, dirs, with_boxes=True):
    # exit face of the bus
    with np.errstate(divide="ignore"):
        tx = np.where(dirs[:, 0] != 0, (np.sign(dirs[:, 0]) * HX - p[0]) / dirs[:, 0], np.inf)
        ty = np.where(dirs[:, 1] != 0, (np.sign(dirs[:, 1]) * HY - p[1]) / dirs[:, 1], np.inf)
        tz = np.where(dirs[:, 2] != 0, (np.sign(dirs[:, 2]) * HZ - p[2]) / dirs[:, 2], np.inf)
    T = np.c_[tx, ty, tz]
    k = np.argmin(T, axis=1)
    face_sig = {}
    for nm, (m, a) in PANELS.items():
        face_sig[nm] = m / a * 0.1        # kg/m^2 -> g/cm^2
    sig = np.empty(len(dirs))
    names = np.empty(len(dirs), dtype=object)
    for j in range(len(dirs)):
        ax = k[j]
        s = dirs[j, ax]
        nm = ("p" if s > 0 else "m") + "xyz"[ax]
        sig[j] = face_sig[nm] / abs(s)
        names[j] = nm
    if with_boxes:
        for _, m, xr, yr, zr in BOXES:
            lo = np.array([xr[0], yr[0], zr[0]])
            hi = np.array([xr[1], yr[1], zr[1]])
            rho = m / np.prod(hi - lo) / 1000.0        # g/cm^3
            L = box_chord(p, dirs, lo, hi) * 100.0     # cm
            sig += rho * L
    return sig, names, face_sig


def main():
    N = 10000
    dirs = fib_dirs(N)
    p = np.array([0.0, 0.0, 0.0])
    sig, names, face_sig = areal_density(p, dirs)
    sig_w, _, _ = areal_density(p, dirs, with_boxes=False)
    d = json.loads((HERE / "ch06_dose_depth.out.json").read_text())
    res = {"face_sigma_g_cm2": face_sig,
           "face_mm_al": {k: v / 0.270 for k, v in face_sig.items()},
           "box_density_g_cm3": {b[0]: b[1] / np.prod([b[2][1] - b[2][0], b[3][1] - b[3][0], b[4][1] - b[4][0]]) / 1000 for b in BOXES},
           "modelled_mass_kg": sum(v[0] for v in PANELS.values()) + sum(b[1] for b in BOXES),
           "n_rays": N}
    for case in ("3yr_0.95", "2yr_0.95", "3yr_0.9"):
        xg = np.array(d[case]["grid_mm"]) / 10 * 2.70
        Dg = np.array(d[case]["grid_total"])
        D = np.exp(np.interp(np.log(sig), np.log(xg), np.log(Dg)))
        Dw = np.exp(np.interp(np.log(sig_w), np.log(xg), np.log(Dg)))
        res[case] = {"sector_dose_rad": float(D.mean()), "walls_only_rad": float(Dw.mean()),
                     "sphere_at_min_rad": float(np.exp(np.interp(np.log(sig.min()), np.log(xg), np.log(Dg)))),
                     "sphere_at_2.5mm_rad": float(np.exp(np.interp(np.log(0.675), np.log(xg), np.log(Dg))))}
        # rays below 2.5 mm Al-eq and their dose share
        low = sig < 0.675
        res[case]["frac_rays_below_2.5mm"] = float(low.mean())
        res[case]["dose_share_from_those"] = float(D[low].sum() / D.sum())
        # dose share by exit face
        res[case]["share_by_face"] = {nm: float(D[names == nm].sum() / D.sum()) for nm in PANELS}
    # convergence: 1800 rays
    d18 = fib_dirs(1800)
    s18, _, _ = areal_density(p, d18)
    xg = np.array(d["3yr_0.95"]["grid_mm"]) / 10 * 2.70
    Dg = np.array(d["3yr_0.95"]["grid_total"])
    res["sector_1800_rays_rad"] = float(np.exp(np.interp(np.log(s18), np.log(xg), np.log(Dg))).mean())
    res["sigma_min_g_cm2"] = float(sig.min())
    res["sigma_min_mm_al"] = float(sig.min() / 0.270)
    res["sigma_median_mm_al"] = float(np.median(sig) / 0.270)
    res["sigma_pctl"] = {q: float(np.percentile(sig, q) / 0.270) for q in (5, 25, 50, 75, 95)}
    # mass to raise every face to 2.5 mm Al-eq (0.675 g/cm^2) where below
    add = {nm: max(0.0, 0.675 - face_sig[nm]) * 10 * PANELS[nm][1] for nm in PANELS}   # kg
    res["mass_to_2.5mm_all_faces_kg"] = add
    res["mass_to_2.5mm_total_kg"] = float(sum(add.values()))
    # RDM: required rating for RDM 2 on the 3-year sector dose
    D3 = res["3yr_0.95"]["sector_dose_rad"]
    res["rating_for_RDM2_krad"] = 2 * D3 / 1000
    res["RDM_vs"] = {r: r * 1000 / D3 for r in (10, 20, 50, 100, 300)}
    # Option B: Al enclosure round the OBC stack (96 x 90 x 60 mm board volume) that
    # brings the minimum path to 2.5 mm Al-eq: extra 0.675 - sigma_min, added to every
    # ray as a lower bound on the extra path (normal incidence).
    extra = 0.675 - sig.min()
    area = 2 * (0.096 * 0.090 + 0.096 * 0.060 + 0.090 * 0.060)
    D_enc = np.exp(np.interp(np.log(sig + extra), np.log(xg), np.log(Dg)))
    res["enclosure"] = {"extra_g_cm2": float(extra), "extra_mm_al": float(extra / 0.270),
                        "area_m2": area, "mass_kg": float(extra * 10 * area),
                        "dose_3yr_95_rad": float(D_enc.mean())}
    # Option A dose: every face raised to 0.675 g/cm^2
    face_new = {k: max(v, 0.675) for k, v in face_sig.items()}
    sigA = sig.copy()
    for j, nm in enumerate(names):
        ax = "xyz".index(nm[1])
        sigA[j] += (face_new[nm] - face_sig[nm]) / abs(dirs[j, ax])
    res["optionA_dose_3yr_95_rad"] = float(np.exp(np.interp(np.log(sigA), np.log(xg), np.log(Dg))).mean())
    (HERE / "ch06_sector.out.json").write_text(json.dumps(res, indent=1))
    np.save(HERE / "data" / "ch06_sector_sigma.npy", np.c_[dirs, sig])
    for k, v in res.items():
        print(k, v)


if __name__ == "__main__":
    main()
