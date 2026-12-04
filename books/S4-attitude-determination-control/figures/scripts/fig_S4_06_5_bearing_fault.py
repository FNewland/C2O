#!/usr/bin/env python3
"""Figure 6.5: Telemetry signature of a bearing degradation (RW1, d = 0.5) injected at t = 600 s in NOMINAL; run of the EOSAT-1 AOCS model by analysis/ch06_actuators.py."""
import json
import math
import sys
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager as fm

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = HERE.parents[3]
OUTDIR = VOL / "figures" / "out"
ANA = VOL / "analysis"
sys.path.insert(0, str(ANA))
for _f in sorted((REPO / "design" / "docs" / "assets" / "fonts").glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(_f))
C = ["#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#b8860b", "#00838f", "#6e6e6e"]
mpl.rcParams.update({
    "font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
    "font.size": 10, "axes.labelsize": 10, "axes.edgecolor": "#1f1f1f",
    "axes.prop_cycle": mpl.cycler(color=C), "axes.grid": True,
    "grid.color": "#bdbdbd", "grid.linewidth": 0.5, "grid.alpha": 0.6,
    "axes.spines.top": False, "axes.spines.right": False,
    "legend.frameon": False, "legend.fontsize": 9,
    "figure.facecolor": "white", "savefig.facecolor": "white",
    "savefig.dpi": 200, "lines.linewidth": 1.8,
})


def data(ch):
    p = ANA / "out" / f"ch{ch:02d}.json"
    if not p.exists():
        raise SystemExit(f"run analysis/ch{ch:02d}_*.py --json {p} first")
    return json.loads(p.read_text())


def save(fig, name):
    out = OUTDIR / f"{name}.png"
    fig.savefig(out, bbox_inches="tight", pad_inches=0.12, dpi=200)
    plt.close(fig)
    print("wrote", out.name)

d = data(6); B = np.array(d["bear_log"]); t = B[:, 0] / 60
fig, axs = plt.subplots(4, 1, figsize=(7, 7.2), sharex=True)
for i in range(4):
    axs[0].plot(t, B[:, 1 + i], lw=1.2, label=f"RW{i+1}")
axs[0].set_ylabel("Speed (rpm)"); axs[0].legend(ncol=4, fontsize=8, loc="center right")
axs[1].plot(t, B[:, 5], color=C[0], lw=1, label="RW1"); axs[1].plot(t, B[:, 6], color=C[1], lw=1, label="RW2")
axs[1].set_ylabel("Current (A)"); axs[1].legend(fontsize=8)
axs[2].plot(t, B[:, 9], color=C[0], label="RW1"); axs[2].plot(t, B[:, 10], color=C[1], label="RW2")
axs[2].set_ylabel("Temp. (°C)")
axs[3].plot(t, B[:, 13], color=C[3]); axs[3].set_ylabel("Att. error (°)")
axs[3].set_xlabel("Time (min)")
for a in axs: a.axvline(10, color=C[6], lw=0.8, ls=":")
fig.tight_layout()
save(fig, "fig_S4_06_5_bearing_fault")
