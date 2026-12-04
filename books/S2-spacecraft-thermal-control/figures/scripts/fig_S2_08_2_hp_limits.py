#!/usr/bin/env python3
"""Figure 8.2: capillary limit of a 20-groove ammonia heat pipe against adverse elevation of the evaporator in a ground test (properties assumed, see ch08_imager_radiator.py). Data: analysis/ch08_imager_radiator.json."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager as fm

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
AN = VOL / "analysis"
OUT = VOL / "figures" / "out"
OUT.mkdir(parents=True, exist_ok=True)
for _f in sorted((REPO / "design" / "docs" / "assets" / "fonts").glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(_f))
plt.rcParams.update({
    "font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans", "font.size": 9.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#1f1f1f",
    "axes.labelcolor": "#1f1f1f", "xtick.color": "#1f1f1f", "ytick.color": "#1f1f1f",
    "axes.grid": True, "grid.color": "#e3e3e3", "grid.linewidth": 0.6, "legend.frameon": False,
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white"})
C = {"ink": "#1f1f1f", "blue": "#1f4e79", "orange": "#c55a11", "green": "#2e7d32", "purple": "#6a1b9a",
     "gold": "#b8860b", "teal": "#00838f", "grey": "#6e6e6e", "light": "#bdbdbd", "band": "#e8eef5"}


def load(name):
    return json.loads((AN / name).read_text(encoding="utf-8"))


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / f"{name}.png")

d = load("ch08_imager_radiator.json")["heat_pipe"]
e = np.array(d["elev_m"]) * 1000
fig, ax = plt.subplots(figsize=(6.4, 3.7))
ax.plot(e, d["Q_vs_elev_W"], color=C["blue"], lw=2, label="capillary limit")
ax.axhline(d["Q_cap_orbit_W"], color=C["grey"], ls=":", lw=1)
ax.text(19.5, d["Q_cap_orbit_W"] + 4, f"in orbit (no gravity head): {d['Q_cap_orbit_W']:.0f} W", ha="right", fontsize=7.8)
ax.axvline(d["elev_zero_m"] * 1000, color=C["orange"], ls="--", lw=1)
ax.text(d["elev_zero_m"] * 1000 + 0.3, 60, f"capillary pumping lost\nat {d['elev_zero_m']*1000:.1f} mm\n({d['tilt_zero_deg']:.1f}° over {d['L_tot_m']*1000:.0f} mm)", fontsize=7.6, color=C["orange"])
ax.set_xlabel("adverse elevation, evaporator above condenser [mm]"); ax.set_ylabel("maximum transport [W]")
ax.set_xlim(0, 20); ax.set_ylim(0, 180)
save(fig, "fig_S2_08_2_hp_limits")
