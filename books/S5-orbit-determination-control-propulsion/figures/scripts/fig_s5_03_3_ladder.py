#!/usr/bin/env python3
"""Figure 3.3: perturbing accelerations against altitude for EOSAT-1's area-to-mass ratios.

Gravity terms: RMS over a circular orbit at i = 97.39 deg (analysis/ch03_forces.acc_zonal);
third body: tidal maximum 2 mu_b r / d^3 at mean distances; SRP: cannonball,
A = 0.34 m^2, C_R = 1.5, m = 12.4 kg (aocs.yaml); drag: band between NRLMSIS 2.1
global-mean densities at F10.7 = 70 and 200 (analysis/ch03_density.py), B = 77.9 kg/m^2
(prop.yaml), dashed line for B = 21 kg/m^2 (geometry-based, NUMBERS consistency item 1).
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # noqa: E401
from s5_fig_ch01_04_common import apply_style, COLORS, plt, save
import math
import numpy as np
import ch02_astro as A
import ch03_forces as Fz
import ch03_density as D


def rms_zonal(r, which):
    i = math.radians(97.39)
    us = np.linspace(0, 2 * math.pi, 73)[:-1]
    vals = []
    for u in us:
        p = r * np.array([math.cos(u), math.sin(u) * math.cos(i), math.sin(u) * math.sin(i)])
        vals.append(np.linalg.norm(Fz.acc_zonal(p, *which)) * 1e3)
    return math.sqrt(np.mean(np.square(vals)))


def main():
    apply_style()
    h = np.arange(300, 1501, 20.0)
    r = A.RE + h
    j2 = [rms_zonal(x, (True, False, False)) for x in r]
    j3 = [rms_zonal(x, (False, True, False)) for x in r]
    j4 = [rms_zonal(x, (False, False, True)) for x in r]
    sun = 2 * Fz.MU_SUN * r / Fz.AU_KM**3 * 1e3
    moon = 2 * Fz.MU_MOON * r / 384400.0**3 * 1e3
    srp = np.full_like(h, Fz.P_SUN_1AU * 1.5 * 0.34 / 12.4)
    v = np.sqrt(A.MU / r) * 1e3
    lo = D.global_mean_density(h, 70.0); hi = D.global_mean_density(h, 200.0)
    mid = D.global_mean_density(h, 140.0)
    fig, ax = plt.subplots(figsize=(8, 5.5))
    ax.semilogy(h, j2, color=COLORS["accent"], label="$J_2$ (orbit RMS)")
    ax.semilogy(h, j3, color=COLORS["accent_6"], label="$J_3$")
    ax.semilogy(h, j4, color=COLORS["accent_4"], label="$J_4$")
    ax.fill_between(h, lo * v**2 / (2 * 77.9), hi * v**2 / (2 * 77.9), color=COLORS["accent_2"], alpha=0.25,
                    label="drag, $B$ = 77.9 kg/m², F10.7 70–200")
    ax.semilogy(h, mid * v**2 / (2 * 21.0), color=COLORS["accent_2"], ls="--", lw=1.2,
                label="drag, $B$ = 21 kg/m², F10.7 140")
    ax.semilogy(h, srp, color=COLORS["accent_5"], label="SRP (sunlit)")
    ax.semilogy(h, moon, color=COLORS["grey"], label="Moon (tidal max)")
    ax.semilogy(h, sun, color=COLORS["ink"], ls=":", label="Sun (tidal max)")
    ax.axvline(513, color=COLORS["grey"], lw=0.8)
    ax.text(518, 2e-2, "EOSAT-1", fontsize=8, color=COLORS["grey"])
    ax.set_xlabel("Altitude above equatorial radius (km)"); ax.set_ylabel("Acceleration (m/s²)")
    ax.set_ylim(1e-10, 1e-1); ax.set_xlim(300, 1500)
    ax.legend(fontsize=7.5, ncol=2, loc="lower left")
    save(fig, "fig_s5_03_3_ladder")


if __name__ == "__main__":
    main()
