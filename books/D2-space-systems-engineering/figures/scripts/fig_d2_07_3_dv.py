#!/usr/bin/env python3
"""Figure 7.3 - delta-V requirement stack under the EOSAT-1 rule and the ESA SRE-PA rule,
against capability (data: analysis/ch07_results.json; prop.yaml lines)."""
# Licence: MIT (code), CC BY 4.0 (figure). Writes figures/out/<name>.png at 200 dpi.
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

HERE = pathlib.Path(__file__).resolve().parent
VOL = HERE.parents[1]
ROOT = VOL.parents[1]
AN = VOL / "analysis"
OUT = VOL / "figures" / "out"
OUT.mkdir(parents=True, exist_ok=True)
for f in sorted((ROOT / "design" / "docs" / "assets" / "fonts").glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(f))
plt.rcParams.update({
    "font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
    "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9, "axes.edgecolor": "#444444",
    "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": "white",
    "axes.facecolor": "white", "savefig.facecolor": "white", "legend.frameon": False,
})
C = {"ink": "#1f1f1f", "blue": "#1f4e79", "orange": "#c55a11", "green": "#2e7d32",
     "purple": "#6a1b9a", "gold": "#b8860b", "teal": "#00838f", "grey": "#6e6e6e",
     "lgrey": "#d0d0d0", "band": "#e8eef5", "band2": "#fdf0e6", "brown": "#8d6e63"}


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / f"{name}.png")

import yaml
d = json.load(open(AN / "ch07_results.json"))["7C"]
fig, ax = plt.subplots(figsize=(6.4, 3.4))
calc, maint = d["calc"], d["maint"]
# EOSAT-1 rule
e1 = [("calculated lines", calc, C["blue"]), ("maintenance lines", maint, C["teal"]),
      ("+5 % Phase C", (calc + maint) * .05, C["lgrey"]),
      ("+10 % ops reserve", (calc + maint) * 1.05 * .10, C["grey"])]
e2 = [("calculated lines", calc, C["blue"]), ("maintenance lines", maint, C["teal"]),
      ("+5 % on calculated", calc * .05, C["lgrey"]), ("+100 % on maintenance", maint, C["orange"])]
for x, stack in ((0, e1), (1, e2)):
    b = 0
    for lab, v, col in stack:
        ax.bar(x, v, bottom=b, color=col, width=.5, label=lab if x == 1 or lab.startswith("+10") else None)
        if v > 3:
            ax.text(x, b + v / 2, f"{v:.1f}", ha="center", va="center", fontsize=7, color="white")
        b += v
    ax.text(x - .3, b, f"{b:.1f} m/s", ha="right", va="center", fontsize=8)
f = d["former"]
ax.axhline(f["cap"], color=C["grey"], ls=":", lw=1)
ax.text(2.55, f["cap"] + 1.0, f"former monopropellant module {f['cap']:.1f} m/s", ha="right", fontsize=6.5, color=C["grey"])
ax.annotate(f"iodine thruster capability {d['cap']:.1f} m/s (off scale)", (1.9, 90), (1.9, 80), ha="center", fontsize=7,
            arrowprops=dict(arrowstyle="->", color=C["ink"], lw=1))
ax.set_xticks([0, 1]); ax.set_xticklabels(["EOSAT-1 rule\n(prop.yaml)", "ESA SRE-PA/2011.097"])
ax.set_ylabel("Delta-V (m/s)"); ax.set_xlim(-.8, 2.6); ax.set_ylim(0, 90)
ax.legend(fontsize=7, loc="lower right")
save(fig, "fig_d2_07_3_dv")
