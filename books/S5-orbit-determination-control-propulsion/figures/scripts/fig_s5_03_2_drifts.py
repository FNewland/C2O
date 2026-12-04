#!/usr/bin/env python3
"""Figure 3.2: EOSAT-1 node drift relative to the mean Sun and inclination change over
30 days for three force models (J2 only; J2-J4; J2-J4 + drag + SRP + Sun + Moon).

Cowell integration from the SGP4 state at T-0 (analysis/ch03_forces.py), orbit-averaged
osculating elements. Drag: design density 6.45e-13 kg/m^3 at the orbit's mean radius,
NRLMSIS scale height (as ch03_force_model_errors.py). Runtime about 3 minutes.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # noqa: E401
from s5_fig_ch01_04_common import apply_style, COLORS, plt, save, VOL
import json
import math
import numpy as np
import ch02_astro as A
import ch03_forces as Fz


def main():
    apply_style()
    cfg = A.load_cfg(); sat = A.satrec(cfg); t0 = A.epoch(cfg)
    r, v = A.teme_state(sat, t0)
    y0 = np.concatenate([r, v]); T = 86400 / 15.24
    fe = json.loads((VOL / "analysis" / "ch03_force_model_errors.json").read_text())
    days = 30
    te = np.arange(0, days * 86400, 60.0)
    models = [("$J_2$ only", dict(j2=True), COLORS["accent_2"]),
              ("$J_2$–$J_4$", dict(j2=True, j3=True, j4=True), COLORS["accent"]),
              ("$J_2$–$J_4$ + drag + SRP + Sun + Moon", dict(j2=True, j3=True, j4=True, drag=True, srp=True,
                                                           sun=True, moon=True), COLORS["accent_3"])]
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(8, 6.2), sharex=True)
    for lab, kw, c in models:
        sol = Fz.propagate(Fz.Model(t0=t0, days=days + 1, H=fe["scale_height_km"], h0=fe["h0_km"], **kw),
                           y0, te[-1], t_eval=te, rtol=1e-10, atol=1e-9)
        W = Fz.raan_series(sol.y)
        h = np.cross(sol.y[:3].T, sol.y[3:].T)
        inc = np.arccos(h[:, 2] / np.linalg.norm(h, axis=1))
        tm, Wm = Fz.orbit_mean(W, sol.t, T)
        _, im = Fz.orbit_mean(inc, sol.t, T)
        off = np.degrees(Wm - Wm[0] - A.SUN_RATE * (tm - tm[0]))
        a1.plot(tm / 86400, off, color=c, label=lab)
        a2.plot(tm / 86400, np.degrees(im - im[0]) * 1e3, color=c, label=lab)
    a1.set_ylabel("Node minus mean Sun (deg)"); a1.legend(fontsize=8)
    a2.set_ylabel(r"Inclination change ($10^{-3}$ deg)"); a2.set_xlabel("Days from T-0")
    save(fig, "fig_s5_03_2_drifts")


if __name__ == "__main__":
    main()
