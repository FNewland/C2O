#!/usr/bin/env python3
"""Figure 5.4: Allan deviation of the configured, simulator-as-coded and datasheet gyro models (data: analysis/ch05_sensors.py)."""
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

d = data(5)
fig, ax = plt.subplots(figsize=(7, 4.3))
T = np.array(d["allan_T_an"])
ax.loglog(T, np.array(d["allan_cfg_an"]) * 3600, color=C[0], label="Configured model (filter's view)")
ax.loglog(T, np.array(d["allan_sim_an"]) * 3600, color=C[0], ls="--", label="Simulator as coded (with 0.0005 °/s floor)")
ax.loglog(T, np.array(d["allan_ds_an"]) * 3600, color=C[1], label="Datasheet: ARW 0.06 °/√h, BI 0.8 °/h")
Ts = np.array(d["allan_T"])
ax.loglog(Ts, np.array(d["allan_cfg_syn"]) * 3600, "o", ms=3, color=C[0], alpha=0.6, label="Synthetic data, configured")
ax.loglog(Ts, np.array(d["allan_ds_syn"]) * 3600, "s", ms=3, color=C[1], alpha=0.6, label="Synthetic data, datasheet")
ax.axvline(d["GM_peak_T_cfg_s"], color=C[6], lw=0.8, ls=":")
ax.text(d["GM_peak_T_cfg_s"] * 1.1, 2.0, "Markov peak\n1.9 τ", fontsize=8, color=C[6])
ax.set_xlabel("Averaging time T (s)")
ax.set_ylabel("Allan deviation (°/h)")
ax.set_ylim(0.02, 10)
ax.legend(loc="lower left", fontsize=8)
save(fig, "fig_S4_05_4_allan")
