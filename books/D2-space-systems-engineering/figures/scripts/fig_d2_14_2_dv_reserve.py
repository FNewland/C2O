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
t = np.array(d["profile"]["t"]); rem = np.array(d["profile"]["remaining"]); rbd = np.array(d["profile"]["remaining_bd"])
extra = 0.5 * d["drag"] * t / 24
fig, ax = plt.subplots(figsize=(6.4, 3.4), dpi=200)
ax.plot(t, rem, color="#0072B2", lw=1.6, label=f"design drag, mean-Isp capability {d['cap_mean']:.1f} m/s")
ax.plot(t, rbd, color="#0072B2", lw=1.0, ls="--", label=f"design drag, blowdown capability {d['cap_blowdown']:.1f} m/s")
ax.plot(t, rem - extra, color="#E69F00", lw=1.4, label="1.5 x design drag, mean-Isp capability")
ax.axhline(d["reserve_rule"], color="#D55E00", lw=1.2)
ax.text(0.3, d["reserve_rule"] - 2.2, "reserve rule: 38 m/s kept for disposal (34.3 m/s + 10 %)", color="#D55E00", fontsize=7)
ax.axhline(d["disposal"], color="#666666", lw=0.6, ls=":")
ax.text(0.3, d["disposal"] - 2.2, "disposal burn 34.3 m/s", color="#444444", fontsize=7)
ax.annotate(f"{d['remaining_at_ELR']:.1f} m/s at ELR", xy=(24, d["remaining_at_ELR"]), xytext=(17.5, 52),
            fontsize=7, arrowprops=dict(arrowstyle="->", lw=0.6))
ax.annotate(f"{d['remaining_at_ELR_drag1p5']:.1f} m/s", xy=(24, d["remaining_at_ELR_drag1p5"]), xytext=(19.5, 43.5),
            fontsize=7, arrowprops=dict(arrowstyle="->", lw=0.6))
ax.set_xlabel("months after launch (active phase)"); ax.set_ylabel("delta-V remaining (m/s)")
ax.set_xlim(0, 24.5); ax.set_ylim(28, 70)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False, fontsize=6.8, loc="upper right")
fig.savefig(OUT, dpi=200, bbox_inches="tight", facecolor="white")
print(OUT)
