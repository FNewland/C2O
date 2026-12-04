#!/usr/bin/env python3
"""Figure 5.3 -- ECSS criticality matrix with the EOSAT-1 FMECA rows."""
import contextlib, importlib.util, io, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

VOL = Path(__file__).resolve().parents[2]
OUT = VOL / "figures" / "out"
INK, BLUE, ORANGE, GREEN, PURPLE, GREY, BAND = "#1f1f1f", "#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#6e6e6e", "#e8eef5"
_fams = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                     "axes.edgecolor": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": "white",
                     "axes.facecolor": "white", "savefig.facecolor": "white"})


def load(name):
    spec = importlib.util.spec_from_file_location(name, VOL / "analysis" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    argv, sys.argv = sys.argv, [str(spec.origin)]
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)
    sys.argv = argv
    return mod


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / f"{name}.png")
import numpy as np
m = load("ch05_fmeca")
fig, ax = plt.subplots(figsize=(6.4, 4.0))
for sn in range(1, 5):
    for pn in range(1, 5):
        cn = sn * pn
        ax.add_patch(plt.Rectangle((pn - 0.5, sn - 0.5), 1, 1, fc="#fdf0e6" if cn >= 6 else "white", ec=GREY, lw=0.6))
        ax.text(pn + 0.4, sn + 0.4, f"CN {cn}", ha="right", va="top", fontsize=6.5, color=GREY)
cells = {}
for t in m.table:
    cells.setdefault((t["PN"], t["SN"]), []).append(t["id"])
for (pn, sn), ids in cells.items():
    txt = ", ".join(ids)
    import textwrap
    ax.text(pn, sn - 0.05, "\n".join(textwrap.wrap(txt, 26)), ha="center", va="center", fontsize=5.6, color=BLUE)
ax.set_xlim(0.5, 4.5); ax.set_ylim(0.5, 4.5)
ax.set_xticks([1, 2, 3, 4], ["1\nP <= 1e-5", "2\n1e-5 to 1e-3", "3\n1e-3 to 1e-1", "4\nP > 1e-1"])
ax.set_yticks([1, 2, 3, 4], ["1 minor", "2 major", "3 critical", "4 catastrophic"])
ax.set_xlabel("Probability number PN (failure-mode probability over 3 years)")
ax.set_ylabel("Severity number SN")
ax.spines[["left", "bottom"]].set_visible(False); ax.tick_params(length=0)
save(fig, "fig_d4_05_3_crit_matrix")
