#!/usr/bin/env python3
"""Figure 3.2: plate equilibrium temperature against alpha/eps: Sun-normal plate with an insulated back,
and a nadir-facing plate at the subsolar point at 513 km (F = 0.8565, albedo 0.30, OLR 237 W/m2).
EOSAT-1 coatings marked. Data: analysis/ch03_face_properties.json. Output: fig_S2_03_2_alpha_eps.png.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
sys.dont_write_bytecode = True  # no __pycache__ outside the volume
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS, SERIES  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

apply_style()
AN = VOL / "analysis"
OUT = VOL / "figures" / "out"


def save(fig, name):
    p = OUT / f"{name}.png"
    fig.savefig(p, dpi=200, bbox_inches="tight")
    print(p)
d = json.loads((AN / "ch03_face_properties.json").read_text())["plate"]
fig, ax = plt.subplots(figsize=(8.5, 4.4))
ax.plot(d["curve_ratio"], d["curve_sun_normal_C"], color=COLORS["accent_2"], label="Sun-normal plate, insulated back (1361 W/m²)")
ax.plot(d["curve_ratio"], d["curve_nadir_subsolar_C"], color=COLORS["accent"], label="nadir-facing plate at the subsolar point, 513 km")
for k, (name, m) in enumerate(d["marks"].items()):
    ax.plot(m["ratio"], m["T_sun_normal_C"], "o", color=COLORS["accent_2"], ms=5)
    ax.plot(m["ratio"], m["T_nadir_subsolar_C"], "s", color=COLORS["accent"], ms=4)
    ax.annotate(name, (m["ratio"], m["T_sun_normal_C"]), xytext=(4, 6 if k % 2 else -12), textcoords="offset points", fontsize=7)
ax.axhline(20, color=COLORS["grey"], ls=":", lw=1)
ax.set_xlabel("α / ε")
ax.set_ylabel("Equilibrium temperature (°C)")
ax.set_xlim(0, 1.3)
ax.set_ylim(-80, 150)
ax.legend(fontsize=8, loc="upper left")
save(fig, "fig_S2_03_2_alpha_eps")
