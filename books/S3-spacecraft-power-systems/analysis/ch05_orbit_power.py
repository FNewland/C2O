#!/usr/bin/env python3
"""S3 ch. 5 -- orbit-average generation by component (shared by ch. 5, 7, 8).

Closed form and quadrature for the NOMINAL nadir attitude of EOSAT-1 (body
frame of ruling Q4: s = (cos b sin phi, sin b, cos b cos phi), phi = 0 at orbit
noon), with the wing law selectable:

  'track'      SADA tracking, illumination cos(beta)                 (eps_basic)
  'stuck_phys' shaft seized at angle theta, cells on ONE face of each wing, wing
               normal n = (cos th, 0, sin th) (the tracking-branch convention of
               eps_basic._wing_normal for sada_axis = y): illum = cos b max(0, sin(phi + th))
  'stuck_sim'  the simulator's non-tracking branch as coded: n = (-sin th, cos th, 0),
               back-to-back cells, illum_py + illum_my = |n . s|
  'none'       wings not deployed / not producing

Same geometry and K as analysis/00_baseline_check.py (whose numbers it
reproduces: test at the bottom).  Reads beta and eclipse fraction for the two
sizing cases from analysis/out/00_baseline.json.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
eps = yaml.safe_load((REPO / "sim/configs/eosat1/subsystems/eps.yaml").read_text())
sp = eps["solar_panels"]
base = json.loads((HERE / "out" / "00_baseline.json").read_text())

T_MIN = base["H1.period_min"]["value"]
K_BOL = base["H2.K_BOL_W_m2"]["value"]
K_EOL = base["H2.K_EOL_W_m2"]["value"]


def _cases():
    """(beta, f) for the worst-generation and longest-eclipse days, recomputed
    exactly as 00_baseline_check does (same ephemeris), to keep full precision."""
    import importlib.util
    import io
    import contextlib
    spec = importlib.util.spec_from_file_location("b00", HERE / "00_baseline_check.py")
    mod = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)
    return mod.cases, mod


CASES, _B00 = _cases()
BETA_WORST, F_WORST = CASES["worst_beta"]
BETA_ECL, F_ECL = CASES["max_eclipse"]


def gen_numeric(beta_deg, f_ecl, K, wing="track", theta_deg=0.0, area_scale=None, n=7200):
    """Orbit-average generation (W) by quadrature, returned as a dict by component."""
    b = math.radians(beta_deg)
    th = math.radians(theta_deg)
    phi_s = math.pi * (1 - f_ecl)
    a = dict(px=sp["px_area_m2"], mx=sp["mx_area_m2"], py=sp["py_area_m2"],
             my=sp["my_area_m2"], pz=sp["pz_area_m2"],
             wpy=sp["wing_py_area_m2"], wmy=sp["wing_my_area_m2"])
    if area_scale:
        for k, v in area_scale.items():
            a[k] *= v
    acc = {k: 0.0 for k in a}
    for k in range(n):
        phi = -math.pi + 2 * math.pi * (k + 0.5) / n
        if abs(phi) >= phi_s:
            continue
        s = (math.cos(b) * math.sin(phi), math.sin(b), math.cos(b) * math.cos(phi))
        acc["px"] += a["px"] * max(0, s[0])
        acc["mx"] += a["mx"] * max(0, -s[0])
        acc["py"] += a["py"] * max(0, s[1])
        acc["my"] += a["my"] * max(0, -s[1])
        acc["pz"] += a["pz"] * max(0, s[2])
        if wing == "track":
            il = math.sqrt(max(0.0, 1 - s[1] ** 2))
            acc["wpy"] += a["wpy"] * il
            acc["wmy"] += a["wmy"] * il
        elif wing == "stuck_phys":
            il = max(0.0, math.cos(th) * s[0] + math.sin(th) * s[2])
            acc["wpy"] += a["wpy"] * il
            acc["wmy"] += a["wmy"] * il
        elif wing == "stuck_sim":
            d = -math.sin(th) * s[0] + math.cos(th) * s[1]
            acc["wpy"] += a["wpy"] * max(0.0, d)
            acc["wmy"] += a["wmy"] * max(0.0, -d)
    return {k: K * v / n for k, v in acc.items()}


def total(d):
    return sum(d.values())


def gen_closed_track(beta_deg, f_ecl, K, wing_area=None):
    """Closed form, tracking wings (identical to 00_baseline_check.gen_avg)."""
    A_w = (sp["wing_py_area_m2"] + sp["wing_my_area_m2"]) if wing_area is None else wing_area
    b = math.radians(beta_deg)
    phi_s = math.pi * (1 - f_ecl)
    cb, sb = math.cos(b), math.sin(b)
    wings = A_w * cb * (1 - f_ecl)
    side = (sp["py_area_m2"] if sb > 0 else sp["my_area_m2"]) * abs(sb) * (1 - f_ecl)
    zen = sp["pz_area_m2"] * cb * (2 * math.sin(min(phi_s, math.pi / 2))) / (2 * math.pi)
    ram_wake = (sp["px_area_m2"] + sp["mx_area_m2"]) * cb * (1 - math.cos(phi_s)) / (2 * math.pi)
    return K * (wings + side + zen + ram_wake), K * (side + zen + ram_wake)


if __name__ == "__main__":
    for nm, (b, f) in CASES.items():
        for K in (K_BOL, K_EOL):
            g, body = gen_closed_track(b, f, K)
            gn = total(gen_numeric(b, f, K))
            print(f"{nm:12s} beta={b:7.3f} f={f:.4f} K={K:.1f}: closed {g:.3f} W numeric {gn:.3f} W body {body:.3f} W")
