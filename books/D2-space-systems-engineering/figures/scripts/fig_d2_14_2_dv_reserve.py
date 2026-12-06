#!/usr/bin/env python3
"""Figure 14.2: EOSAT-1 delta-V remaining over the 2-year active phase against the 38 m/s
disposal reserve, for the design drag case and 1.5x drag. Data: analysis/ch14_results.json."""
import json
import pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 8})
BASE = pathlib.Path(__file__).resolve().parents[2]
OUT = BASE / "figures" / "out" / "fig_d2_14_2_dv_reserve.png"
d = json.load(open(BASE / "analysis" / "ch14_results.json"))["dv"]
t = np.array(d["profile"]["t"]); sl = np.array(d["profile"]["starts_left"]); s15 = np.array(d["profile"]["starts_left_1p5"])
fig, ax = plt.subplots(figsize=(6.4, 3.4), dpi=200)
ax.plot(t, sl, color="#0072B2", lw=1.6, label=f"design drag ({d['starts_available']:.0f} starts qualified by the 1272-cycle life test)")
ax.plot(t, s15, color="#E69F00", lw=1.4, label="1.5 x design drag")
ax.axhline(d["reserve_starts"], color="#D55E00", lw=1.2)
ax.text(0.3, d["reserve_starts"] + 6, f"reserve rule: {d['reserve_starts']} starts kept for disposal", color="#D55E00", fontsize=7)
ax.axhline(d["starts_disposal"], color="#666666", lw=0.6, ls=":")
ax.text(0.3, d["starts_disposal"] - 16, f"disposal campaign {d['starts_disposal']:.0f} arcs", color="#444444", fontsize=7)
ax.annotate(f"{d['starts_at_ELR']:.0f} starts at ELR", xy=(24, d["starts_at_ELR"]), xytext=(16.5, 640),
            fontsize=7, arrowprops=dict(arrowstyle="->", lw=0.6))
ax.annotate(f"{d['starts_at_ELR_drag1p5']:.0f}", xy=(24, d["starts_at_ELR_drag1p5"]), xytext=(20.5, 430),
            fontsize=7, arrowprops=dict(arrowstyle="->", lw=0.6))
ax.set_xlabel("months after launch (active phase)"); ax.set_ylabel("thruster starts remaining")
ax.set_xlim(0, 24.5); ax.set_ylim(400, 870)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False, fontsize=6.8, loc="upper right")
fig.savefig(OUT, dpi=200, bbox_inches="tight", facecolor="white")
print(OUT)
