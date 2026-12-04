#!/usr/bin/env python3
"""Fig 3.4: gravity-gradient stability diagram with EOSAT-1 marked (analysis/ch03_rigid_body.py)."""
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

import ch03_rigid_body as rb

kr = np.linspace(-1, 1, 801); ky = np.linspace(-1, 1, 801)
KR, KY = np.meshgrid(kr, ky)
b = 1 + 3 * KR + KR * KY; c = 4 * KR * KY
ry = (c > 0) & (b > 0) & (b * b - 4 * c > 0)
pitch = KR > KY
fig, ax = plt.subplots(figsize=(5.4, 5.0))
ax.contourf(KR, KY, (ry & pitch).astype(float), levels=[0.5, 1.5], colors=[C["band"]])
ax.contour(KR, KY, ry.astype(float), levels=[0.5], colors=[C["a1"]], linewidths=0.8)
ax.plot(kr, kr, color=C["a2"], lw=0.8)
ax.text(0.45, 0.2, "Lagrange\nregion", fontsize=8, color=C["a1"])
ax.annotate("DeBra–Delp\nregion (thin sliver)", (-0.06, -0.4), (-0.75, -0.35), fontsize=8, color=C["a1"],
            arrowprops=dict(arrowstyle="-|>", color=C["a1"], lw=0.7))
ax.text(-0.2, 0.65, "pitch unstable\n(k$_R$ < k$_Y$)", fontsize=8, color=C["a2"])
cases = rb.inertia_cases()
for lab, I, mk in (("stowed (configured)", rb.I_CFG, "o"), ("deployed, E1", cases["deployed"], "s"),
                   ("one wing failed", cases["failed"], "^")):
    a, bb = rb.k_ratios(np.diag(np.diag(I)))
    ax.plot(a, bb, mk, color=C["ink"], ms=6, mfc="white")
    dx = -0.55 if "deployed" in lab else 0.04
    ax.annotate(lab, (a, bb), (a + dx, bb + 0.05), fontsize=7.5)
ax.axhline(0, color=C["light"], lw=0.5); ax.axvline(0, color=C["light"], lw=0.5)
ax.set_xlabel("k$_R$ = (I$_y$ − I$_z$) / I$_x$"); ax.set_ylabel("k$_Y$ = (I$_y$ − I$_x$) / I$_z$")
ax.set_xlim(-1, 1); ax.set_ylim(-1, 1); ax.set_aspect("equal")
save(fig, "fig_S4_03_4_gg_stability.png")

