#!/usr/bin/env python3
"""Figure 8.2: Ensemble-average NEES of MEKF6 over 50 Monte Carlo runs for the matched and simulator-as-coded truth models, with the 95 % chi-square band (analysis/ch08_mekf.py)."""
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

d = data(8)
fig, ax = plt.subplots(figsize=(7, 3.9))
for k, col, lab in (("nees_A_matched_t", C[0], "Matched truth"), ("nees_D_floor_only_t", C[2], "Gyro noise floor only"),
                    ("nees_B_as_coded_t", C[1], "Simulator as coded")):
    y = np.array(d[k]); t = np.arange(len(y)) * 10 / 60
    ax.semilogy(t, y, color=col, lw=1, label=lab)
ax.axhspan(d["nees_band_lo"], d["nees_band_hi"], color="#e8eef5", label="95 % band, 50 runs")
ax.axhline(3, color=C[6], lw=0.8, ls=":")
ax.axvline(10, color=C[6], lw=0.8); ax.text(10.5, 16, "averaging starts", fontsize=8, color=C[6])
ax.set_ylim(2, 20)
from matplotlib.ticker import FixedLocator, ScalarFormatter, NullLocator
ax.yaxis.set_major_locator(FixedLocator([2, 3, 4, 6, 10, 15, 20])); ax.yaxis.set_major_formatter(ScalarFormatter()); ax.yaxis.set_minor_locator(NullLocator())
ax.set_xlabel("Time (min)"); ax.set_ylabel("Ensemble-average NEES (3 dof)")
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=4, fontsize=8)
save(fig, "fig_S4_08_2_nees")
