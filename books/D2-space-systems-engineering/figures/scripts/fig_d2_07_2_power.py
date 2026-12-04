#!/usr/bin/env python3
"""Figure 7.2 - EOL power margin of the EOSAT-1 profiles against the GSFC-STD-1000 ladder
(data: analysis/ch07_results.json; O1 numbers.json via sim/tools/power_budget.py)."""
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

d = json.load(open(AN / "ch07_results.json"))["7B"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.6, 3.0), gridspec_kw={"width_ratios": [1.2, 1]})
labs = ["pre-A", "A", "B", "C", "D"]
thr = [d["gsfc"][k] for k in ("preA", "A", "B", "C", "D")]
a1.step(range(5), thr, where="mid", color=C["grey"], lw=1.5, label="GSFC minimum margin")
a1.fill_between(range(5), 0, thr, step="mid", color=C["band2"])
a1.axhline(d["m_cap"], color=C["blue"], lw=1.8, label=f"nominal imaging, worst beta {d['m_cap']:.1f} %")
a1.axhline(d["mc"], color=C["orange"], lw=1.8, label=f"continuous imaging {d['mc']:.1f} %")
a1.set_xticks(range(5)); a1.set_xticklabels(labs); a1.set_xlabel("Project phase")
a1.set_ylabel("Margin against EOL capability (%)"); a1.legend(fontsize=7, loc="center right", bbox_to_anchor=(1.0, 0.62))
a1.set_ylim(-8, 50); a1.axhline(0, color=C["ink"], lw=.6)
cats = ["nominal\nimaging", "ESA rule\nrequired", "continuous\nimaging"]
vals = [d["load"], d["esa_req"], d["lc"]]
a2.bar(range(3), vals, color=[C["blue"], C["teal"], C["orange"]])
a2.axhline(d["gen"], color=C["ink"], lw=1.2); a2.text(2.45, d["gen"] + .6, f"EOL generation {d['gen']} W",
                                                    ha="right", fontsize=7)
a2.axhline(d["gw"], color=C["grey"], ls="--", lw=.9); a2.text(-.4, d["gw"] + .6, f"wings-only bound {d['gw']:.1f} W", fontsize=6.5, color=C["grey"])
for i, v in enumerate(vals):
    a2.text(i, v / 2, f"{v:.1f} W", ha="center", color="white", fontsize=7.5)
a2.set_xticks(range(3)); a2.set_xticklabels(cats); a2.set_ylabel("Orbit-average power (W)"); a2.set_ylim(0, 52)
fig.tight_layout()
save(fig, "fig_d2_07_2_power")
