#!/usr/bin/env python3
"""Figure 13.1: how a treaty article becomes an EOSAT-1 design requirement and an operations
step. Schematic; content from Chapter 13 (Outer Space Treaty Arts VI-IX, Registration
Convention Art. IV, ISED SMSE-009-26, ESSB-ST-U-007, O1 cards)."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # noqa: E401
from l2_fig_late_common import apply_style, COLORS, plt, save
from matplotlib.patches import FancyBboxPatch

COLS = ["Treaty\n(State obligation)", "National instrument\n(licence condition)",
        "Project requirement\n(SDMP, specification)", "Design feature /\nanalysis", "Operations\n(card, report)"]
ROWS = [
    ["OST Art. VI\nauthorisation and\ncontinuing supervision", "ISED D10: de-orbit\n≤ 5 yr after end of\noperational life",
     "DISP-01: residual\nlifetime < 5 yr at\nsolar minimum", "34.32 m/s to\n513 × 390 km;\n38 m/s reserve", "NOM-014\ndisposal burns"],
    ["OST Art. VI\n(+ Art. VII liability)", "ISED D11: P(disposal)\n≥ 0.90",
     "DISP-02: disposal\nchain reliability\n≥ 0.90 at EOL", "Series model\n0.92 at 2 yr\n(extension X-6)", "End-of-life\nreview (ELR)"],
    ["OST Art. IX\ndue regard", "ISED D4–D5: SSA\nregistration, current\norbit data",
     "CA-03: ephemeris\nshared, contact\nkept current", "GPS orbit,\nCAM allocation\n0.6 m/s", "NOM-004 CAM;\nEOL-003 Step 3"],
    ["Registration\nConvention Art. IV(3)", "Registry notice;\nISED removal\nnotice",
     "OPS-03: owner to\nre-entry named in\nclose-out", "Decay prediction\n1.46 / 4.17 yr", "EOL-003 Step 7"],
]


def main():
    apply_style()
    fig, ax = plt.subplots(figsize=(11.0, 5.6))
    nc, nr = len(COLS), len(ROWS)
    ax.set_xlim(0, nc); ax.set_ylim(-0.1, nr + 0.9); ax.axis("off")
    fills = [COLORS["band"], COLORS["band_2"], COLORS["band"], COLORS["band_2"], COLORS["band"]]
    for j, c in enumerate(COLS):
        ax.add_patch(FancyBboxPatch((j + 0.05, nr + 0.12), 0.9, 0.66, boxstyle="round,pad=0.02",
                                    fc=COLORS["accent"], ec="none"))
        ax.text(j + 0.5, nr + 0.45, c, ha="center", va="center", color="white", fontsize=8.2,
                weight="bold")
    for i, row in enumerate(ROWS):
        y = nr - 1 - i
        for j, t in enumerate(row):
            ax.add_patch(FancyBboxPatch((j + 0.07, y + 0.08), 0.86, 0.78, boxstyle="round,pad=0.02",
                                        fc=fills[j], ec=COLORS["grey_light"]))
            ax.text(j + 0.5, y + 0.47, t, ha="center", va="center", fontsize=7.2)
            if j < nc - 1:
                ax.annotate("", xy=(j + 1.07, y + 0.47), xytext=(j + 0.93, y + 0.47),
                            arrowprops=dict(arrowstyle="-|>", color=COLORS["accent_2"], lw=1.2))
    save(fig, "fig_l2_13_1_treaty_flow")


if __name__ == "__main__":
    main()
