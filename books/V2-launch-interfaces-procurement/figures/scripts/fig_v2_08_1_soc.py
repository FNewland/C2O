#!/usr/bin/env python3
"""Fig 8.1 -- EOSAT-1 SoC from final charge to separation and through the first six hours (analysis/ch08_results.json)."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
AN = HERE.parents[1] / "analysis"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white", "axes.facecolor": "white",
                     "savefig.facecolor": "white"})
C = {"blue": "#0072B2", "orange": "#E69F00", "green": "#009E73", "red": "#D55E00",
     "purple": "#CC79A7", "sky": "#56B4E9", "grey": "#666666", "yellow": "#F0E442"}


def box(ax, x, y, w, h, text, fc="#EAF2F8", ec="#0072B2", fs=8.5):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.02",
                                fc=fc, ec=ec, lw=1.0))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, wrap=True)


def arrow(ax, x0, y0, x1, y1, text=None, color="#444444"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color=color, lw=1.0))
    if text:
        ax.text((x0 + x1) / 2, (y0 + y1) / 2, text, fontsize=7.5, color=color, ha="center", va="bottom")

import numpy as np
r = json.loads((AN / "ch08_results.json").read_text())
tr = r["_traces"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.2), gridspec_kw={"width_ratios": [1, 1.6]})
d = np.linspace(0, 60, 61)
drain = r["A.drain_total_60d"]["value"] / 60
fc = r["A.final_charge_for_90_at_sep"]["value"]
a1.plot(d, fc - drain * d, color=C["blue"], label=f"final charge {fc:.1f} %")
a1.plot(d, 90 - drain * d, color=C["orange"], label="final charge 90 %")
a1.set_xlabel("Days after final charge"); a1.set_ylabel("State of charge (%)"); a1.set_ylim(84, 95)
a1.legend(frameon=False, fontsize=7); a1.set_title("Storage (X5, assumed drain)", fontsize=8.5)
t = np.array(tr["t_s"]) / 3600
for k, lab, c, ls in (("sun_sim", "sun, uniform tumble, simulator sequence", C["green"], "-"),
                      ("sun_manual", "sun, uniform tumble, manual sequence", C["green"], "--"),
                      ("sun_sim_xspin_perp", "sun, flat spin about X, Sun perpendicular", C["purple"], "-"),
                      ("dark_sim", "no sun, simulator sequence", C["red"], "-"),
                      ("dark_manual", "no sun, manual sequence", C["red"], "--")):
    a2.plot(t, tr[k], color=c, ls=ls, lw=1.3, label=lab)
uv = r["const.SoC_UV"]["value"]
a2.axhline(uv, color=C["grey"], lw=0.8, ls=":"); a2.text(3.2, uv + 1.2, f"UV / load-shed {uv} %", fontsize=7, color=C["grey"])
a2.axvline(0.5, color=C["grey"], lw=0.6); a2.text(0.55, 60, "timer\nexpires", fontsize=6.5, color=C["grey"])
a2.set_xlabel("Hours after separation"); a2.set_ylim(30, 100); a2.set_xlim(0, 6)
a2.legend(frameon=False, fontsize=6.5, loc="upper center", bbox_to_anchor=(0.45, -0.2), ncol=2); a2.set_title("First six hours from 90 % (stowed)", fontsize=8.5)
fig.tight_layout()
fig.savefig(OUT / "fig_v2_08_1_soc.png", dpi=200, bbox_inches="tight")
