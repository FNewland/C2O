#!/usr/bin/env python3
"""Fig. 10.2 -- Unit temperature ranges: predicted (simulator network), margined test targets
(GEVS route), allowable flight temperatures (S2 X1) and what the two-zone chamber achieves.
Data: analysis/ch10_tvac.json."""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools" / "c2o_core" / "src"))
import matplotlib.pyplot as plt
try:
    from c2o_core.plotting import apply_style, COLORS
    apply_style()
except Exception:
    COLORS = {"ink": "#1f1f1f", "accent": "#1f4e79", "accent_2": "#c55a11", "accent_3": "#2e7d32", "grey": "#6e6e6e", "grey_light": "#bdbdbd", "band": "#e8eef5"}
OUT = HERE.parent / "out" / "fig_v1_10_1_unit_ranges.png"
R = json.load(open(HERE.parents[1] / "analysis" / "ch10_tvac.json"))
def ach(n):
    v = R[f"C.T_{n}"]["value"].split(" / ")
    return float(v[3]), float(v[1])
units = [("Battery", (5, 22), (-10, 37), (-20, 60), (0, 45), ach("battery")),
         ("OBC", (-12.6, 33), (-27.6, 48), None, (-25, 65), ach("obc")),
         ("Imager", None, None, (-25, 65), (-10, 50), ach("payload"))]
fig, ax = plt.subplots(figsize=(7.8, 3.8))
for i, (name, pred, tgt, nonop, op, a) in enumerate(units):
    y = len(units) - 1 - i
    if nonop: ax.barh(y + 0.27, nonop[1] - nonop[0], left=nonop[0], height=0.13, color=COLORS["grey_light"], label="non-operating / discharge range" if i == 0 else None)
    ax.barh(y + 0.13, op[1] - op[0], left=op[0], height=0.13, color=COLORS["grey"], label="allowable (operating; battery charge)" if i == 0 else None)
    if tgt: ax.barh(y - 0.03, tgt[1] - tgt[0], left=tgt[0], height=0.13, color=COLORS["accent_2"], label="predicted ±15 °C (GEVS note 5)" if i == 0 else None)
    if pred: ax.barh(y - 0.19, pred[1] - pred[0], left=pred[0], height=0.13, color=COLORS["accent"], label="predicted (simulator network)" if i == 0 else None)
    ax.plot(a, [y - 0.33] * 2, color=COLORS["accent_3"], lw=3, marker="|", ms=10, label="achieved in the two-zone chamber" if i == 0 else None)
ax.set_yticks(range(len(units))); ax.set_yticklabels([u[0] for u in units][::-1])
ax.set_xlabel("Temperature (°C)"); ax.set_xlim(-40, 70); ax.grid(axis="y", visible=False)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2, fontsize=7.5)
fig.tight_layout(); fig.savefig(OUT, dpi=200); print(OUT)
