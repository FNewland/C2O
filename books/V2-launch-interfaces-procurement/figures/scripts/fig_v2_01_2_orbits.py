#!/usr/bin/env python3
"""Fig 1.2 -- orbits delivered by each route on an altitude-inclination map.
ISS release band from [JSSOD] (380-420 km, 51.6 deg); SSO condition computed (J2, circular);
EOSAT-1 target from orbit.yaml. No flight-specific orbits are claimed."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from pathlib import Path
HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
OUT = VOL / "figures" / "out"
for f in sorted((REPO / "design" / "docs" / "assets" / "fonts").glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(f))
plt.rcParams.update({"font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
    "font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#1f1f1f", "axes.labelcolor": "#1f1f1f", "figure.facecolor": "white",
    "axes.facecolor": "white", "savefig.facecolor": "white", "axes.grid": False})
C = {"ink": "#1f1f1f", "a1": "#1f4e79", "a2": "#c55a11", "a3": "#2e7d32", "a4": "#6a1b9a",
     "grey": "#6e6e6e", "lg": "#bdbdbd", "band": "#e8eef5", "band2": "#fdf0e6"}
def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / f"{name}.png")
import math
import numpy as np
import yaml
orb = yaml.safe_load((REPO / "sim/configs/eosat1/orbit.yaml").read_text(encoding="utf-8"))
MU, RE, J2 = 398600.4418e9, 6378.137e3, 1.08263e-3
h = np.linspace(300e3, 800e3, 200)
a = RE + h
n = np.sqrt(MU / a**3)
rate = 2 * math.pi / (365.2422 * 86400)
inc = np.degrees(np.arccos(-rate / (1.5 * n * J2 * (RE / a) ** 2)))
fig, ax = plt.subplots(figsize=(7.0, 4.2))
ax.plot(h / 1e3, inc, color=C["a1"], lw=1.8, label="Sun-synchronous condition (J2, circular): SSO rideshare family")
ax.fill_between([380, 420], 51.1, 52.1, color=C["a2"], alpha=0.35, lw=0, label="ISS deployment band [JSSOD]")
ax.axhspan(40, 105, xmin=0, xmax=1, color=C["band"], alpha=0.5, lw=0, zorder=0)
ax.text(790, 46, "Shaded field: a dedicated launcher reaches any orbit\nthe customer buys, within vehicle capacity", fontsize=7.6, color=C["grey"], ha="right", va="bottom")
ax.plot([orb["altitude_km"]], [orb["inclination_deg"]], marker="*", ms=13, color=C["a3"], ls="none",
        label=f"EOSAT-1 target ({orb['altitude_km']:.0f} km, {orb['inclination_deg']:.2f}°)")
ax.annotate("", xy=(513, 95.5), xytext=(400, 53),
            arrowprops=dict(arrowstyle="-|>", color=C["grey"], lw=1, ls="--"))
ax.text(470, 66, "ISS to EOSAT-1:\n63 m/s to raise,\n5.9 km/s to turn the plane", fontsize=7.8, color=C["ink"])
ax.set_xlim(300, 800); ax.set_ylim(40, 105)
ax.set_xlabel("Altitude (km)"); ax.set_ylabel("Inclination (deg)")
ax.legend(loc="lower right", bbox_to_anchor=(1.0, 0.22), fontsize=7.6, frameon=False)
save(fig, "fig_v2_01_2_orbits")
