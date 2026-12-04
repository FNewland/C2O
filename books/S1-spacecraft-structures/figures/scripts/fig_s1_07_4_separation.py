#!/usr/bin/env python3
"""Fig 7.4 -- separation margin of the imager bolt against external tension for several load-introduction factors."""
import numpy as np
from _style_ch05_08 import plt, C, data, save

d = data("ch07_joints")["WE7.1"]
phi, Pmin, fg = d["phi"], d["P_min_sep"], d["factors"]["gap"]
Pe = np.linspace(50, 1000, 300)
fig, ax = plt.subplots(figsize=(6.0, 3.6))
for n, col in ((0.25, C["green"]), (0.5, C["blue"]), (1.0, C["orange"])):
    ax.plot(Pe, Pmin / (fg * (1 - n * phi) * Pe) - 1, color=col, lw=1.6, label=f"n = {n}")
ax.axhline(0, color=C["black"], lw=0.8)
for k, mk in (("axial", "o"), ("lateral", "s")):
    c = d["cases"][k]
    ax.plot(c["T_limit"], c["MoS_separation"], mk, color=C["black"])
    ax.annotate(f"WE 7.1 {k}", (c["T_limit"], c["MoS_separation"]), xytext=(6, 6), textcoords="offset points", fontsize=7.5)
ax.set_xlabel("limit external tension per bolt (N)"); ax.set_ylabel("separation margin of safety")
ax.set_ylim(-1, 8); ax.legend(fontsize=7.5)
ax.text(0.98, 0.95, f"$P_{{min}}$ = {Pmin:.0f} N, $\\phi$ = {phi:.3f}, factor {fg:.2f}", transform=ax.transAxes, ha="right", va="top", fontsize=7.5)
save(fig, "fig_s1_07_4_separation")
