#!/usr/bin/env python3
"""Figure 8.2 - disposal trade: weighted scores and sensitivity of the lead to +/-20 % weight
changes (data: analysis/ch08_results.json)."""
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

d = json.load(open(AN / "ch08_results.json"))["8B"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.8, 3.0), gridspec_kw={"width_ratios": [.8, 1.4]})
cols = [C["blue"], C["teal"], C["lgrey"]]
a1.barh(range(3), d["scores"], color=cols)
for i, (o, s) in enumerate(zip(d["options"], d["scores"])):
    feas = d["must"][o]
    a1.text(s + .05, i, f"{s:.2f}" + ("" if feas else "  fails SR-EOL-001"), va="center", fontsize=7)
a1.set_yticks(range(3)); a1.set_yticklabels([o.replace(" (34.3 m/s burn)", "\n(34.3 m/s)") for o in d["options"]], fontsize=7)
a1.invert_yaxis(); a1.set_xlim(0, 6); a1.set_xlabel("Weighted score (1-5)")
tor = sorted(d["tornado"], key=lambda t: abs(t[1] - t[2]), reverse=True)
base = d["lead"]
for i, (name, lo, hi) in enumerate(tor):
    a2.barh(i, lo - base, left=base, color=C["orange"], height=.6)
    a2.barh(i, hi - base, left=base, color=C["blue"], height=.6)
a2.axvline(base, color=C["ink"], lw=.8); a2.axvline(0, color=C["grey"], ls="--", lw=.8)
a2.set_yticks(range(len(tor))); a2.set_yticklabels([t[0] for t in tor], fontsize=6.5)
a2.invert_yaxis(); a2.set_xlabel("Lead of drag sail over propulsive (score points)")
a2.text(base, -0.9, f"baseline {base:.2f}", fontsize=6.5, ha="center")
a2.legend([plt.Rectangle((0, 0), 1, 1, color=C["orange"]), plt.Rectangle((0, 0), 1, 1, color=C["blue"])],
          ["weight x 0.8", "weight x 1.2"], fontsize=6.5, loc="lower right")
a2.set_xlim(-0.1, 0.9)
fig.tight_layout()
save(fig, "fig_d2_08_2_tornado")
