"""Fig 11.3: EOSAT-1 AKE and APE budget per line-of-sight axis (FINE, 1 sigma)."""
import math
import numpy as np
from _s4style import plt, data, save, C
b = data("ch11_budget.json")
lines = [(l[0], l[1], l[2]) for l in b["ake"]["lines"]]
lines.append(("Control error (FINE, 0.007° total)", "random", b["ape"]["ctrl_axis"]))
names = [l[0] for l in lines]; vals = np.array([l[2] for l in lines])
cols = {"bias": C["accent_2"], "random": C["accent"], "random (white, filtered)": C["accent"], "periodic (orbit)": C["accent_3"]}
fig, ax = plt.subplots(figsize=(7.4, 3.9))
y = np.arange(len(lines))[::-1]
ax.barh(y, vals ** 2, color=[cols[l[1]] for l in lines])
for yi, v in zip(y, vals):
    ax.text(v ** 2 + 5, yi, f"{v:.1f}\"", va="center", fontsize=8)
ax.set_yticks(y); ax.set_yticklabels(names, fontsize=8)
ax.set_xlabel("Variance contribution (arcsec²), 1σ value labelled")
tot = math.sqrt((vals ** 2).sum())
ax.set_title(f"APE per axis: RSS {tot:.1f}\" (1σ), {3*tot/3600:.4f}° (3σ)", fontsize=10)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=C["accent_2"], label="bias"), Patch(color=C["accent"], label="random"),
                   Patch(color=C["accent_3"], label="orbit-periodic")], fontsize=8, loc="lower right")
save(fig, "fig_S4_11_3_budget")
