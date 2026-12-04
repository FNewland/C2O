#!/usr/bin/env python3
"""Fig 11.1 -- verification flow for launch: requirement -> method -> event ->
evidence -> VCD line -> MRR / FRR / LRR, with the nonconformance and waiver
branches. Diagram only; no data."""
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

VOL = pathlib.Path(__file__).resolve().parents[2]
ROOT = VOL.parents[1]
sys.path.insert(0, str(ROOT / "tools/c2o_core/src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402
apply_style()
fig, ax = plt.subplots(figsize=(8.6, 4.4))
ax.set_xlim(0, 100); ax.set_ylim(0, 50); ax.axis("off")


def box(x, y, w, h, t, fc=COLORS["white"], fs=7.8):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1",
                                fc=fc, ec=COLORS["ink"], lw=1))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs)


def arrow(p, q, c=COLORS["ink"], ls="-", rad=0.0):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=10, color=c, lw=1,
                                 ls=ls, connectionstyle=f"arc3,rad={rad}"))


top = 33
steps = [(1, "Launch\nrequirement\n(guide, dispenser,\nCDS, range)"), (20, "Method\nT / A / R / I\nand level"),
         (39, "Verification\nevent\n(test, analysis,\nreview)"), (58, "Evidence\nreport, log,\nphotos, witness"),
         (77, "VCD line\nclosed / open /\nwaiver")]
for x, t in steps:
    box(x, top, 15, 12, t, fc=COLORS["band"] if x in (1, 77) else COLORS["white"])
for (x1, _), (x2, _) in zip(steps[:-1], steps[1:]):
    arrow((x1 + 15.6, top + 6), (x2 - 0.6, top + 6))
rev = [(16, "MRR\nevidence complete,\nopen items listed"), (44, "FRR\nopen items closed\nor accepted"),
       (72, "LRR / readiness\nletters\nGO poll")]
for x, t in rev:
    box(x, 6, 18, 11, t, fc=COLORS["band_2"])
arrow((34.6, 11.5), (43.4, 11.5)); arrow((62.6, 11.5), (71.4, 11.5))
# VCD status feeds the reviews: route round the right-hand side and along the bottom
ax.plot([92.6, 97, 97, 25, 25], [39, 39, 1.5, 1.5, 4.0], color=COLORS["ink"], lw=1)
arrow((25, 3.0), (25, 5.4))
ax.text(96.2, 30, "VCD status\nat each review", fontsize=7, ha="right", va="top")
box(44, 20.5, 18, 7, "Nonconformance:\nrework and retest", fs=7.2)
box(71, 20.5, 15, 7, "Waiver or deviation\n(provider + range)", fs=7.0)
arrow((65.5, top - 0.6), (58, 28.1), c=COLORS["accent_2"], ls="--")
arrow((44, 24.0), (42, top - 0.6), c=COLORS["accent_2"], ls="--")
arrow((62.6, 24.0), (70.4, 24.0), c=COLORS["accent_4"], ls="--")
arrow((80, 28.1), (82, top - 0.6), c=COLORS["accent_4"], ls="--")
ax.text(63.5, 29.4, "fail", fontsize=7.2, color=COLORS["accent_2"])
ax.text(63.2, 25.0, "accept", fontsize=7.0, color=COLORS["accent_4"])
fig.savefig(VOL / "figures/out/fig_v2_11_1_vflow.png", dpi=200, bbox_inches="tight")
print("wrote fig_v2_11_1_vflow.png")
