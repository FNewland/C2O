"""Figure 2.1: schematic noon-midnight cross-section of the magnetosphere: centred-dipole
field lines r = L cos^2(lat) for L = 1.2-10, with regions labelled (not to scale beyond
about 10 R_E; magnetopause and tail drawn schematically)."""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from style_d3_ch01_04 import apply_style, save, C

apply_style()
fig, ax = plt.subplots(figsize=(7.2, 4.2))
lam = np.linspace(-np.pi / 2, np.pi / 2, 400)
for L in (1.2, 1.5, 2, 2.5, 3, 4, 5, 6.6, 8, 10):
    r = L * np.cos(lam) ** 2
    m = r >= 1
    for sgn in (1, -1):
        ax.plot(sgn * r[m] * np.cos(lam[m]), r[m] * np.sin(lam[m]), color=C["grey"], lw=0.6)
# belts as shaded lobes
for L0, L1, col, lab in ((1.2, 2.0, C["orange"], "inner belt\n(protons)"),
                         (3.0, 6.0, C["blue"], "outer belt\n(electrons)")):
    for L in np.linspace(L0, L1, 25):
        r = L * np.cos(lam) ** 2; m = (r >= 1) & (np.abs(lam) < np.radians(35))
        for sgn in (1, -1):
            ax.plot(sgn * r[m] * np.cos(lam[m]), r[m] * np.sin(lam[m]), color=col, lw=2.2, alpha=0.08)
ax.add_patch(Circle((0, 0), 1, fc="#d9d9d9", ec=C["ink"], lw=0.8, zorder=5))
ax.add_patch(Circle((0, 0), 1 + 513 / 6371, fc="none", ec=C["green"], lw=1.0, ls="--", zorder=6))
# magnetopause (schematic) on the dayside (left, Sun to the left) and tail
th = np.linspace(-np.pi / 2.2, np.pi / 2.2, 200)
ax.plot(-10 * np.cos(th) / (1 + 0.0 * th) ** 0.5, 10 * np.sin(th) * 1.3, color=C["ink"], lw=1.0)
ax.plot([2, 15], [12.9, 13.5], color=C["ink"], lw=1.0); ax.plot([2, 15], [-12.9, -13.5], color=C["ink"], lw=1.0)
ax.plot([4, 15], [0, 0], color=C["purple"], lw=2.0, alpha=0.5)
txt = dict(fontsize=7.5, ha="center")
ax.text(-1.6, 0.0, "1.6", **txt) if False else None
ax.text(-12.2, 0, "Sun →\nsolar wind", fontsize=8, ha="center", va="center", rotation=0)
ax.text(-10.4, 9.5, "magnetopause\n(~10 $R_E$ subsolar)", fontsize=7.5, ha="left")
ax.text(9.5, 0.6, "plasma sheet\n(tail)", color=C["purple"], **txt)
ax.text(0, 2.35, "inner belt", color=C["orange"], **txt)
ax.text(0, 5.5, "outer belt", color=C["blue"], **txt)
ax.text(-3.2, -2.6, "plasmasphere\n(cold, dense)", **txt)
ax.annotate("polar cap: field lines\nstretched into the tail", xy=(-0.15, 1.0), xytext=(-7.5, 5.6),
            fontsize=7.5, arrowprops=dict(arrowstyle="->", lw=0.7))
ax.annotate("EOSAT-1 orbit\n(513 km, to scale)", xy=(0.75, -0.8), xytext=(2.6, -4.5), fontsize=7.5,
            arrowprops=dict(arrowstyle="->", lw=0.7, color=C["green"]), color=C["green"])
ax.annotate("auroral oval\n(field lines L ≈ 5–10)", xy=(0.45, 0.93), xytext=(3.6, 8.5), fontsize=7.5,
            arrowprops=dict(arrowstyle="->", lw=0.7))
ax.set_aspect("equal"); ax.set_xlim(-14, 15); ax.set_ylim(-10, 11)
ax.set_xlabel("Distance in noon–midnight plane ($R_E$)"); ax.set_ylabel("($R_E$)")
save(fig, "fig_d3_02_1_magnetosphere")
