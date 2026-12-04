#!/usr/bin/env python3
"""Figure 1.1: orbit, OD and propulsion products against the ECSS phases and reviews.

Schematic; the data are the table below (phase, review, products), drawn from
ECSS-M-ST-10C (phases and reviews) and this volume's chapter plan (products).
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # noqa: E401
from s5_fig_ch01_04_common import apply_style, COLORS, plt, save
from matplotlib.patches import FancyBboxPatch

PHASES = [("0", "Mission\nanalysis", "MDR"), ("A", "Feasibility", "PRR"),
          ("B", "Preliminary\ndefinition", "SRR, PDR"), ("C", "Detailed\ndefinition", "CDR"),
          ("D", "Qualification\nand production", "QR, AR, ORR"),
          ("E", "Operations", "FRR, LRR,\nCRR, ELR"), ("F", "Disposal", "MCR")]
LANES = [
    ("Orbit design", ["orbit trade,\nfirst lifetime", "SSO/RGT choice,\nLTAN", "frozen e,\ndispersions",
                      "final orbit\nspec", "launch\nwindow, ICD", "acquisition,\nLTAN watch", "disposal\norbit"]),
    ("Orbit determination", ["", "accuracy\nneed", "OD concept,\nGNSS choice", "covariance\nanalysis",
                             "OD s/w\nvalidation", "routine OD,\nephemerides", "final OD"]),
    ("Manoeuvres and Δv", ["Δv first\nestimate", "Δv budget\n+ margins", "budget,\nCAM policy",
                           "burn design,\ninterlocks", "burn cards\nto O1", "burns, CAMs,\ncalibration",
                           "disposal\nburns"]),
    ("Propulsion", ["technology\nfamily", "trade,\nlayout", "module spec,\nMEOP", "qualification\nplan",
                    "proof, leak,\nhot fire", "monitoring,\nreserve", "depletion,\npassivation"]),
]


def main():
    apply_style()
    fig, ax = plt.subplots(figsize=(11.5, 5.2))
    ax.set_xlim(0, 7.6); ax.set_ylim(-0.2, len(LANES) + 1.35); ax.axis("off")
    for k, (ph, name, rev) in enumerate(PHASES):
        x = 0.6 + k
        ax.add_patch(FancyBboxPatch((x + 0.04, len(LANES) + 0.35), 0.92, 0.8, boxstyle="round,pad=0.02",
                                    fc=COLORS["accent"], ec="none"))
        ax.text(x + 0.5, len(LANES) + 0.86, f"Phase {ph}", ha="center", va="center", color="white",
                fontsize=9, weight="bold")
        ax.text(x + 0.5, len(LANES) + 0.55, name, ha="center", va="center", color="white", fontsize=7)
        ax.text(x + 0.5, -0.08, rev, ha="center", va="top", fontsize=7.5, color=COLORS["accent_2"])
    for j, (lane, items) in enumerate(LANES):
        y = len(LANES) - 1 - j
        ax.text(0.55, y + 0.45, lane, ha="right", va="center", fontsize=8.5, weight="semibold")
        for k, it in enumerate(items):
            if not it:
                continue
            x = 0.6 + k
            ax.add_patch(FancyBboxPatch((x + 0.05, y + 0.08), 0.9, 0.74, boxstyle="round,pad=0.02",
                                        fc=COLORS["band"] if j % 2 == 0 else COLORS["band_2"], ec=COLORS["grey_light"]))
            ax.text(x + 0.5, y + 0.45, it, ha="center", va="center", fontsize=6.8)
    ax.text(0.55, -0.08, "Reviews", ha="right", va="top", fontsize=8, color=COLORS["accent_2"], weight="semibold")
    save(fig, "fig_s5_01_1_lifecycle")


if __name__ == "__main__":
    main()
