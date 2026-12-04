"""Fig 12.1 -- SAR geometry (schematic). Left: cross-track view with look angle,
incidence angle, slant range, elevation beam and swath. Right: along-track view
of the synthetic aperture formed as the real beam sweeps over a point target."""
from figstyle_ch09_12 import apply_style, save, C, GREY, INK
import matplotlib.pyplot as plt
import numpy as np

apply_style()
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.3))
# cross-track
a1.plot([-0.2, 2.2], [0, 0], color=INK, lw=1)
a1.fill_between([-0.2, 2.2], 0, -0.12, color="#dfe6ee", lw=0)
s = (0.0, 1.6)
a1.plot(*s, "o", color=INK); a1.text(0.05, 1.65, "SAR", fontsize=7.5)
a1.plot([0, 0], [0, 1.6], color=GREY, lw=0.7, ls=":"); a1.text(0.03, 0.15, "nadir", fontsize=7, color=GREY)
near, far = 0.85, 1.55
for x in (near, far):
    a1.plot([0, x], [1.6, 0], color=C[0], lw=0.9)
mid = (near + far) / 2
a1.plot([0, mid], [1.6, 0], color=C[1], lw=1.3, ls="--")
a1.text(mid * 0.45 + 0.08, 0.85, "slant range $R$", fontsize=7, color=C[1], rotation=-56)
a1.plot([near, far], [0.01, 0.01], color=C[2], lw=4, solid_capstyle="butt")
a1.text(mid, -0.09, "swath", fontsize=7, ha="center", color=C[2])
a1.text(0.05, 1.25, r"look angle $\theta_l$", fontsize=7)
a1.plot([mid, mid], [0, 0.45], color=GREY, lw=0.7, ls=":")
a1.text(mid + 0.03, 0.3, r"incidence $\theta_i$", fontsize=7)
a1.set_xlim(-0.25, 2.25); a1.set_ylim(-0.15, 1.8); a1.set_aspect("equal"); a1.axis("off")
a1.set_title("cross-track", fontsize=8)
# along-track
a2.plot([-1.3, 1.3], [1.2, 1.2], color=INK, lw=0.8)
for xp, lab in ((-0.8, "A"), (0.8, "B")):
    a2.plot(xp, 1.2, "o", color=INK, ms=4)
    a2.fill([xp, xp - 0.8, xp + 0.8], [1.2, 0, 0], color=C[0], alpha=0.12, lw=0)
    a2.plot([xp, 0], [1.2, 0.0], color=C[0], lw=0.8)
    a2.text(xp, 1.27, f"position {lab}", fontsize=7, ha="center")
a2.plot(0, 0, "*", color=C[1], ms=9); a2.text(0.05, -0.1, "point target", fontsize=7)
a2.annotate("", xy=(0.8, 1.42), xytext=(-0.8, 1.42), arrowprops=dict(arrowstyle="<->", color=C[2]))
a2.text(0, 1.48, r"synthetic aperture $L_{sa} = \lambda R / L$", fontsize=7, ha="center", color=C[2])
a2.annotate("", xy=(1.25, 1.1), xytext=(0.95, 1.1), arrowprops=dict(arrowstyle="->", color=INK))
a2.text(0.95, 1.0, "velocity", fontsize=7)
a2.plot([-1.3, 1.3], [0, 0], color=INK, lw=1)
a2.set_xlim(-1.4, 1.4); a2.set_ylim(-0.2, 1.65); a2.axis("off")
a2.set_title("along-track", fontsize=8)
fig.tight_layout()
save(fig, "fig_P2_12_1_sar_geometry")
