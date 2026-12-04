#!/usr/bin/env python3
"""Figure 8.3: Knowledge error per body axis of the EOSAT-1 MEKF against its own 3-sigma bounds over one orbit in NOMINAL; full AOCS model run by analysis/ch08_mekf.py."""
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

d = data(8); L = np.array(d["sim_log"]); t = L[:, 0] / 60
AS = math.pi / 180 / 3600
fig, axs = plt.subplots(3, 1, figsize=(7, 6.2), sharex=True)
for i, n in enumerate("XYZ"):
    axs[i].plot(t, L[:, 1 + i] / AS, color=C[0], lw=0.8, label="Estimation error")
    axs[i].plot(t, 3 * L[:, 4 + i] / AS, color=C[1], lw=1.2, label="±3σ (filter)")
    axs[i].plot(t, -3 * L[:, 4 + i] / AS, color=C[1], lw=1.2)
    axs[i].set_ylabel(f"About {n} (″)")
axs[0].legend(loc="upper right", ncol=2, fontsize=8)
axs[2].set_xlabel("Time (min)")
fig.tight_layout()
save(fig, "fig_S4_08_3_error_bounds")
