#!/usr/bin/env python3
"""Figure 5.2: Sun angle from the ST1 and ST2 boresights over one orbit at both beta extremes, nadir attitude (orbit model of analysis/ch05_env.py)."""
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

import ch05_env as E
fig, ax = plt.subplots(figsize=(7, 4.0))
st = {g["id"]: np.array(g["boresight"], float) for g in E.GEOM["star_trackers"]}
for day, ls, lab in ((94, "-", "β = −20.8°"), (344, "--", "β = −31.2°")):
    t0 = day * 86400.0
    ts = np.arange(0, E.PERIOD, 10.0)
    a1, a2, ecl = [], [], []
    for t in ts:
        e = E.env(t0 + t)
        sb = E.nadir_dcm(e["r"], e["v"]) @ e["sun"]
        a1.append(math.degrees(math.acos(np.clip(sb @ st["st1"], -1, 1))))
        a2.append(math.degrees(math.acos(np.clip(sb @ st["st2"], -1, 1))))
        ecl.append(e["eclipse"])
    a1, a2, ecl = np.array(a1), np.array(a2), np.array(ecl)
    a1[ecl] = np.nan; a2[ecl] = np.nan
    ax.plot(ts / 60, a1, ls=ls, color=C[0], label=f"ST1, {lab}")
    ax.plot(ts / 60, a2, ls=ls, color=C[2], label=f"ST2, {lab}")
ax.axhline(45, color=C[1], lw=1.2); ax.text(1, 47, "45° datasheet baffle (E4)", color=C[1], fontsize=8)
ax.axhline(15, color=C[6], lw=1.2); ax.text(1, 17, "15° configured exclusion", color=C[6], fontsize=8)
ax.set_xlabel("Time from orbit start (min); gaps are eclipse")
ax.set_ylabel("Sun angle from boresight (°)")
ax.set_ylim(0, 180); ax.set_xlim(0, E.PERIOD / 60)
ax.legend(loc="upper right", fontsize=8, ncol=2)
save(fig, "fig_S4_05_2_st_sun_angle")
