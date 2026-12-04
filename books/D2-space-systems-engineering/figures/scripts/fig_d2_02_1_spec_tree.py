#!/usr/bin/env python3
"""Figure 2.1: the EOSAT-1 seed requirement set as a tree (mission -> system -> subsystem,
interface and operations requirements), drawn from analysis/ch02_requirements_metrics.py.
Orphans and requirements without a verification method are marked."""
import pathlib, sys
VOL = pathlib.Path(__file__).resolve().parents[2]
ROOT = VOL.parents[1]
sys.path.insert(0, str(ROOT / "tools/c2o_core/src")); sys.path.insert(0, str(VOL / "analysis"))
from c2o_core.plotting import apply_style, COLORS
import ch02_requirements_metrics as rq
import matplotlib.pyplot as plt
apply_style()
M = rq.metrics()
levels = ["MR", "SR", "SSR", "IR", "OR"]
cols = {"MR": 0, "SR": 1, "SSR": 2, "IR": 2, "OR": 2}
ids = {lv: [r["id"] for r in rq.REQS if r["lvl"] == lv] for lv in levels}
pos = {}
byid = {r["id"]: r for r in rq.REQS}
for j, i in enumerate(ids["MR"]):
    pos[i] = (0, -j * 26 / (len(ids["MR"]) - 1))
def key_of(i):
    ps = [pos[p][1] for p in byid[i]["parent"] if p in pos]
    return -(sum(ps) / len(ps)) if ps else 99
# system column: those with MR parents ordered by parent height; SR-parented ones after their parent
sr = sorted([i for i in ids["SR"] if all(byid[p]["lvl"] == "MR" for p in byid[i]["parent"])], key=key_of)
for i in [i for i in ids["SR"] if i not in sr]:
    sr.insert(sr.index(byid[i]["parent"][0]) + 1, i)
for j, i in enumerate(sr):
    pos[i] = (1, -j * 26 / (len(sr) - 1))
right = ids["SSR"] + ids["IR"] + ids["OR"]
first = sorted([i for i in right if not byid[i]["parent"] or byid[byid[i]["parent"][0]]["lvl"] in ("MR", "SR")], key=key_of)
for i in [i for i in right if i not in first]:
    first.insert(first.index(byid[i]["parent"][0]) + 1, i)
for j, i in enumerate(first):
    pos[i] = (2, -j * 26 / (len(first) - 1))
fig, ax = plt.subplots(figsize=(10, 11))
colr = {"MR": COLORS["accent"], "SR": COLORS["accent_6"], "SSR": COLORS["accent_3"], "IR": COLORS["accent_2"], "OR": COLORS["accent_4"]}
for r in rq.REQS:
    for p in r["parent"]:
        (x0, y0), (x1, y1) = pos[p], pos[r["id"]]
        if x0 == x1:
            ax.annotate("", xy=(x1 + 0.3, y1), xytext=(x0 + 0.3, y0), zorder=1,
                        arrowprops=dict(arrowstyle="-", color=COLORS["grey"], lw=0.8,
                                        connectionstyle="arc3,rad=-0.6"))
        else:
            ax.plot([x0 + 0.33, x1 - 0.33], [y0, y1], color=COLORS["grey_light"], lw=0.7, zorder=1)
for r in rq.REQS:
    x, y = pos[r["id"]]
    flag = r["id"] in M["orphans"] or r["id"] in M["no_method"] or r["id"] in M["childless"]
    ax.text(x, y, r["id"], ha="center", va="center", fontsize=7.5, color="white" if not flag else COLORS["ink"],
            bbox=dict(boxstyle="round,pad=0.25", fc=colr[r["lvl"]] if not flag else "white",
                      ec=colr[r["lvl"]], lw=1.4 if flag else 0.5), zorder=3)
    if r["tbd"]:
        ax.text(x + 0.2, y + 0.5, r["tbd"], fontsize=6.5, color=COLORS["accent_2"], va="center", ha="left", weight="bold")
for k, t in enumerate(["Mission (MR)", "System (SR)", "Subsystem (SSR), interface (IR)\nand operations (OR)"]):
    ax.text(k, 1.6, t, ha="center", fontsize=9.5, weight="bold")
ax.text(0, -28.6, "White boxes: audit findings (orphan, childless system requirement,\nor no verification method). Orange tags: TBD/TBC at SRR.",
        fontsize=8, color=COLORS["grey"], ha="left")
ax.set_xlim(-0.6, 2.8); ax.set_ylim(-29.5, 2.4); ax.axis("off")
fig.savefig(VOL / "figures/out/fig_d2_02_1_spec_tree.png", dpi=200, bbox_inches="tight")
print("wrote fig_d2_02_1_spec_tree.png")
