#!/usr/bin/env python3
"""Fig 4.3 -- detumble time against initial rate, independent B-dot model (analysis/ch04_detumble.py)
with the aocs.yaml simulator reference (14 deg/s -> 4322 s) and the dispenser tip-off expectation."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from pathlib import Path
HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
OUT = VOL / "figures" / "out"
for f in sorted((REPO / "design" / "docs" / "assets" / "fonts").glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(f))
plt.rcParams.update({"font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
    "font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#1f1f1f", "axes.labelcolor": "#1f1f1f", "figure.facecolor": "white",
    "axes.facecolor": "white", "savefig.facecolor": "white", "axes.grid": False})
C = {"ink": "#1f1f1f", "a1": "#1f4e79", "a2": "#c55a11", "a3": "#2e7d32", "a4": "#6a1b9a",
     "grey": "#6e6e6e", "lg": "#bdbdbd", "band": "#e8eef5", "band2": "#fdf0e6"}
def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / f"{name}.png")
import json
d = json.loads((VOL / "analysis" / "ch04_detumble_results.json").read_text())
T = d["orbit_period_s"]
r = sorted((float(k), v) for k, v in d["rates"].items())
x = [a for a, _ in r]; m = [v["mean_s"] / 60 for _, v in r]
lo = [v["min_s"] / 60 for _, v in r]; hi = [v["max_s"] / 60 for _, v in r]
fig, ax = plt.subplots(figsize=(6.8, 4.0))
ax.axvspan(0.8 * 3 ** 0.5 * 0 + 0, 3.5, color=C["band"], lw=0)
ax.text(0.3, 70, "simulator separation\nstate, |ω| ≤ 3.5 °/s", fontsize=7.4, color=C["grey"])
ax.axvline(10, color=C["a2"], lw=1, ls="--"); ax.text(10.2, 84, "dispenser tip-off\nexpectation < 10 °/s", fontsize=7.4, color=C["a2"])
ax.fill_between(x, lo, hi, color=C["lg"], alpha=0.5, lw=0, label="range over 8 rate directions")
ax.plot(x, m, "o-", color=C["a1"], lw=1.8, label="mean, B-dot model (this book)")
ax.plot([14], [d["sim_reference_14dps_s"] / 60], "D", color=C["a2"], ms=6, label="simulator sweep, aocs.yaml note")
ax.axhline(T / 60, color=C["grey"], lw=0.8, ls=":"); ax.text(0.3, T / 60 + 1.5, f"one orbit ({T/60:.1f} min)", fontsize=7.4, color=C["grey"])
ax.set_xlim(0, 15); ax.set_ylim(0, 100)
ax.set_xlabel("Initial body rate (deg/s)"); ax.set_ylabel("Time to |ω| < 0.5 °/s (min)")
ax.legend(fontsize=7.4, frameon=False, loc="lower center", bbox_to_anchor=(0.6, 0.02))
save(fig, "fig_v2_04_3_detumble")
