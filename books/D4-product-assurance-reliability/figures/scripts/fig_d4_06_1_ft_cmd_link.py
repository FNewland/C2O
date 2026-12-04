#!/usr/bin/env python3
"""Figure 6.1 -- fault tree for loss of the EOSAT-1 command link."""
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
from matplotlib.patches import FancyBboxPatch, Polygon, Wedge
fig, ax = plt.subplots(figsize=(7.4, 4.2)); ax.set_axis_off(); ax.set_xlim(0, 10.2); ax.set_ylim(0, 6)

def box(x, y, txt, w=1.7, h=0.55, fc=BAND):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02", fc=fc, ec=BLUE, lw=0.9))
    ax.text(x, y, txt, ha="center", va="center", fontsize=6.6)

def gate(x, y, kind):
    if kind == "OR":
        ax.add_patch(Polygon([[x - 0.22, y - 0.18], [x, y + 0.22], [x + 0.22, y - 0.18], [x, y - 0.06]], closed=True, fc="white", ec=INK, lw=0.9))
    else:
        ax.add_patch(Wedge((x, y - 0.1), 0.22, 0, 180, fc="white", ec=INK, lw=0.9))
        ax.plot([x - 0.22, x + 0.22], [y - 0.1, y - 0.1], color=INK, lw=0.9)
    ax.text(x + 0.3, y, kind, fontsize=5.5, color=GREY, va="center")

def basic(x, y, txt):
    ax.add_patch(plt.Circle((x, y), 0.21, fc="white", ec=INK, lw=0.9))
    ax.text(x, y - 0.45, txt, ha="center", va="top", fontsize=6)

def line(x1, y1, x2, y2):
    ax.plot([x1, x1, x2, x2], [y1, (y1 + y2) / 2, (y1 + y2) / 2, y2], color=INK, lw=0.7)

box(5, 5.6, "No TC accepted > 48 h\n(by end of 3-year life)", w=2.6)
gate(5, 5.0, "OR"); line(5, 5.32, 5, 5.2)
tops = [(1.2, "Transponder pair lost\n(cold, toggle)"), (3.5, "Common cause\non transponders"), (6.0, "OBC A/B lost\n(cold)"), (8.75, "PDM A/B lost\n(obc, ttc_rx lines)")]
for x, t in tops:
    line(5, 4.8, x, 4.35)
    if "Common" in t:
        basic(x, 4.0, "CCF_X\n(beta x lambda)")
    else:
        box(x, 4.1, t, w=1.95)
pairs = [(1.2, ("XP", "XR", "SW_X")), (6.0, ("OA", "OB", "SW_O")), (8.75, ("PA", "PB", "SW_P"))]
for x, (a, b, s) in pairs:
    gate(x, 3.55, "OR"); line(x, 3.83, x, 3.75)
    for dx, kids in ((-0.58, (a, b)), (0.58, (a, s))):
        line(x, 3.35, x + dx, 2.95)
        gate(x + dx, 2.8, "AND")
        for ddx, k in ((-0.27, kids[0]), (0.27, kids[1])):
            line(x + dx, 2.6, x + dx + ddx, 2.25)
            basic(x + dx + ddx, 2.0, k)
ax.text(0.1, 0.7, "XP/OA/PA: primary unit fails.  XR/OB/PB: cold spare fails (dormant at 0.1 lambda, then operating).\n"
        "SW_*: switchover does not happen (command-loss toggle for the transponders; switchover path for OBC and PDM).\n"
        "Patch release failure is not an input: the stowed patches cost 6 dB, inside the computed uplink margin (Section 6.7).", fontsize=6.3, color=INK)
save(fig, "fig_d4_06_1_ft_cmd_link")
