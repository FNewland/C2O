#!/usr/bin/env python3
"""Figure 11.3 -- simulated recovery from 12 % state of charge in the survival
configuration (production EPS + TCS models, EOL, worst beta), and the
string-group-A loss case. Data: ch11_sim_runs.json (ch11_sim_failure_runs.py)."""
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
runs = json.loads((AN / "ch11_sim_runs.json").read_text())
deep = next(r for r in runs if r["case"] == "deep"); st = next(r for r in runs if r["case"] == "string")
fig, ax = plt.subplots(2, 1, figsize=(6.6, 4.6), sharex=False)
tr = np.array(deep["trace"]); per = deep["period_s"]
ax[0].plot(tr[:, 0] / per, tr[:, 1], color=C[0])
for y, lab in ((10, "EMG-002 entry"), (30, "EMG-002 restore floor"), (51.0, "auto-restore (28.9 V)"), (45.8, "UV flag")):
    ax[0].axhline(y, color=C[6], lw=0.6, ls=":"); ax[0].text(11.9, y + 1, lab, fontsize=6.5, color=C[6], ha="right")
ax[0].set_ylabel("SoC (%)"); ax[0].set_title("(a) Survival configuration from 12 % SoC", loc="left"); ax[0].set_ylim(0, 100)
ts = np.array(st["trace"])
ax[1].plot(ts[:, 0] / st["period_s"], ts[:, 1], color=C[1])
ax[1].set_ylabel("SoC (%)"); ax[1].set_xlabel("Orbits")
ax[1].set_title("(b) String group A lost, nominal profile", loc="left")
fig.tight_layout(); save(fig, "fig_s3_11_3_recovery")
