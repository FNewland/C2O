#!/usr/bin/env python3
"""Fig 1.2: EOSAT-1 accuracy levels by architecture against the requirement set.
Values: aocs.yaml control.modes pointing_sigma_deg (x3), sensors.star_tracker NEA,
manual 02_aocs.md section 7 knowledge; requirements EOSAT1_EXTENSIONS E2."""
import math
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
sys.path.insert(0, str(VOL / "analysis"))
OUT = VOL / "figures" / "out"
C = {"ink": "#1f1f1f", "a1": "#1f4e79", "a2": "#c55a11", "a3": "#2e7d32", "a4": "#6a1b9a",
     "a5": "#b8860b", "a6": "#00838f", "grey": "#6e6e6e", "light": "#bdbdbd", "band": "#e8eef5"}
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": C["ink"], "axes.labelcolor": C["ink"],
                     "xtick.color": C["ink"], "ytick.color": C["ink"],
                     "figure.facecolor": "white", "axes.facecolor": "white",
                     "savefig.facecolor": "white", "legend.frameon": False,
                     "mathtext.fontset": "dejavusans"})


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / name)

from ch02_frames_quaternions import load

a = load("subsystems/aocs.yaml")
m = a["control"]["modes"]
rows = [
    ("Magnetic only\n(COARSE_SUN on rods)", 3 * m["COARSE_SUN"]["pointing_sigma_deg"], C["a2"], "3σ pointing"),
    ("Wheels + star trackers\n(NOMINAL)", 3 * m["NOMINAL"]["pointing_sigma_deg"], C["a1"], "3σ pointing"),
    ("Wheels + star trackers\n(FINE_POINT)", 3 * m["FINE_POINT"]["pointing_sigma_deg"], C["a1"], "3σ pointing"),
    ("Knowledge budget\n(manual §7)", 0.05, C["a3"], "3σ knowledge"),
    ("Knowledge achieved\n(manual §7, typical)", 0.015, C["a3"], "3σ knowledge"),
    ("Star tracker NEA,\ncross-boresight", 3 * a["sensors"]["star_tracker"]["nea_cross_arcsec"] / 3600, C["a6"], "3σ noise"),
]
fig, ax = plt.subplots(figsize=(7.0, 3.6))
for i, (lab, val, col, kind) in enumerate(rows):
    ax.barh(i, val, color=col, height=0.55, alpha=0.85)
    ax.text(val * 1.15, i, f"{val:.3g}° ({kind})", va="center", fontsize=7.5)
ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows], fontsize=7.5)
ax.invert_yaxis(); ax.set_xscale("log"); ax.set_xlim(1e-3, 30)
for val, lab, ls, ha in ((0.10, "APE 0.10°", "-", "left"), (0.05, "AKE 0.05°", "--", "right"), (6.7 / 3600, "RPE 6.7″", ":", "center")):
    ax.axvline(val, color=C["ink"], lw=0.8, ls=ls)
    ax.text(val * (1.06 if ha == "left" else 0.94 if ha == "right" else 1), -0.75, lab, ha=ha, fontsize=7.5)
ax.set_xlabel("angle [deg], logarithmic")
save(fig, "fig_S4_01_2_arch_map.png")

