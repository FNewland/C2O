"""Figure 13.1: stress ratios of the EOSAT-1 OBC power-path parts against the ECSS-Q-ST-30-11C
Rev.2 and EEE-INST-002 limits (analysis/results_ch13_derating.json)."""
from s6_ch12_14_style import apply, save, C, ANALYSIS
import matplotlib.pyplot as plt
import json
apply()
rows = json.loads((ANALYSIS / "results_ch13_derating.json").read_text())["rows"]
fig, ax = plt.subplots(figsize=(7.2, 3.6))
y = list(range(len(rows)))[::-1]
for yi, r in zip(y, rows):
    ok = all(v is True or v == "n/a" for v in (r["ECSS_pass"], r["EEE_pass"]))
    ax.barh(yi, r["stress"], color=C["blue"] if ok else C["red"], height=0.6)
    for lim, mk in ((r["ECSS_limit"], "|"), (r["EEE_limit"], "x")):
        if isinstance(lim, float):
            ax.plot(lim, yi, marker=mk, color=C["ink"], ms=7, mew=1.4)
ax.set_yticks(y); ax.set_yticklabels([f"{r['part']}: {r['parameter']}" for r in rows], fontsize=6.5)
ax.set_xlabel("applied / rated"); ax.set_xlim(0, 1.05)
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
h = [Line2D([], [], marker="|", ls="", color=C["ink"], ms=7, label="ECSS limit"),
     Line2D([], [], marker="x", ls="", color=C["ink"], ms=7, label="EEE-INST-002 limit"),
     Patch(color=C["red"], label="fails at least one standard"), Patch(color=C["blue"], label="passes both")]
ax.legend(handles=h, fontsize=6.5, loc="lower right")
save(fig, "fig_S6_13_1_derating")
