#!/usr/bin/env python3
"""S5 Ch 3 numbers: position error after 1 day (and 3 days) from omitting each force.

Reference model: J2+J3+J4, drag (design density 6.45e-13 kg/m^3 at 513 km from
prop.yaml, scale height from NRLMSIS 2.1 global mean at F10.7 = 140 between 480
and 540 km, co-rotating atmosphere, B = 77.9 kg/m^2), cannonball SRP (A = 0.34 m^2,
C_R = 1.5 from aocs.yaml), Sun and Moon. Each variant drops one term; the error is
the RIC (radial, in-track, cross-track) difference from the reference.
Check: in-track error from omitting drag compared with the closed form
dy = (3/4) (a_D) t^2 * ... -> dy = 3/2 * a_D * t^2 (along-track drift of a decaying orbit:
in-track lag grows as (3/2) a_D t^2 for a tangential deceleration a_D), and the
equivalent "0.5 a t^2" intuition is shown to be wrong by a factor 3.
Run: python3 -I ch03_force_model_errors.py   (writes ch03_force_model_errors.json)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ch02_astro as A  # noqa: E402
import ch03_forces as Fz  # noqa: E402

try:
    import ch03_density as D
    H = D.scale_height(480, 540, 140)
except ImportError:
    H = 64.69          # value printed by ch03_density.py on 2026-12-01


def ric(r_ref, v_ref, dr):
    R = r_ref / np.linalg.norm(r_ref)
    Cn = np.cross(r_ref, v_ref); Cn /= np.linalg.norm(Cn)
    I = np.cross(Cn, R)
    return np.array([dr @ R, dr @ I, dr @ Cn])


def main():
    cfg = A.load_cfg(); sat = A.satrec(cfg); t0 = A.epoch(cfg)
    r, v = A.teme_state(sat, t0)
    y0 = np.concatenate([r, v])
    # the design density is applied at the orbit's own mean radius (6873.4 km from
    # ch01_baseline), i.e. h0 = mean |r| - R_E, so that the reference drag equals the
    # prop.yaml design case on average (prop.yaml labels that radius "513 km")
    h0 = json.loads((HERE / "ch01_baseline.json").read_text())["r_mean_km"] - A.RE
    days = 3.0
    te = np.array([86400.0, 3 * 86400.0])
    full = dict(j2=True, j3=True, j4=True, drag=True, srp=True, sun=True, moon=True)
    ref = Fz.propagate(Fz.Model(t0=t0, days=days + 1, H=H, h0=h0, **full), y0, te[-1], t_eval=te)
    out = {"scale_height_km": H, "rho0": 6.45e-13, "h0_km": h0}
    for drop in ("j2", "j3", "j4", "drag", "srp", "sun", "moon"):
        kw = dict(full); kw[drop] = False
        s = Fz.propagate(Fz.Model(t0=t0, days=days + 1, H=H, h0=h0, **kw), y0, te[-1], t_eval=te)
        for k, lab in enumerate(("1d", "3d")):
            d = ric(ref.y[:3, k], ref.y[3:, k], s.y[:3, k] - ref.y[:3, k]) * 1e3   # m
            out[f"omit_{drop}_{lab}_RIC_m"] = d.tolist()
            out[f"omit_{drop}_{lab}_norm_m"] = float(np.linalg.norm(d))
    # closed-form in-track lag from drag: 3/2 a_D t^2
    vv = math.sqrt(A.MU / (A.RE + 513.0)) * 1e3
    aD = 6.45e-13 * vv**2 / (2 * 77.9)
    for lab, t in (("1d", 86400.0), ("3d", 3 * 86400.0)):
        out[f"drag_lag_closed_{lab}_m"] = 1.5 * aD * t**2
    txt = json.dumps(out, indent=2)
    print(txt)
    (HERE / "ch03_force_model_errors.json").write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    main()
