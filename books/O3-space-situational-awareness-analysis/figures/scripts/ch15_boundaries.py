"""Fig. 15.3: when might critical boundaries be crossed? One row per boundary, the 5-95 %
crossing-year range (whisker) and median per scenario over 100 Monte Carlo members of the
50-year source-sink run; 'crossed' and 'not within horizon' marked. Data: Orrery live snapshot,
13 Nov 2026 (forecast boundaries, frozen in ch15_boundaries_data.json)."""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42})
STY = {"bau": ("#0072B2", "o"), "buildout": ("#D55E00", "s"), "mitigation": ("#009E73", "^"), "shock": ("#CC79A7", "D"),
       "no_replenishment": ("#E69F00", "v")}
LAB = {"bau": "business as usual", "buildout": "build-out", "mitigation": "mitigation", "shock": "breakup shock",
       "no_replenishment": "no replenishment"}
d = json.load(open(os.path.join(HERE, "ch15_boundaries_data.json")))
B = d["boundaries"]
H0, H1 = 2026, 2076
fig, ax = plt.subplots(figsize=(6.5, 4.4), constrained_layout=True)
for i, b in enumerate(B):
    y = len(B) - 1 - i
    if b["status"] == "crossed":
        ax.text(H0 + 0.3, y, f"crossed (since {str(b.get('crossed_on'))[:4]})", va="center", fontsize=8.5, color="0.15",
                bbox=dict(boxstyle="round,pad=0.2", fc="0.9", ec="none"))
        continue
    keys = list(b["by_scenario"])
    nocross = [b["by_scenario"][k]["p_by"].get("50", 0) for k in keys if b["by_scenario"][k]["median_year"] is None]
    if nocross:
        ax.text(H1 - 0.2, y - 0.38, f"not crossed by most members: p(50 y) <= {max(nocross):.2f}", ha="right",
                va="center", fontsize=7, color="0.3")
    meds = [b["by_scenario"][k]["median_year"] for k in keys]
    if meds and all(mv is not None and mv <= H0 for mv in meds):
        ax.text(H0 + 0.3, y, "projected within the first year in every scenario", va="center", fontsize=8.5,
                color="0.15", bbox=dict(boxstyle="round,pad=0.2", fc="#fde7c7", ec="none"))
        continue
    for k, key in enumerate(keys):
        s = b["by_scenario"][key]
        col, mk = STY[key]
        yy = y + 0.3 - 0.6 * k / max(1, len(keys) - 1)
        if s["median_year"] is None:
            continue
        lo = s["lo_year"] or H0
        hi = s["hi_year"] if s["hi_year"] is not None else H1
        ax.plot([lo, hi], [yy, yy], color=col, lw=1.6)
        if s["hi_year"] is None:
            ax.annotate("", xy=(H1, yy), xytext=(H1 - 1.5, yy), arrowprops=dict(arrowstyle="->", color=col, lw=1.2))
        ax.plot([s["median_year"]], [yy], mk, color=col, ms=4.5)
ax.set_yticks(range(len(B)))
SHORT = {"crash-clock-1d": "CRASH clock < 1 day", "crash-clock-1w": "CRASH clock < 1 week",
         "catastrophic-collisions-1py": "Catastrophic collisions >= 1/yr", "runaway-leo-shell": "Runaway in a LEO shell",
         "catalogued-objects-100k": "Catalogued objects > 100,000", "environment-index-2x2014": "Env. index proxy > 2 x 2014",
         "gnss-core-below-required": "Core GNSS below required", "alumina-10pct-meteoric": "Alumina > 10 % meteoric",
         "alumina-equal-meteoric": "Alumina = meteoric input", "casualty-aggregate-1pct": "Casualties > 0.01 per year",
         "casualty-aggregate-10pct": "P(casualty) > 10 % per year"}
ax.set_yticklabels([SHORT.get(b["id"], b["name"]) for b in B][::-1], fontsize=8.5)
ax.set_ylim(-0.7, len(B) - 0.4)
ax.set_xlim(H0, H1)
ax.set_xlabel("crossing year: median (marker), 5-95 % range (whisker);\narrow = beyond 2076")
for key, (col, mk) in STY.items():
    ax.plot([], [], mk + "-", color=col, ms=4, label=LAB[key])
ax.legend(frameon=False, fontsize=8, ncol=3, loc="upper center", bbox_to_anchor=(0.35, -0.2))
fig.savefig(os.path.join(HERE, "..", "generated", "ch15_boundaries.pdf"), metadata={"CreationDate": None}, bbox_inches="tight", pad_inches=0.03)