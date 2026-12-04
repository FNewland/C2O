#!/usr/bin/env python3
"""Fig 6.4 -- first frequency of the stowed wing panel against hold-down pattern (Rayleigh-Ritz)."""
import numpy as np
from _style_ch05_08 import plt, C, data, save

d = data("ch06_plates")["WE6.2"]
keys = ["4_corners", "5_corners_centre", "6_2x3", "7_2x3_centre", "8_2x4", "9_3x3", "12_3x4"]
labels = ["4\ncorners", "5\n+centre", "6\n2x3", "7\n2x3+c", "8\n2x4", "9\n3x3", "12\n3x4"]
f = [d["configs"][k]["f1"] for k in keys]
fhc = d["sandwich_0.3_5_f"]
fig, ax = plt.subplots(figsize=(6.4, 3.6))
x = np.arange(len(keys))
ax.bar(x, f, color=C["blue"], width=0.6, label="FR-4 1.6 mm (E-06)")
for xi, k in zip(x, keys):
    if k in fhc:
        ax.plot(xi, fhc[k], "D", color=C["orange"], ms=6, label="Al honeycomb 0.3/5/0.3 mm" if k == "4_corners" else None)
ax.axhline(40, color=C["red"], ls="--", lw=1); ax.text(6.5, 40, " 40 Hz launcher\n minimum", ha="left", va="center", fontsize=7.5, color=C["red"])
ax.axhline(100, color=C["green"], ls="--", lw=1); ax.text(6.5, 100, " 100 Hz goal\n (E-07)", ha="left", va="center", fontsize=7.5, color=C["green"])
for xi, fi in zip(x, f):
    ax.text(xi, fi + 4, f"{fi:.0f}", ha="center", fontsize=7.5)
ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=7.5)
ax.set_ylabel("first frequency (Hz)"); ax.set_xlabel("point supports, 10 mm in from the edges")
ax.set_ylim(0, 420); ax.set_xlim(-0.6, 7.6); ax.legend(loc="upper left", fontsize=7.5)
save(fig, "fig_s1_06_4_holddowns")
