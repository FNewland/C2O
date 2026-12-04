#!/usr/bin/env python3
"""Figure 13.2: VCD closure for the 30-line EOSAT-1 sample, planned vs achieved at AR.
Data: analysis/ch13_results.json (from analysis/ch13_verification.py)."""
import datetime as dt
import json
import pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 8})
BASE = pathlib.Path(__file__).resolve().parents[2]
OUT = BASE / "figures" / "out" / "fig_d2_13_2_vcd.png"
r = json.load(open(BASE / "analysis" / "ch13_results.json"))["vcd"]
st = ["SRR", "PDR", "CDR", "QR", "AR", "ORR", "CRR"]
dates = [dt.date.fromisoformat(r["milestone_dates"][s]) for s in st]
plan = [r["planned_cum"][s] for s in st]
ach_st = [s for s in st if s in r["achieved_cum_to_AR"]]
ach = [r["achieved_cum_to_AR"][s] for s in ach_st]
fig, ax = plt.subplots(figsize=(6.4, 3.4), dpi=200)
ax.step(dates, plan, where="post", color="#0072B2", lw=1.6, label="planned closure (verification plan)")
ax.step(dates[:len(ach)], ach, where="post", color="#D55E00", lw=1.6, label="closed at each review (status at AR)")
ax.plot(dates[:len(ach)], ach, "o", color="#D55E00", ms=3)
for s, d in zip(st, dates):
    ax.axvline(d, color="#BBBBBB", lw=0.5, zorder=0)
    ax.text(d, 33.2, s, ha="center", fontsize=6.5, color="#444444")
ax.axhline(r["n"], color="#666666", lw=0.6, ls="--")
ax.annotate(f"AR: {r['closed_by_AR']} of {r['planned_by_AR']} lines planned by AR closed\n6 open NCR / findings, 3 lines left for in-orbit verification",
            xy=(dates[4], ach[-1]), xytext=(dt.date(2024, 8, 1), 15), fontsize=6.8,
            arrowprops=dict(arrowstyle="->", color="#444444", lw=0.6))
ax.set_ylabel("VCD lines closed (of 30)"); ax.set_ylim(0, 35)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False, loc="center left", bbox_to_anchor=(0.0, 0.62), fontsize=6.8)
fig.autofmt_xdate()
fig.savefig(OUT, dpi=200, bbox_inches="tight", facecolor="white")
print(OUT)
