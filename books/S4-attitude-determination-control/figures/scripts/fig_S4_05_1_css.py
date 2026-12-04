#!/usr/bin/env python3
"""Figure 5.1: Error of the six-head CSS sun vector against sun direction in the body frame (Monte Carlo in analysis/ch05_sensors.py)."""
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
s = np.array(d["css_dirs"]); e = np.array(d["css_err_samples"])
az = np.degrees(np.arctan2(s[:, 1], s[:, 0])); el = np.degrees(np.arcsin(s[:, 2]))
fig, (ax, ax2) = plt.subplots(1, 2, figsize=(8.5, 3.8), gridspec_kw={"width_ratios": [1.6, 1]})
sc = ax.scatter(az, el, c=np.clip(e, 0, 5), s=2, cmap="viridis")
ax.set_xlabel("Sun azimuth in body X–Y plane (°)"); ax.set_ylabel("Sun elevation from X–Y plane (°)")
ax.set_xlim(-180, 180); ax.set_ylim(-90, 90)
cb = fig.colorbar(sc, ax=ax); cb.set_label("Angular error (°), clipped at 5")
ax2.hist(e, bins=60, color=C[0], density=True)
ax2.axvline(d["css_err_rms_deg"], color=C[1], lw=1.2)
ax2.text(d["css_err_rms_deg"] + 0.1, ax2.get_ylim()[1] * 0.9, "RMS", color=C[1], fontsize=8)
ax2.set_xlabel("Angular error (°)"); ax2.set_ylabel("Probability density")
fig.tight_layout()
save(fig, "fig_S4_05_1_css")
