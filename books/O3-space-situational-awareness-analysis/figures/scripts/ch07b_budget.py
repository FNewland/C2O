"""Ch07b: time budget of one encounter per operations profile (median warning time against
decision, wait for contact and burn lead time; whiskers: 5-95 % of the margin), nominal and
storm. Data: Orrery live snapshot, 13 Nov 2026 (ch07b_live.json, aggregates only).
Run from book/: python figures/scripts/ch07b_budget.py"""
import json, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 11})  # the book page is 4.4 in wide; figures are drawn ~6.3 in and scaled down

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "generated" / "ch07b_budget.pdf"
d = json.load(open(HERE / "ch07b_live.json"))
order = ["autonomous_constellation", "relay_constellation", "geo_operator", "government_navigation",
         "commercial_leo", "small_team"]
short = {"autonomous_constellation": "Autonomous constellation", "relay_constellation": "Constellation, gateways",
         "geo_operator": "GEO operator", "government_navigation": "Navigation / government",
         "commercial_leo": "Commercial LEO (polar net)", "small_team": "University (one station)"}
P = [d["profiles"][k] for k in order if k in d["profiles"]]
names = [short[k] for k in order if k in d["profiles"]]
cols = {"decision": "#D55E00", "wait": "#E69F00", "lead": "#CC79A7"}
fig, axes = plt.subplots(1, 2, figsize=(6.6, 3.0), sharey=True)
from matplotlib.patches import Patch
for ax, storm in zip(axes, (False, True)):
    for i, p in enumerate(P):
        t = p["terms_storm_h"] if storm else p["terms_h"]
        y = len(P) - 1 - i
        if storm and order[i] == "geo_operator":
            ax.text(1, y, "not affected (GEO: no drag)", va="center", fontsize=7.5, color="0.4")
            continue
        ax.barh(y, t["warning"], color="0.92", edgecolor="0.5", ls="--", lw=0.6, height=0.7)
        left = 0.0
        for k in ("decision", "wait", "lead"):
            ax.barh(y, t[k], left=left, color=cols[k], height=0.35)
            left += t[k]
        a = p["avoid_storm"] if storm else p["avoid"]
        ax.text(66, y, f"{a*100:.0f} %", va="center", fontsize=8)
    ax.set_xlim(0, 75)
    ax.set_xlabel("Hours before closest approach")
    ax.set_title("Storm (LEO): warning 6-24 h" if storm else "Nominal: warning 24-72 h", fontsize=9)
    ax.text(66, len(P) - 0.45, "avoided\nin time", fontsize=7.5, va="bottom")
axes[0].set_yticks(range(len(P)))
axes[0].set_yticklabels(names[::-1], fontsize=8)
handles = [Patch(facecolor="0.92", edgecolor="0.5", ls="--", label="warning (median)")] + \
          [Patch(color=cols[k], label=l) for k, l in (("decision", "decision"), ("wait", "wait for contact"), ("lead", "burn lead"))]
fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False, fontsize=8)
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(OUT, bbox_inches="tight", pad_inches=0.03)
print("wrote", OUT)
