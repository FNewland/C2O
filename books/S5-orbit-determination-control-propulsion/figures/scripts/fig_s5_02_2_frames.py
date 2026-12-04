#!/usr/bin/env python3
"""Figure 2.2: the frames of Ch 2 (schematic). Left: inertial (GCRF/TEME) and Earth-fixed
(ITRF) axes, related by the Earth rotation angle about the pole; right: the local
orbital frames RSW (radial, along-track, cross-track) and LVLH on a near-circular orbit.
No data; geometry drawn from the definitions in the text.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # noqa: E401
from s5_fig_ch01_04_common import apply_style, COLORS, plt, save
import numpy as np
from matplotlib.patches import Arc, Circle


def arrow(ax, p0, d, c, lab, off=(0.04, 0.04), fs=9):
    ax.annotate("", xy=(p0[0] + d[0], p0[1] + d[1]), xytext=p0,
                arrowprops=dict(arrowstyle="-|>", color=c, lw=1.6))
    ax.text(p0[0] + d[0] + off[0], p0[1] + d[1] + off[1], lab, color=c, fontsize=fs)


def main():
    apply_style()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 5))
    for a in (a1, a2):
        a.set_aspect("equal"); a.axis("off")
    # left: oblique view, z up
    a1.set_xlim(-1.4, 1.5); a1.set_ylim(-1.2, 1.5)
    a1.add_patch(Circle((0, 0), 0.6, fc=COLORS["band"], ec=COLORS["grey"]))
    t = np.linspace(0, 2 * np.pi, 200)
    a1.plot(0.6 * np.cos(t), 0.18 * np.sin(t), color=COLORS["grey"], lw=0.8)
    o = (0, 0)
    arrow(a1, o, (0, 1.2), COLORS["ink"], "$z$ (CIP / TEME pole)", (-0.35, 0.05))
    arrow(a1, o, (-0.75, -0.55), COLORS["accent"], "$x_{GCRF}$ (vernal equinox)", (-0.55, -0.12))
    arrow(a1, o, (1.05, -0.12), COLORS["accent"], "$y_{GCRF}$", (0.02, -0.08))
    ang = np.radians(35)
    arrow(a1, o, (-0.75 * np.cos(ang) + 0.9 * np.sin(ang) * 0.6, -0.55 * np.cos(ang) + 0.05), COLORS["accent_2"],
          "$x_{ITRF}$ (Greenwich)", (0.03, -0.12))
    a1.add_patch(Arc((0, 0), 0.9, 0.5, theta1=200, theta2=240, color=COLORS["accent_2"], lw=1.2))
    a1.text(-1.35, -0.25, r"$\theta$ (GMST or ERA)", color=COLORS["accent_2"], fontsize=9)
    a1.text(-1.35, 1.35, "Inertial and Earth-fixed axes", fontsize=10, weight="bold")
    a1.text(-1.35, -1.12, "TEME → ITRF: rotate by GMST82 about z, then polar motion\n"
            "GCRF → ITRF: precession-nutation, Earth rotation angle, polar motion", fontsize=7.5,
            color=COLORS["grey"])
    # right: orbit seen from orbit normal
    a2.set_xlim(-1.5, 1.6); a2.set_ylim(-1.3, 1.5)
    a2.add_patch(Circle((0, 0), 0.45, fc=COLORS["band"], ec=COLORS["grey"]))
    a2.plot(1.0 * np.cos(t), 1.0 * np.sin(t), color=COLORS["accent"], lw=1.0)
    u = np.radians(40)
    p = (np.cos(u), np.sin(u))
    a2.plot(*p, "o", color=COLORS["ink"])
    rhat = np.array(p); shat = np.array([-np.sin(u), np.cos(u)])
    arrow(a2, p, 0.45 * rhat, COLORS["accent_2"], "R (radial)", (0.02, 0.02))
    arrow(a2, p, 0.45 * shat, COLORS["accent_3"], "S (along-track,\nnear velocity)", (-0.6, 0.06))
    a2.plot(p[0] - 0.02, p[1] - 0.17, marker="$\\odot$", ms=14, color=COLORS["accent_4"])
    a2.text(p[0] + 0.2, p[1] - 0.45, "W (orbit normal,\nout of page)", color=COLORS["accent_4"], fontsize=8)
    arrow(a2, (-1.35, 0.75), (0.0, -0.4), COLORS["accent_2"], "LVLH: $z$ = nadir (−R)", (0.05, -0.05), 8)
    arrow(a2, (-1.35, 0.75), (0.4, 0.0), COLORS["accent_3"], "$x$ ≈ S", (0.02, 0.02), 8)
    a2.text(-1.45, 1.35, "Local orbital frames", fontsize=10, weight="bold")
    a2.text(-1.45, -1.22, "RSW is also written RIC (radial, in-track, cross-track).\n"
            "EOSAT-1 body frame in NOMINAL: +X ≈ S, +Y = W, +Z = R (zenith).", fontsize=7.5, color=COLORS["grey"])
    save(fig, "fig_s5_02_2_frames")


if __name__ == "__main__":
    main()
