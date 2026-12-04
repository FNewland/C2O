#!/usr/bin/env python3
"""Figure 15.1: the 35 documents of a full ECSS-based set mapped onto the 12 documents of the
tailored EOSAT-1 university set. Data: analysis/ch15_results.json (analysis/ch15_tailoring.py)."""
import json
import pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 6.5})
BASE = pathlib.Path(__file__).resolve().parents[2]
OUT = BASE / "figures" / "out" / "fig_d2_15_1_tailoring.png"
r = json.load(open(BASE / "analysis" / "ch15_results.json"))
full = r["full"]; tail = {int(k): v for k, v in r["tailored"].items()}
fig, ax = plt.subplots(figsize=(7.2, 6.4), dpi=200)
nt = len(tail)
for i, (doc, src, tgt, gen) in enumerate(full):
    y = len(full) - 1 - i
    ax.text(-0.3, y, f"{doc}  [{src}]", ha="right", va="center")
    if tgt == 0:
        note = {"Interface definition document": "content carried by the ICD set (6)",
                "Configuration status accounting report": "replaced by the Git log and the generated number log"}[doc]
        ax.text(0.0, y, note, va="center", color="#777777", style="italic")
        continue
    x = tgt - 1
    ax.scatter([x], [y], s=34, marker="s" if gen else "o", color="#009E73" if gen else "#0072B2", zorder=3)
for k, v in tail.items():
    ax.axvline(k - 1, color="#EEEEEE", lw=0.6, zorder=0)
    ax.text(k - 1, len(full) + 0.4, f"{k}. {v}", rotation=55, ha="left", va="bottom", fontsize=6)
ax.set_xlim(-0.6, nt - 0.4); ax.set_ylim(-1, len(full) + 0.2)
ax.axis("off")
ax.scatter([], [], marker="o", color="#0072B2", label="written by the team")
ax.scatter([], [], marker="s", color="#009E73", label="generated from YAML by a script")
ax.legend(frameon=False, loc="lower right", bbox_to_anchor=(1.0, -0.06), fontsize=6.5)
fig.savefig(OUT, dpi=200, bbox_inches="tight", facecolor="white")
print(OUT)
