#!/usr/bin/env python3
"""Figure 3.1: perturbing acceleration resolved in RSW and the element each component
changes most (schematic of the Gauss variational equations; no data)."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # noqa: E401
from s5_fig_ch01_04_common import apply_style, COLORS, plt, save
import numpy as np
from matplotlib.patches import Circle


def main():
    apply_style()
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(-1.3, 2.9); ax.set_ylim(-1.2, 1.25)
    t = np.linspace(0, 2 * np.pi, 300)
    ax.add_patch(Circle((0, 0), 0.4, fc=COLORS["band"], ec=COLORS["grey"]))
    ax.plot(np.cos(t), 0.95 * np.sin(t), color=COLORS["accent"], lw=1)
    u = np.radians(55); p = np.array([np.cos(u), 0.95 * np.sin(u)])
    ax.plot(*p, "o", color=COLORS["ink"])
    R = p / np.linalg.norm(p); S = np.array([-R[1], R[0]])
    for d, c, lab, off in ((0.5 * R, COLORS["accent_2"], "$f_R$", (0.03, 0.0)),
                           (0.5 * S, COLORS["accent_3"], "$f_S$", (-0.12, 0.04))):
        ax.annotate("", xy=p + d, xytext=p, arrowprops=dict(arrowstyle="-|>", color=c, lw=1.8))
        ax.text(*(p + d + np.array(off)), lab, color=c, fontsize=12)
    ax.plot(p[0] + 0.12, p[1] - 0.12, marker="$\\odot$", ms=13, color=COLORS["accent_4"])
    ax.text(p[0] + 0.22, p[1] - 0.2, "$f_W$", color=COLORS["accent_4"], fontsize=12)
    ax.text(-0.2, -0.06, "Earth", fontsize=8, color=COLORS["grey"])
    rows = [("$f_S$ (along-track)", "a, e, ω, M: energy; e and perigee", COLORS["accent_3"]),
            ("$f_R$ (radial)", "e, ω, M: shape and timing; no secular a", COLORS["accent_2"]),
            ("$f_W$ (cross-track)", "i (cos u), Ω (sin u): orbit plane", COLORS["accent_4"])]
    for k, (a, b, c) in enumerate(rows):
        y = 0.75 - 0.55 * k
        ax.text(1.35, y, a, color=c, fontsize=11, weight="bold")
        ax.text(1.35, y - 0.2, b, fontsize=9)
    save(fig, "fig_s5_03_1_rsw_gauss")


if __name__ == "__main__":
    main()
