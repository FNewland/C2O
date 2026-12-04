#!/usr/bin/env python3
"""Figure 15.2: fraction of a university team present at launch that was also present at each
earlier review, for 24-month membership on staggered starts; term boundaries marked.
Data: analysis/ch15_results.json."""
import datetime as dt
import json
import pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import yaml

plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 8})
BASE = pathlib.Path(__file__).resolve().parents[2]
OUT = BASE / "figures" / "out" / "fig_d2_15_2_turnover.png"
r = json.load(open(BASE / "analysis" / "ch15_results.json"))["turnover"]
ms = {k: dt.date.fromisoformat(str(v)) for k, v in yaml.safe_load(open(BASE / "analysis" / "d2_extensions.yaml"))["milestones"].items()}
stay = r["stay_months"]
gap = np.linspace(0, 32, 321)
frac = np.clip((stay - gap) / stay, 0, 1)
fig, ax = plt.subplots(figsize=(6.4, 3.3), dpi=200)
ax.plot(-gap, frac, color="#0072B2", lw=1.6)
for k, v in r["reviews"].items():
    g = v["months_before_T0"]
    ax.plot(-g, v["fraction_still_present"], "o", color="#D55E00", ms=4)
    ax.text(-g, v["fraction_still_present"] + 0.05, f"{k}\n{v['fraction_still_present']:.2f}", ha="center", fontsize=6.8)
for b in r["term_boundaries"]:
    g = (ms["T0"] - dt.date.fromisoformat(b)).days / 30.4375
    ax.axvline(-g, color="#BBBBBB", lw=0.6, ls="--", zorder=0)
ax.text(-31, 0.92, f"{r['n_boundaries']} term boundaries (dashed)\nbetween Phase B kick-off and launch", fontsize=6.8)
ax.set_xlabel("months before launch (T0 = 2026-08-20)")
ax.set_ylabel("share of the launch team\nthat attended the review")
ax.set_xlim(-32, 1); ax.set_ylim(-0.05, 1.15)
ax.spines[["top", "right"]].set_visible(False)
fig.savefig(OUT, dpi=200, bbox_inches="tight", facecolor="white")
print(OUT)
