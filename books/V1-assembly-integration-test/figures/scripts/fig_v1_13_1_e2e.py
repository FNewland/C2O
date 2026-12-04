#!/usr/bin/env python3
"""Figure 13.1 -- End-to-end test configuration for EOSAT-1 (schematic, no data)."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
OUT = VOL / "figures" / "out"
OUT.mkdir(parents=True, exist_ok=True)
for _f in sorted((REPO / "design" / "docs" / "assets" / "fonts").glob("Montserrat-*.ttf")):
    fm.fontManager.addfont(str(_f))
plt.rcParams.update({"font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
                     "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "white", "savefig.facecolor": "white", "savefig.dpi": 200,
                     "axes.edgecolor": "#1f1f1f", "axes.grid": True, "grid.color": "#bdbdbd",
                     "grid.linewidth": 0.5, "grid.alpha": 0.6, "legend.frameon": False})
INK, BLUE, ORANGE, GREEN, PURPLE, GREY, BAND = "#1f1f1f", "#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#6e6e6e", "#e8eef5"


def box(ax, x, y, w, h, text, fc="white", ec=INK, fs=8.5, weight="normal", ls="-"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fc, ec=ec, lw=1.1, ls=ls))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, weight=weight, color=INK, wrap=True)


def arrow(ax, x0, y0, x1, y1, text=None, color=INK, both=False, fs=7.5, off=(0, 0.12), ls="-"):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="<|-|>" if both else "-|>",
                                 mutation_scale=10, lw=1.0, color=color, ls=ls, shrinkA=2, shrinkB=2))
    if text:
        ax.text((x0 + x1) / 2 + off[0], (y0 + y1) / 2 + off[1], text, ha="center", va="center",
                fontsize=fs, color=color, bbox=dict(fc="white", ec="none", pad=0.5))


def blank(figsize, xlim, ylim):
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.axis("off")
    return fig, ax


def save(fig, name):
    p = OUT / f"{name}.png"
    fig.savefig(p, dpi=200, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print("wrote", p.relative_to(REPO))


def main():
    fig, ax = blank((7.4, 4.6), (0, 16), (0, 9))
    ax.add_patch(FancyBboxPatch((0.1, 0.2), 4.4, 8.0, boxstyle="round,pad=0.02,rounding_size=0.1", fc=BAND, ec="none"))
    ax.text(2.3, 8.45, "EOSAT-1 PFM (integration room)", ha="center", fontsize=8.5, weight="bold")
    box(ax, 0.35, 6.4, 3.9, 1.3, "S-band transceiver\n2025.0 / 2200.0 MHz")
    box(ax, 0.35, 4.6, 3.9, 1.3, "UHF beacon\n437.5 MHz, SID 11")
    box(ax, 0.35, 2.6, 3.9, 1.5, "OBC and flight\nsoftware")
    box(ax, 0.35, 0.5, 3.9, 1.6, "EPS and battery")
    arrow(ax, 2.3, 4.1, 2.3, 4.6); arrow(ax, 2.3, 2.1, 2.3, 2.6)
    box(ax, 6.0, 6.2, 3.8, 1.9, "RF SCOE: attenuators,\nnoise source, Doppler\nand level set-points")
    box(ax, 6.0, 3.6, 3.8, 1.9, "Ground station\n(compatibility test\nover a radiating link)", ls="--")
    box(ax, 6.0, 0.5, 3.8, 1.9, "Umbilical EGSE: power,\nbattery charge,\nsolar-array simulator")
    arrow(ax, 4.25, 7.1, 6.0, 7.1, "coax", both=True, off=(0, 0.25))
    arrow(ax, 4.25, 6.6, 6.0, 4.6, "shielded\nroom", both=True, ls="--", off=(0.1, -0.1))
    arrow(ax, 4.25, 1.3, 6.0, 1.45, "umbilical", both=True, off=(0, 0.3))
    box(ax, 11.3, 5.0, 4.5, 2.0, "smo-link gateway\nCCSDS frames and CLTUs,\nremote-site agent")
    box(ax, 11.3, 2.2, 4.5, 2.2, "MCS: TC manager, TM\nprocessor, AIT limit set,\nprocedure runner, archive")
    box(ax, 11.3, 0.3, 4.5, 1.2, "Simulator (software\nvalidation facility)", ls=":")
    arrow(ax, 9.8, 7.1, 11.3, 6.4, both=True)
    arrow(ax, 9.8, 4.6, 11.3, 5.4, both=True, ls="--")
    arrow(ax, 13.55, 5.0, 13.55, 4.4, both=True)
    arrow(ax, 9.8, 1.45, 11.3, 2.6, both=True)
    arrow(ax, 13.55, 1.5, 13.55, 2.2, both=True, ls=":")
    ax.text(13.55, 8.3, "Operations team with its\nown database and cards", ha="center", fontsize=8, style="italic")
    arrow(ax, 13.55, 7.75, 13.55, 7.0)
    save(fig, "fig_v1_13_1_e2e")


if __name__ == "__main__":
    main()
