#!/usr/bin/env python3
"""Figure 8.4: Smith chart with VSWR circles and the E1 patch impedance locus (analysis/ch08_patch_bandwidth.json)."""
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
d = json.load(open(ANA / "ch08_patch_bandwidth.json"))
plt.rcParams["axes.grid"] = False
fig, ax = plt.subplots(figsize=(4.8, 4.8))
th = np.linspace(0, 2 * math.pi, 600)
ax.plot(np.cos(th), np.sin(th), color="#555555", lw=0.9)
for rr in (0.2, 0.5, 1.0, 2.0, 5.0):
    c, rad = rr / (1 + rr), 1 / (1 + rr)
    ax.plot(c + rad * np.cos(th), rad * np.sin(th), color="#cccccc", lw=0.6)
for xx in (0.2, 0.5, 1.0, 2.0, 5.0):
    for s in (1, -1):
        c, rad = (1, s / xx), 1 / xx
        pts = c[0] + rad * np.cos(th), c[1] + rad * np.sin(th)
        m = pts[0] ** 2 + pts[1] ** 2 <= 1.0001
        ax.plot(pts[0][m], pts[1][m], color="#cccccc", lw=0.6, ls="none", marker=".", ms=0.5)
ax.plot([-1, 1], [0, 0], color="#cccccc", lw=0.6)
for v, col in ((1.5, "#4f8f3a"), (2.0, "#d08a1a")):
    g = (v - 1) / (v + 1)
    ax.plot(g * np.cos(th), g * np.sin(th), ls="--", color=col, lw=0.9, label=f"VSWR {v}")
zn = np.array(d["curve_zn_re"]) + 1j * np.array(d["curve_zn_im"])
G = (zn - 1) / (zn + 1)
ax.plot(G.real, G.imag, color="#1f4e79", lw=1.3, label="E1 patch, 1950-2450 MHz (TL model)")
f = np.array(d["curve_f_mhz"])
for fx, lab in ((2025.0, "2025"), (2200.0, "2200"), (d["f0_mhz"], "resonance")):
    i = int(np.argmin(abs(f - fx)))
    ax.plot(G.real[i], G.imag[i], "o", color="#c0504d", ms=4)
    ax.annotate(lab, (G.real[i], G.imag[i]), xytext=(6, 4), textcoords="offset points", fontsize=7)
ax.set_aspect("equal"); ax.axis("off")
ax.legend(fontsize=6.5, frameon=False, loc="lower center", bbox_to_anchor=(0.5, -0.12))
save(fig, "fig_s8_08_4_smith.png")
