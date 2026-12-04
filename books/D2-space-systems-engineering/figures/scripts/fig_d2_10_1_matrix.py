#!/usr/bin/env python3
"""Figure 10.1: 5 x 5 matrix (D1 Sec. 15.2 bands) with the X-09 risks at PDR and at CDR (E10-1)."""
import json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, save, COLORS, SERIES, plt  # noqa: E402
apply_style()
AN = HERE.parents[1] / "analysis"
from matplotlib.patches import Rectangle  # noqa: E402
r = json.load(open(AN / "ch10_results.json"))
col = {"low": "#e8f5e9", "medium": "#fff8e1", "high": "#fde0c8", "critical": "#f8c9c4"}
def band(s): return "critical" if s >= 16 else "high" if s >= 10 else "medium" if s >= 5 else "low"
fig, ax = plt.subplots(figsize=(6.5, 6))
for L in range(1, 6):
    for C in range(1, 6):
        ax.add_patch(Rectangle((C - 0.5, L - 0.5), 1, 1, fc=col[band(L * C)], ec="white", lw=2))
        ax.text(C + 0.38, L - 0.38, str(L * C), fontsize=7, color=COLORS["grey"], ha="right", va="bottom")
pdr = {x["id"]: (x["L"], x["C"]) for x in r["10A_register"]}
cdr = {k: (v["L"], v["C"]) for k, v in r["10A_cdr"].items()}
from collections import Counter
cnt = Counter(pdr.values()); seen = Counter()
cdr_off = {"R-01": (0.22, 0.2), "R-04": (0.22, -0.22)}
for k, (L, C) in pdr.items():
    n_here = cnt[(L, C)]; i = seen[(L, C)]; seen[(L, C)] += 1
    dx = (i - (n_here - 1) / 2) * 0.32
    ax.plot(C + dx, L + 0.12, "o", color=COLORS["accent"], ms=9)
    ax.text(C + dx, L - 0.17, k.replace("R-0", "R"), ha="center", fontsize=7.5, color=COLORS["accent"])
    L2, C2 = cdr[k]
    if (L2, C2) != (L, C):
        ox, oy = cdr_off.get(k, (0.2, 0.2))
        ax.annotate("", (C2 + ox, L2 + oy), (C + dx, L + 0.12),
                    arrowprops=dict(arrowstyle="->", color=COLORS["accent_2"], lw=1.3, shrinkB=6))
        ax.plot(C2 + ox, L2 + oy, "o", mfc="white", mec=COLORS["accent_2"], ms=9, mew=1.5)
        ax.text(C2 + ox + 0.13, L2 + oy, k.replace("R-0", "R"), ha="left", va="center", fontsize=7.5, color=COLORS["accent_2"])
ax.set_xlim(0.5, 5.5); ax.set_ylim(0.5, 5.5); ax.set_xticks(range(1, 6)); ax.set_yticks(range(1, 6))
ax.set_xlabel("Consequence"); ax.set_ylabel("Likelihood"); ax.grid(False); ax.set_aspect("equal")
ax.plot([], [], "o", color=COLORS["accent"], label="PDR")
ax.plot([], [], "o", mfc="white", mec=COLORS["accent_2"], label="CDR (where moved)")
ax.legend(loc="upper left", bbox_to_anchor=(0, 1.12), ncol=2)
save(fig, "fig_d2_10_1_matrix", HERE.parent / "out", strict=False)
