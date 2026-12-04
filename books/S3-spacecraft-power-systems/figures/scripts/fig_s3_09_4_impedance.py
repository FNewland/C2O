#!/usr/bin/env python3
"""Figure 9.4 -- bus output impedance (battery || bus capacitor) and the
impedance seen by the 15 W unit's converter behind its input filter,
against the stability masks derived in section 9.4. Data: ch09_stability.json."""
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
d = json.loads((AN / "ch09_stability.json").read_text()); s = d["summary"]; c = d["curves"]
f = np.array(c["f"])
fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.loglog(f, c["R0_0p32"], color=C[0], label="bus, R$_0$ = 0.32 Ω (EXT-S3-05)")
ax.loglog(f, c["R0_0p05_config"], color=C[0], ls="--", label="bus, R = 0.05 Ω (config)")
ax.loglog(f, c["filter_R0_0p32"], color=C[1], label="behind the unit's input filter")
ax.axhline(s["mask_bus_ohm"], color=C[3], lw=1, ls="-.", label="mask, whole bus: |V²/P|/2")
ax.axhline(s["mask_unit_ohm"], color=C[2], lw=1, ls=":", label="mask, 15 W unit")
ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("|Z| (Ω)"); ax.set_ylim(0.01, 100)
ax.legend(fontsize=7, loc="lower left", ncol=2); ax.grid(True, which="both", color="#eeeeee")
save(fig, "fig_s3_09_4_impedance")
