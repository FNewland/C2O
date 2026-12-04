#!/usr/bin/env python3
"""Figure 8.3: polarisation ellipses and co-polar mismatch loss versus axial ratio (analysis/ch08_polarisation_loss.json)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
OUTDIR = VOL / "figures" / "out"
ANA = VOL / "analysis"
plt.rcParams.update({
    "font.family": ["DejaVu Sans"], "font.size": 9,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#e3e3e3", "grid.linewidth": 0.6,
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    "axes.prop_cycle": matplotlib.cycler(color=["#1f4e79", "#c0504d", "#4f8f3a", "#8064a2", "#d08a1a", "#555555"]),
})
def save(fig, name):
    fig.savefig(OUTDIR / name, dpi=200, bbox_inches="tight")
    print("wrote", OUTDIR / name)
import json, math
import numpy as np
d = json.load(open(ANA / "ch08_polarisation_loss.json"))
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.3), gridspec_kw={"width_ratios": [1, 1.5]})
t = np.linspace(0, 2 * math.pi, 400)
for ar_db, col in ((0.0, "#1f4e79"), (3.0, "#4f8f3a"), (10.0, "#c0504d")):
    r = 10 ** (ar_db / 20)
    a, b = 1.0, 1.0 / r
    tau = math.radians(20)
    x = a * np.cos(t) * math.cos(tau) - b * np.sin(t) * math.sin(tau)
    y = a * np.cos(t) * math.sin(tau) + b * np.sin(t) * math.cos(tau)
    a1.plot(x, y, color=col, label=f"AR {ar_db:.0f} dB")
a1.plot([-1, 1], [0, 0], color="#888888", lw=0.6); a1.plot([0, 0], [-1, 1], color="#888888", lw=0.6)
a1.set_aspect("equal"); a1.set_xlim(-1.2, 1.2); a1.set_ylim(-1.2, 1.2)
a1.set_xticks([]); a1.set_yticks([]); a1.axis("off"); a1.set_title("Polarisation ellipses, tilt 20°", fontsize=8)
a1.legend(fontsize=6.5, frameon=False, loc="lower center", bbox_to_anchor=(0.5, -0.25), ncol=3)
g = np.array(d["curve_ar_db"])
for gs, col in ((0.5, "#1f4e79"), (1.0, "#4f8f3a"), (3.0, "#c0504d")):
    a2.plot(g, d[f"curve_worst_gs{gs}"], color=col, label=f"ground AR {gs} dB, worst tilt")
    a2.plot(g, d[f"curve_best_gs{gs}"], color=col, ls="--", lw=0.8)
a2.axhline(0.3, color="#888888", ls=":", lw=0.8); a2.text(19.5, 0.36, "ttc.yaml 0.3 dB", fontsize=7, ha="right")
a2.axhline(3.01, color="#888888", ls=":", lw=0.8); a2.text(19.5, 3.07, "linear vs circular, 3.01 dB", fontsize=7, ha="right")
a2.set_xlabel("Spacecraft antenna axial ratio (dB)"); a2.set_ylabel("Polarisation loss (dB)")
a2.set_xlim(0, 20); a2.set_ylim(0, 3.5)
a2.plot([], [], color="#555555", ls="--", lw=0.8, label="dashed: best tilt")
a2.legend(fontsize=6.5, frameon=False, loc="upper left", bbox_to_anchor=(0.0, 0.84))
fig.tight_layout()
save(fig, "fig_s8_08_3_polarisation.png")
