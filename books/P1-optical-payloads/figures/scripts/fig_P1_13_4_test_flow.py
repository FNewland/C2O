#!/usr/bin/env python3
"""Fig 13.4 -- optical test flow from units to instrument to spacecraft (schematic)."""
from matplotlib.patches import FancyBboxPatch
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
ANA = HERE.parents[1] / "analysis"
INK, BLUE, ORANGE, GREEN, PURPLE, GREY = "#1f1f1f", "#1f4e79", "#c55a11", "#2e7d32", "#6a1b9a", "#6e6e6e"
def style():
    from matplotlib import font_manager as fm
    for f in sorted((HERE.parents[3] / "design/docs/assets/fonts").glob("Montserrat-*.ttf")):
        fm.fontManager.addfont(str(f))
    plt.rcParams.update({"font.family": ["Montserrat", "DejaVu Sans"], "mathtext.fontset": "dejavusans",
        "font.size": 9, "axes.edgecolor": INK, "axes.labelcolor": INK, "xtick.color": INK,
        "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False,
        "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
        "axes.grid": True, "grid.color": "#e0e0e0", "grid.linewidth": 0.6, "legend.frameon": False})
def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / f"{name}.png")

style()
fig, ax = plt.subplots(figsize=(7.4, 3.9)); ax.set_xlim(0, 12); ax.set_ylim(0, 6.2); ax.axis("off")
def box(x, y, w, h, t, fc="#e8eef5", fs=7.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04", fc=fc, ec=INK, lw=0.8))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs)
def arr(x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=0.9))
cols = [(0.1, "UNITS", ["Lens: element\nsurface + WFE", "Filters: SRF,\nAOI shift", "Detector:\nEMVA 1288 PTC", "Electronics:\nnoise, ADC"]),
        (3.2, "INSTRUMENT", ["Assemble, centre,\nfocus (bench)", "Baseline: MTF,\nradiometric, SRF,\ngeometric", "Vibration\n+ post-vib MTF/focus", "TVAC: focus vs T,\ndark vs T, function"]),
        (6.3, "INSTRUMENT (cont.)", ["Final performance\n(repeat baseline)", "Calibration file\n(Ch. 10)", "Contamination\nwitness check", "Acceptance review"]),
        (9.4, "SPACECRAFT", ["Integration,\nalignment to\nstar trackers", "Aliveness +\nfunctional (MCS)", "Spacecraft vib /\nTVAC: aliveness,\ndark, cooler", "Pre-ship\nfocus check"])]
for x, title, items in cols:
    ax.text(x + 1.2, 6.0, title, ha="center", fontsize=8, fontweight="bold", color=BLUE)
    for i, t in enumerate(items):
        y = 4.75 - i * 1.45
        box(x, y, 2.4, 1.05, t, fc="#fdf0e6" if "vib" in t.lower() or "TVAC" in t else "#e8eef5")
        if i < len(items) - 1:
            arr(x + 1.2, y, x + 1.2, y - 0.4)
for x in (2.5, 5.6, 8.7):
    arr(x, 0.35 + 0.5, x + 0.7, 5.3)
save(fig, "fig_P1_13_4_test_flow")
