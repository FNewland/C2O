#!/usr/bin/env python3
"""Figure 9.1 -- synchronous buck waveforms at operating point OP1 of WE9.1.
Data: analysis/out/ch09_buck.json (ch09_buck_design.py)."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
AN = VOL / "analysis" / "out"
FIG = VOL / "figures" / "out"
FIG.mkdir(parents=True, exist_ok=True)
_FONTS = VOL.parents[1] / "design" / "docs" / "assets" / "fonts"
for _f in sorted(_FONTS.glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(_f))
plt.rcParams.update({
    "font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
    "font.size": 9.5, "axes.titlesize": 10.5, "axes.labelsize": 9.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": "#e3e3e3", "grid.linewidth": 0.6, "figure.facecolor": "white",
    "axes.facecolor": "white", "legend.frameon": False, "savefig.facecolor": "white"})
C = ["#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#b8860b", "#00838f", "#6e6e6e"]


def save(fig, name):
    fig.savefig(FIG / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print("wrote", FIG / f"{name}.png")

import numpy as np
d = json.loads((AN / "ch09_buck.json").read_text())
op = d["operating_points"]["OP1_BOL_hot_peak"]
f = 150e3; T = 1 / f; D = op["duty"]; I = op["iout"]; dI = op["ripple_a"]; vin = op["vin"]
t = np.linspace(0, 3 * T, 3000)
ph = (t % T) / T
iL = np.where(ph < D, I - dI / 2 + dI * ph / D, I + dI / 2 - dI * (ph - D) / (1 - D))
vsw = np.where(ph < D, vin, 0.0)
isw = np.where(ph < D, iL, 0.0)
fig, ax = plt.subplots(3, 1, figsize=(6.4, 5.0), sharex=True)
ax[0].plot(t * 1e6, vsw, color=C[0]); ax[0].set_ylabel("Switch node (V)")
ax[0].axhline(op["vout"], color=C[1], ls="--", lw=1); ax[0].text(0.2, op["vout"] + 1.5, f"V$_{{out}}$ = {op['vout']:.1f} V", color=C[1])
ax[1].plot(t * 1e6, iL, color=C[0]); ax[1].axhline(I, color=C[1], ls="--", lw=1)
ax[1].set_ylabel("Inductor (A)")
ax[1].text(0.2, I + 0.05, f"I$_{{out}}$ = {I:.2f} A, ripple {dI:.2f} A p-p", color=C[1])
ax[2].plot(t * 1e6, isw, color=C[0], label="high-side switch")
ax[2].axhline(op["iin"], color=C[2], ls="--", lw=1, label=f"mean input {op['iin']:.2f} A")
ax[2].set_ylabel("Input (A)"); ax[2].set_xlabel("Time (µs)"); ax[2].legend(loc="upper right", fontsize=8)
ax[0].set_title(f"V$_{{in}}$ = {vin:.1f} V (string MPP, 65 °C BOL), D = {D:.3f}, f$_{{sw}}$ = 150 kHz", loc="left")
save(fig, "fig_s3_09_1_buck")
