#!/usr/bin/env python3
"""Figure 7.1 - compound mass allowance envelope by phase and EOSAT-1 wet mass by review
(data: analysis/ch07_results.json; policy D1 Table 8.4 / ESA SRE-PA/2011.097)."""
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

d = json.load(open(AN / "ch07_results.json"))["7A"]
ph = ["A", "B", "C", "D"]
rev = ["SRR", "PDR", "CDR", "AR"]
x = range(4)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.6, 3.2))
for c, col in (("A", C["green"]), ("C", C["blue"]), ("D", C["orange"])):
    a1.plot(x, [d["env"][p][c] for p in ph], marker="o", color=col, label=f"all units category {c}")
a1.plot(x, [r["allowance_pct"] for r in d["rows"]], marker="s", color=C["ink"], lw=2, label="EOSAT-1 mix (X-03)")
a1.set_xticks(list(x)); a1.set_xticklabels([f"{r}\n(Phase {p})" for r, p in zip(rev, ph)])
a1.set_ylabel("Allowance above CBE dry mass (%)"); a1.legend(fontsize=7); a1.set_ylim(0, 50)
wet = [r["wet"] for r in d["rows"]]
mev = [r["mev_wet"] for r in d["rows"]]
a2.bar([i - .18 for i in x], mev, width=.36, color=C["lgrey"], label="MEV wet (no system margin)")
a2.bar([i + .18 for i in x], wet, width=.36, color=C["blue"], label="wet incl. system margin")
a2.axhline(12.0, color=C["orange"], lw=1.2); a2.text(-.45, 11.75, "CDS 6U 12.00 kg", fontsize=7, color=C["orange"], ha="left")
for i, r in enumerate(d["rows"]):
    a2.text(i + .18, r["wet"] + .15, f"{r['margin_pct']:+.1f} %", ha="center", fontsize=7)
a2.set_xticks(list(x)); a2.set_xticklabels(rev); a2.set_ylim(10, 17.5); a2.set_ylabel("Mass (kg)")
a2.legend(fontsize=7, loc="upper right")
fig.tight_layout()
save(fig, "fig_d2_07_1_mass_envelope")
