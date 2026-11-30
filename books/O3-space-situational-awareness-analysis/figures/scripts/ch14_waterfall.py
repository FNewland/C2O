"""Fig. 14.3: change in the expected catalogued collision rate over the year to 13 Nov 2026, split
(a) by population group with Shapley values and (b) by altitude shell (additive). Values in
expected collisions per 1000 years, from the orbits assessment's change payloads. Data: Orrery
live snapshot, 13 Nov 2026 (frozen below)."""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42})
C = ["#0072B2", "#D55E00", "#009E73", "#CC79A7"]
GROUP = [("A year ago", 811.8, "start"), ("Active, manoeuvrable", 688.2, "d"), ("Active, non-manoeuvrable", 83.6, "d"),
         ("Rocket bodies", 12.6, "d"), ("Debris and unknown", 1.5, "d"), ("Inactive payloads", 0.9, "d"),
         ("Now", 1598.6, "end")]
SHELL = [("A year ago", 811.8, "start"), ("450-475 km", 567.8, "d"), ("475-500 km", 132.2, "d"),
         ("500-525 km", 24.6, "d"), ("575-600 km", 14.6, "d"), ("1125-1150 km", 7.6, "d"), ("525-550 km", 5.7, "d"),
         ("Other (70)", 33.3, "d"), ("Now", 1597.6, "end")]


def draw(ax, steps, title):
    run = 0.0
    labels = []
    for k, (lab, v, kind) in enumerate(steps):
        if kind in ("start", "end"):
            ax.barh(k, v, color="0.55", height=0.6)
            run = v
            ax.text(v + 15, k, f"{v:,.0f}", va="center", fontsize=8)
        else:
            col = C[1] if v > 0 else C[0]
            ax.barh(k, v, left=run, color=col, height=0.6, hatch="////" if v > 0 else None, edgecolor="white", lw=0)
            ax.text(run + v + 15, k, f"{v:+,.1f}", va="center", fontsize=8)
            run += v
        labels.append(lab)
    ax.set_yticks(range(len(steps)))
    ax.set_yticklabels(labels, fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 1900)
    ax.set_xlabel("expected collisions\nper 1000 years")
    ax.set_title(title, fontsize=10.5, loc="left")


fig, ax = plt.subplots(1, 2, figsize=(6.5, 2.8), constrained_layout=True)
draw(ax[0], GROUP, "(a) by population group (Shapley)")
draw(ax[1], SHELL, "(b) by altitude shell (additive)")
fig.savefig(os.path.join(HERE, "..", "generated", "ch14_waterfall.pdf"), metadata={"CreationDate": None}, bbox_inches="tight", pad_inches=0.03)