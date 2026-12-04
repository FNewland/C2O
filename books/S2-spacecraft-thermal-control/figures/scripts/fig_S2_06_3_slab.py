#!/usr/bin/env python3
"""Figure 6.3: slab benchmark. Left: adiabatic-face temperature against Fourier number, exact series and k-node models. Right: maximum error at node 1 against node count. Data: analysis/ch06_slab_benchmark.json."""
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

d = load("ch06_slab_benchmark.json")
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.4))
Fo = d["curves"]["1"]["Fo"]
a1.plot(Fo, d["exact_face"], color=C["ink"], lw=2, label="exact, x = 0")
for k, col in (("1", C["orange"]), ("2", C["gold"]), ("4", C["green"]), ("10", C["blue"])):
    a1.plot(Fo, d["curves"][k]["theta_node1"], color=col, lw=1.1, ls="--", label=f"{k} node{'s' if k != '1' else ''}, node 1")
a1.set_xlabel("Fourier number Fo = at/L²"); a1.set_ylabel(r"$\theta$")
a1.legend(fontsize=7.2)
ks = [int(k) for k in d["errors"]]
e = [d["errors"][str(k)]["err_node1"] for k in ks]
a2.loglog(ks, e, "o-", color=C["blue"], ms=4, label="max error at node 1")
a2.loglog(ks, [e[0] * (ks[0] / k) ** 2 for k in ks], color=C["grey"], ls=":", label=r"slope $-2$")
a2.axhline(0.01, color=C["orange"], lw=0.9, ls="--"); a2.text(1.1, 0.0115, "1 %", color=C["orange"], fontsize=7.5)
a2.set_xlabel("nodes k"); a2.set_ylabel("max |error| in θ")
a2.legend(fontsize=7.2)
fig.tight_layout()
save(fig, "fig_S2_06_3_slab")
