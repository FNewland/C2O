#!/usr/bin/env python3
"""Figure 2.3 -- EOSAT-1 VCD coverage (requirements x verification events). Data: analysis/ch02_vcd_eosat1.py."""
import sys
import logging
import warnings
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
VOL = REPO / "books" / "V1-assembly-integration-test"
OUT = VOL / "figures" / "out"
sys.path.append(str(REPO / "tools" / "c2o_core" / "src"))
sys.path.append(str(VOL / "analysis"))
warnings.filterwarnings("ignore")
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
from c2o_core.plotting import apply_style, save, COLORS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402
apply_style()


def box(ax, x, y, w, h, txt, ec=None, fc="white", fs=8, lw=1.2, **kw):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02",
                                facecolor=fc, edgecolor=ec or COLORS["accent"], lw=lw))
    ax.text(x, y, txt, ha="center", va="center", fontsize=fs, **kw)


def arrow(ax, a, b, color=None, **kw):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="->", color=color or COLORS["ink"], lw=1, **kw))
import numpy as np
from matplotlib.colors import ListedColormap
from ch02_vcd_eosat1 import R, EVENTS, matrix
M = np.array(matrix())
fig, ax = plt.subplots(figsize=(9, 9.2))
ax.imshow(M, cmap=ListedColormap(["white", COLORS["accent"]]), aspect="auto")
ax.set_xticks(range(len(EVENTS))); ax.set_xticklabels([f"{e}  {n}" for e, n in EVENTS], rotation=60, ha="right", fontsize=7)
ax.set_yticks(range(len(R))); ax.set_yticklabels([f"{r[0]} " + (r[1] if len(r[1]) <= 40 else r[1][:39] + "…") for r in R], fontsize=7)
ax.set_xticks(np.arange(-.5, len(EVENTS)), minor=True); ax.set_yticks(np.arange(-.5, len(R)), minor=True)
ax.grid(which="minor", color=COLORS["grey_light"], lw=0.5); ax.grid(which="major", visible=False)
ax.tick_params(which="minor", length=0)
iv = [e for e, _ in EVENTS].index("V09")
ax.add_patch(plt.Rectangle((iv - .5, -.5), 1, len(R), fill=False, ec=COLORS["accent_2"], lw=2))
ax.text(iv, -1.2, "C2: no requirement", ha="center", fontsize=7, color=COLORS["accent_2"])
for rid, col in (("R05", COLORS["accent_2"]), ("R18", COLORS["accent_4"]), ("R25", COLORS["accent_4"])):
    i = [r[0] for r in R].index(rid)
    ax.add_patch(plt.Rectangle((-.5, i - .5), len(EVENTS), 1, fill=False, ec=col, lw=1.6))
ax.text(len(EVENTS) - .4, [r[0] for r in R].index("R05"), " C3", fontsize=7, color=COLORS["accent_2"], va="center")
for rid in ("R18", "R25"):
    ax.text(len(EVENTS) - .4, [r[0] for r in R].index(rid), " C4", fontsize=7, color=COLORS["accent_4"], va="center")
ax.set_xlim(-.5, len(EVENTS) + 0.6)
save(fig, "fig_v1_02_3_vcd_matrix", OUT, strict=False)
