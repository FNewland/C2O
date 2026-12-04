#!/usr/bin/env python3
"""Fig 8.2 -- EOSAT-1 lumped model schematic (X model of WE 8.1)."""
import matplotlib.patches as P
from _style_ch05_08 import plt, C, data, save

d = data("ch08_dynamics")["WE8.1"]
z = [-183, -122, -61, 0, 61, 122, 183]
fig, ax = plt.subplots(figsize=(7.4, 3.6))
ax.plot(z, [0] * 7, color=C["blue"], lw=3)
for zi in z[1:-1]:
    ax.plot(zi, 0, "o", color=C["black"], ms=6)
for zi in (z[0], z[-1]):
    ax.add_patch(P.Rectangle((zi - (8 if zi < 0 else 0), -18), 8, 36, fc="none", ec=C["black"], hatch="////"))
def osc(zb, h, name, f, col, side=1):
    ax.plot([zb, zb], [0, side * h * 0.45], color=C["grey"], lw=1)
    ax.plot([zb, zb + 4, zb - 4, zb + 4, zb - 4, zb], [side * h * 0.45, side * h * 0.52, side * h * 0.59, side * h * 0.66, side * h * 0.73, side * h * 0.8], color=C["grey"], lw=1)
    ax.add_patch(P.Rectangle((zb - 14, side * h * 0.8 - (0 if side > 0 else 12)), 28, 12, fc=col, ec=C["black"]))
    ax.text(zb, side * h * 0.8 + (16 if side > 0 else -20), f"{name}\n{f:.0f} Hz", ha="center", fontsize=7.5, va="bottom" if side > 0 else "top")
osc(0, 70, "wings (2 x 1.07 kg)", d["f_wing"], C["orange"])
osc(-95, 70, "imager 1.10 kg", d["f_imager"], C["green"], side=-1)
osc(52, 70, "prop. module 1.55 kg", d["f_prop"], C["purple"], side=-1)
ax.text(-115, 14, "Timoshenko box beam, 6 elements (EI, GA from Ch. 5);\nother masses lumped at the 1U nodes", ha="center", fontsize=7.5)
ax.text(-183, -30, "rail end\n(-Z)", ha="center", fontsize=7.5, va="top"); ax.text(183, -30, "rail end\n(+Z)", ha="center", fontsize=7.5, va="top")
ax.set_xlabel("body Z (mm)")
ax.set_xlim(-210, 210); ax.set_ylim(-95, 100); ax.set_yticks([])
ax.spines["left"].set_visible(False)
save(fig, "fig_s1_08_2_lumped_model")
