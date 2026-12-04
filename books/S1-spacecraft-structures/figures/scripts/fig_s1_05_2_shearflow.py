#!/usr/bin/env python3
"""Fig 5.2 -- shear flow in an equal angle and a channel under a vertical shear V (thin-walled theory)."""
import numpy as np
from _style_ch05_08 import plt, C, save

fig, axs = plt.subplots(1, 2, figsize=(7.5, 3.4))
# Channel: centreline web h, flanges b; q in flange linear, in web parabolic (V = 1, t = 1)
h, b = 18.5, 9.25
I = h ** 3 / 12 + 2 * b * (h / 2) ** 2
s = np.linspace(0, b, 50)
qf = s * h / 2 / I
yw = np.linspace(-h / 2, h / 2, 80)
qw = (b * h / 2 + (h / 2) ** 2 / 2 - yw ** 2 / 2) / I
sc = 25
ax = axs[0]
ax.plot([b, 0, 0, b], [h / 2, h / 2, -h / 2, -h / 2], color=C["black"], lw=2)
ax.fill_between(b - s, h / 2, h / 2 + sc * qf, color=C["sky"], alpha=0.6, lw=0)
ax.fill_between(b - s, -h / 2, -h / 2 - sc * qf, color=C["sky"], alpha=0.6, lw=0)
ax.fill_betweenx(yw, 0, -sc * qw, color=C["blue"], alpha=0.5, lw=0)
e = 3 * b ** 2 / (h + 6 * b)
ax.plot(-e, 0, "o", color=C["red"]); ax.text(-e - 1, 1.2, "shear\ncentre", fontsize=7.5, ha="right", color=C["red"])
ax.annotate("", xy=(-12, -6), xytext=(-12, 6), arrowprops=dict(arrowstyle="->", color=C["black"]))
ax.text(-12.6, 0, "V", ha="right", va="center")
ax.set_title("Channel: q linear in flanges, parabolic in web", fontsize=9)
ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(-16, 12); ax.set_ylim(-14, 14)
# Equal angle under V parallel to one leg (principal-axis coupling ignored for display): q along each leg
ax = axs[1]
bL = 7.5
ax.plot([bL, 0, 0], [0, 0, bL], color=C["black"], lw=2)
s = np.linspace(0, bL, 60)
q = (s * (bL - s / 2))
q = q / q.max()
ax.fill_between(bL - s, 0, -2.0 * q[::-1][::-1], color=C["sky"], alpha=0.6, lw=0)
ax.fill_betweenx(bL - s, 0, -2.0 * q, color=C["blue"], alpha=0.5, lw=0)
ax.plot(0, 0, "o", color=C["red"]); ax.text(0.4, 0.4, "shear centre at the heel", fontsize=7.5, color=C["red"])
ax.set_title("Angle: both legs meet at the heel, shear centre there", fontsize=9)
ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(-4, 9); ax.set_ylim(-3.5, 9)
save(fig, "fig_s1_05_2_shearflow")
