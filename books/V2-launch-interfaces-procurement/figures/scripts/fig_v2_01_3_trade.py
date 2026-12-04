#!/usr/bin/env python3
"""Fig 1.3 -- launch-route trade matrix heat map with weight sensitivity.
Reads analysis/ch01_launch_trade.py's matrix by importing it (same numbers as the text)."""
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
import importlib.util, io, contextlib
import numpy as np
spec = importlib.util.spec_from_file_location("t", VOL / "analysis" / "ch01_launch_trade.py")
t = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(t)
S, w0, crit, short = t.S, t.w0, t.criteria, t.short
fig, (ax, ax2) = plt.subplots(1, 2, figsize=(8.6, 3.8), gridspec_kw={"width_ratios": [3.2, 1.3]})
from matplotlib.colors import LinearSegmentedColormap
cm = LinearSegmentedColormap.from_list("b", ["#ffffff", C["a1"]])
ax.imshow(S, cmap=cm, vmin=0, vmax=6, aspect="auto")
for i in range(S.shape[0]):
    for j in range(S.shape[1]):
        ax.text(j, i, f"{S[i, j]:.0f}", ha="center", va="center", fontsize=9,
                color="white" if S[i, j] >= 4 else C["ink"])
ax.set_xticks(range(len(crit)))
labs = ["Orbit and\nLTAN", "Mass and\nenvelope", "Schedule\ncertainty", "Price", "Hazard\nacceptance", "Integration\nmaturity"]
ax.set_xticklabels([f"{c}\nw = {w:.2f}" for c, w in zip(labs, w0)], fontsize=7.2)
ax.set_yticks(range(len(short))); ax.set_yticklabels(short, fontsize=8)
ax.tick_params(length=0)
for s in ax.spines.values(): s.set_visible(False)
ax.text(-0.5, 2, "", fontsize=7)
ax.axhline(1.5, color="white", lw=0); 
ax.add_patch(plt.Rectangle((-0.5, 1.5), S.shape[1], 1, fill=False, hatch="///", ec=C["a2"], lw=0))
ax.set_title("Scores 1-5 (ISS row hatched: fails the mass and orbit gates)", fontsize=8.5, loc="left")
tot = S @ w0
rng = np.random.default_rng(20261201)
W = rng.dirichlet(np.ones(6), 2000)
T = W @ S.T
T = T.astype(float)
y = np.arange(len(short))
ax2.barh(y, tot, color=[C["a3"] if k == 0 else C["lg"] for k in range(len(short))], height=0.55)
lo = np.nanpercentile(T, 5, axis=0); hi = np.nanpercentile(T, 95, axis=0)
for k in range(len(short)):
    if k == 2: continue
    ax2.plot([lo[k], hi[k]], [k, k], color=C["ink"], lw=1.2)
ax2.set_yticks(y); ax2.set_yticklabels([]); ax2.invert_yaxis()
ax2.set_xlim(0, 5); ax2.set_xlabel("Weighted score (bar)\n5-95 % range, random weights", fontsize=7.5)
ax2.set_title("Total", fontsize=8.5, loc="left")
save(fig, "fig_v2_01_3_trade")
