#!/usr/bin/env python3
"""Fig 7.2 -- joint diagram of the imager-interface M3 bolt (WE 7.1): bolt and member lines, preload band."""
import numpy as np
from _style_ch05_08 import plt, C, data, save

d = data("ch07_joints")["WE7.1"]
kb, kc, n = d["k_bolt"], d["k_member"], d["n"]
P = d["preload"]["P_nom"]
db = P / kb * 1e6; dc = P / kc * 1e6          # micrometres
fig, ax = plt.subplots(figsize=(6.2, 3.8))
x = np.linspace(0, db * 1.25, 10)
ax.plot(x, kb * x / 1e6, color=C["blue"], lw=1.8, label=f"bolt, $k_b$ = {kb/1e6:.0f} kN/mm")
xc = np.linspace(db - dc * 0.05, db + dc, 10)
ax.plot(xc, P - kc * (xc - db) / 1e6, color=C["orange"], lw=1.8, label=f"clamped member, $k_c$ = {kc/1e6:.0f} kN/mm")
for Pp, lab, col in ((d["P_max"], "max preload", C["red"]), (d["P_min_sep"], "min preload (sep.)", C["green"])):
    ax.axhline(Pp, color=col, lw=0.8, ls="--"); ax.text(0.3, Pp + 40, f"{lab} {Pp:.0f} N", fontsize=7.5, color=col)
Pe = d["cases"]["lateral"]["T_limit"] * d["factors"]["gap"]
dPb = n * d["phi"] * Pe
ax.annotate("", xy=(db * 1.05, P + dPb), xytext=(db * 1.05, P), arrowprops=dict(arrowstyle="->", color=C["black"]))
ax.text(db * 1.07, P + dPb / 2, f"bolt share n$\\phi$P = {dPb:.0f} N\nof P = {Pe:.0f} N (design)", fontsize=7.5, va="center")
ax.plot(db, P, "o", color=C["black"])
ax.set_xlabel("elongation of bolt / compression of member (µm)"); ax.set_ylabel("force (N)")
ax.set_xlim(0, (db + dc) * 1.05); ax.set_ylim(0, 3300)
ax.legend(loc="lower right", fontsize=7.5)
ax.text(0.02, 0.97, f"$\\phi$ = {d['phi']:.3f}, n = {n}", transform=ax.transAxes, fontsize=8, va="top")
save(fig, "fig_s1_07_2_joint_diagram")
