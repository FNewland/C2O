"""Figure 3.1: instruction flow through a five-stage and a seven-stage in-order pipeline,
with the bubbles left by a taken branch resolved in the execute stage (schematic)."""
from _s6style_ch01_04 import *
import matplotlib.pyplot as plt

style()
fig, axs = plt.subplots(2, 1, figsize=(7.2, 5.8))
cols = [BLUE, ORANGE, GREEN, PURPLE, GOLD, TEAL, GREY]


def draw(ax, nst, names, ex, title):
    ncyc = 12
    nsq = ex - 1                       # instructions fetched before the branch resolves
    res = 2 + ex - 1                   # cycle (1-based) in which the branch resolves
    rows = [("i1", 1, None), ("i2 (branch)", 2, None)]
    rows += [(f"i{3 + k} (squashed)", 3 + k, res) for k in range(nsq)]
    rows += [("target", res + 1, None)]
    ax.set_xlim(-2.6, ncyc); ax.set_ylim(-0.7, len(rows) + 0.2); ax.axis("off")
    ax.set_title(title, fontsize=9, loc="left")
    for r, (nm, c0, stop) in enumerate(rows):
        y = len(rows) - 1 - r
        ax.text(-0.2, y + 0.35, nm, ha="right", va="center", fontsize=7.5)
        for st in range(nst):
            cyc = c0 + st
            if cyc > ncyc:
                break
            x = cyc - 1
            bubble = stop is not None and cyc > stop
            fc = "white" if bubble else cols[st % len(cols)]
            ec = GREY if bubble else cols[st % len(cols)]
            ax.add_patch(plt.Rectangle((x, y), 0.95, 0.7, fc=fc, ec=ec, lw=0.8))
            ax.text(x + 0.47, y + 0.35, "" if bubble else names[st], ha="center", va="center",
                    fontsize=6.5, color="white")
    for c in range(ncyc):
        ax.text(c + 0.47, -0.5, str(c + 1), ha="center", fontsize=6.5, color=GREY)
    ax.text(-0.2, -0.5, "cycle", ha="right", fontsize=6.5, color=GREY)


draw(axs[0], 5, ["IF", "ID", "EX", "MEM", "WB"], 3, "(a) Five stages (LEON2 class): taken branch resolved in EX (stage 3), 2 slots lost")
draw(axs[1], 7, ["1", "2", "3", "4", "5", "6", "7"], 4, "(b) Seven stages (LEON3 class): branch resolved in stage 4, 3 slots lost (stages numbered)")
fig.tight_layout()
save(fig, "fig_S6_03_1_pipelines")
