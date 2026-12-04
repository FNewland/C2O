#!/usr/bin/env python3
"""Figure 3.3 -- temperature-range ladder (ECSS-E-ST-31 definitions) for the EOSAT-1 battery and OBC. Data: analysis/ch03_test_levels.py part E, GS-BPX, mcs/limits.yaml."""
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
units = {"Battery (BPX)": dict(pred=(5.0, 22.0), rating=(0.0, 45.0), red=(0.0, 45.0)),
         "OBC": dict(pred=(-12.6, 33.0), rating=(-25.0, 65.0), red=(-20.0, 70.0))}  # OBC rating per S2 X1
fig, axs = plt.subplots(1, 2, figsize=(11, 4.6), sharey=False)
for ax, (u, d) in zip(axs, units.items()):
    lo, hi = d["pred"]
    rows = [("Predicted (simulator network)", lo, hi, COLORS["accent"]),
            ("Acceptance: predicted +/- 5 K", lo - 5, hi + 5, COLORS["accent_3"]),
            ("Protoflight / qualification: +/- 10 K", lo - 10, hi + 10, COLORS["accent_2"]),
            ("MCS red limits", *d["red"], COLORS["accent_4"]),
            ("Unit rating" + (" (charge)" if "Battery" in u else " (S2 X1)"), *d["rating"], COLORS["grey"])]
    for k, (n, a, b, c) in enumerate(rows):
        y = len(rows) - k
        ax.plot([a, b], [y, y], color=c, lw=7, solid_capstyle="butt")
        ax.text(a, y + 0.32, f"{a:+.1f}", fontsize=7, ha="center"); ax.text(b, y + 0.32, f"{b:+.1f}", fontsize=7, ha="center")
    ax.set_xlim(-35, 90); ax.set_ylim(0.3, len(rows) + 0.8)
    ax.set_yticks([len(rows) - k for k in range(len(rows))]); ax.set_yticklabels([r[0] for r in rows], fontsize=8)
    ax.set_xlabel("Temperature (°C)"); ax.set_title(u, fontsize=10); ax.tick_params(axis="y", length=0)
    ax.grid(axis="y", visible=False)
    for x in (lo - 10,):
        ax.axvline(x, color=COLORS["accent_2"], lw=0.6, ls=":")
save(fig, "fig_v1_03_3_temp_ladder", OUT, strict=False)
