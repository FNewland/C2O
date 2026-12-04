#!/usr/bin/env python3
"""Fig 5.1 -- section properties of typical CubeSat frame members (data: analysis/out/ch05_beams.json)."""
import matplotlib.patches as P
from _style_ch05_08 import plt, C, data, save

d = data("ch05_beams")
fig, axs = plt.subplots(1, 4, figsize=(9.0, 3.0))
fc, ec = "#cfe3f2", C["blue"]

ax = axs[0]  # angle 8.5 x 8.5 x 2
ax.add_patch(P.Polygon([(0, 0), (8.5, 0), (8.5, 2), (2, 2), (2, 8.5), (0, 8.5)], fc=fc, ec=ec))
r = d["rail"]; uc = r["uc"] * 1e3
ax.plot(uc, uc, "+", color=C["red"], ms=9); ax.plot(0, 0, "o", color=C["black"], ms=3)
ax.set_title("Corner rail, angle 8.5 x 8.5 x 2", fontsize=8.5)
ax.text(0.2, -3.8, f"A = {r['A']*1e6:.0f} mm$^2$\n$I_{{min}}$ = {r['Imin']*1e12:.0f} mm$^4$\n$r_{{min}}$ = {r['r_min']*1e3:.2f} mm", fontsize=7.5)
ax.text(0.6, 0.6, "S", fontsize=7, color=C["black"])
ax.set_xlim(-2, 11); ax.set_ylim(-5, 10)

ax = axs[1]  # channel 20 x 10 x 1.5
t = 1.5
ax.add_patch(P.Polygon([(0, 0), (10, 0), (10, t), (t, t), (t, 20 - t), (10, 20 - t), (10, 20), (0, 20)], fc=fc, ec=ec))
ch = d["channel_20x10x1.5"]; e = ch["e"] * 1e3
ax.plot(t / 2 - e, 10, "o", color=C["red"], ms=4)
ax.annotate("", xy=(t / 2 - e, 10), xytext=(t / 2, 10), arrowprops=dict(arrowstyle="<->", color=C["grey"], lw=0.8))
ax.text(t / 2 - e - 0.5, 11.2, f"e = {e:.2f} mm", fontsize=7.5, ha="center")
ax.set_title("Channel 20 x 10 x 1.5", fontsize=8.5)
ax.text(-4, -4.5, f"$I$ = {ch['I']*1e12:.0f} mm$^4$ (centreline)", fontsize=7.5)
ax.set_xlim(-6, 12); ax.set_ylim(-6, 22)

ax = axs[2]  # tube 8 x 1
ax.add_patch(P.Circle((0, 0), 4, fc=fc, ec=ec)); ax.add_patch(P.Circle((0, 0), 3, fc="white", ec=ec))
tb = d["tube_8x1"]
ax.set_title("Strut tube 8 x 1", fontsize=8.5)
ax.text(-5, -7.6, f"A = {tb['A']*1e6:.1f} mm$^2$, I = {tb['I']*1e12:.0f} mm$^4$\n$J_{{closed}}/J_{{slit}}$ = {tb['closed_over_slit']:.1f}", fontsize=7.5)
ax.set_xlim(-6, 6); ax.set_ylim(-8.5, 6)

ax = axs[3]  # box: rails at corners of 100 x 226
ax.add_patch(P.Rectangle((-50, -113), 100, 226, fc="none", ec=C["grey"], lw=1.0, ls="--"))
for sx in (-1, 1):
    for sy in (-1, 1):
        ax.add_patch(P.Rectangle((sx * 50 - (8.5 if sx > 0 else 0), sy * 113 - (8.5 if sy > 0 else 0)), 8.5, 8.5, fc=ec, ec=ec))
bx, by = d["box_x"], d["box_y"]
ax.set_title("6U box: rails as flanges", fontsize=8.5)
ax.text(-75, -150, f"$I_y$ (load along X) = {bx['I']*1e12/1e3:.0f} x 10$^3$ mm$^4$\n$I_x$ (load along Y) = {by['I']*1e12/1e3:.0f} x 10$^3$ mm$^4$", fontsize=7.5)
ax.annotate("X", xy=(70, 0), xytext=(50, 0), arrowprops=dict(arrowstyle="->"), fontsize=8, va="center")
ax.annotate("Y", xy=(0, 135), xytext=(0, 113), arrowprops=dict(arrowstyle="->"), fontsize=8, ha="center")
ax.set_xlim(-80, 80); ax.set_ylim(-165, 140)
for a in axs:
    a.set_aspect("equal"); a.axis("off")
save(fig, "fig_s1_05_1_sections")
