#!/usr/bin/env python3
"""Figure 8.3 -- EOSAT-1 inhibit schematic (configs plus extension X8)."""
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
from matplotlib.patches import FancyBboxPatch
fig, ax = plt.subplots(figsize=(7.4, 3.8)); ax.set_axis_off(); ax.set_xlim(0, 12.1); ax.set_ylim(0, 6)
def box(x, y, t, w=1.5, h=0.6, fc=BAND, ec=BLUE):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02", fc=fc, ec=ec, lw=0.9))
    ax.text(x, y, t, ha="center", va="center", fontsize=6.2)
def sw(x, y, t, col=INK):
    ax.plot([x - 0.3, x - 0.05], [y, y], color=col, lw=1); ax.plot([x - 0.05, x + 0.25], [y, y + 0.22], color=col, lw=1)
    ax.plot([x + 0.3, x + 0.5], [y, y], color=col, lw=1); ax.text(x + 0.1, y - 0.3, t, ha="center", va="top", fontsize=5.8, color=col)
box(0.9, 3.0, "Battery\n100 Wh, 8S1P")
ax.plot([1.65, 2.0], [3, 3], color=INK); sw(2.3, 3, "RBF pin\n(out in flight)", GREY)
ax.plot([2.8, 3.1], [3, 3], color=INK); sw(3.4, 3, "SW-A\n(positive)")
ax.plot([3.9, 4.2], [3, 3], color=INK); sw(4.5, 3, "SW-B\n(positive)")
ax.plot([5.0, 5.4], [3, 3], color=INK); box(6.1, 3.0, "EPS / PDM\nbus", w=1.3)
# return (ground leg) with the third separation switch, SW-C (series baseline, V2 extension X2)
ax.plot([0.9, 0.9, 3.1], [2.7, 1.75, 1.75], color=INK); sw(3.4, 1.75, "SW-C\n(return)")
ax.plot([3.9, 6.1, 6.1], [1.75, 1.75, 2.7], color=INK); ax.text(4.9, 1.83, "battery return", fontsize=5.8, color=GREY, ha="center")
outs = [(5.4, "obc (no switch)", None, "OBC: bootloader start;\nseparation timer 30 min"),
        (4.4, "ttc_rx (no switch)", None, "S-band RX and UHF beacon\n(beacon_tx_on default true)"),
        (3.4, "ttc_tx (default OFF)", "line switch", "S-band TX/PA;\nauto-off 300 s"),
        (2.4, "burn-wire enable (X8)", "enable switch", "wings, S-band patches,\nUHF dipole, mag boom"),
        (1.4, "prop (default OFF)", "line switch", "iodine thruster: heater off,\nHV enable, arm code in 300 s")]
for y, name, s, tgt in outs:
    ax.plot([6.75, 7.2, 7.2], [3, 3, y], color=INK, lw=0.7); ax.plot([7.2, 7.6], [y, y], color=INK, lw=0.7)
    if s:
        sw(7.9, y, s, ORANGE); ax.plot([8.4, 9.5], [y, y], color=INK, lw=0.7)
    else:
        ax.plot([7.6, 9.5], [y, y], color=INK, lw=0.7)
    ax.text(7.25, y + 0.1, name, fontsize=5.8, color=BLUE)
    box(10.85, y, tgt, w=2.7, h=0.7, fc="white")
ax.text(0.2, 0.4, "Black: hardware inhibits in the battery-to-bus path (X8; two in the positive line, one in the return).  Orange: hardware switches on individual lines.\n"
        "Timers and software defaults are shown in the load boxes; CDS 2.3.7.2 does not count a timer as an inhibit.", fontsize=6.3)
save(fig, "fig_d4_08_3_inhibits")
