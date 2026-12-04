#!/usr/bin/env python3
"""Figure 13.1 -- fidelity ladder of EPS element models (schematic): for array,
converter, battery and loads, the model levels used in this book, from the
energy-balance level of Chapter 12 to circuit and physics models, with the
level EOSAT-1's simulator uses marked."""
from s3a_style import apply, save, plt, INK, C, BAND
from matplotlib.patches import FancyBboxPatch

apply()
cols = ["Array", "Converter / MPPT", "Battery", "Loads"]
levels = [
    ["K constant x\nprojected area", "fixed efficiency", "energy bucket\n(Wh, linear OCV, R)", "orbit-average\nper mode"],
    ["K(T, age) per face,\nillumination fraction", "efficiency map\n(load, Vin, T)", "equivalent circuit\n(OCV table, R0 + RC)", "timeline of\nline powers"],
    ["single-diode I-V per\nstring, bypass diodes", "averaged switching\nmodel, MPPT algorithm", "ECM + thermal node\n+ ageing law", "unit current profile\nwith inrush"],
    ["cell physics, spectral\nresponse, radiation", "switched circuit\n(SPICE-level)", "electrochemical\n(SPM / DFN, PyBaMM)", "unit electrical\nmodel"],
]
sim_level = [1, 0, 0, 1]
fig, ax = plt.subplots(figsize=(7.6, 4.6))
ax.set_xlim(0, 4.6); ax.set_ylim(-0.3, 4.4); ax.axis("off")
for j, c in enumerate(cols):
    ax.text(0.65 + j * 1.0, 4.25, c, ha="center", va="center", fontsize=9, weight="bold")
names = ["1  budget", "2  time-stepped\n    energy", "3  circuit", "4  physics"]
for i in range(4):
    y = 0.15 + i * 1.0
    ax.text(4.25, y + 0.38, names[i], ha="left", va="center", fontsize=8, color=C[6])
    for j in range(4):
        x = 0.2 + j * 1.0
        fc = BAND if sim_level[j] == i else "white"
        lw = 1.6 if sim_level[j] == i else 0.8
        ax.add_patch(FancyBboxPatch((x, y), 0.9, 0.76, boxstyle="round,pad=0.01,rounding_size=0.05",
                                    fc=fc, ec=INK, lw=lw))
        ax.text(x + 0.45, y + 0.38, levels[i][j], ha="center", va="center", fontsize=6.9)
ax.annotate("", xy=(4.15, 3.9), xytext=(4.15, 0.1), arrowprops=dict(arrowstyle="->", color=C[6], lw=1))
ax.text(0.2, -0.2, "Shaded: level of the EOSAT-1 simulator's eps_basic model. Higher rows cost more inputs and run time.",
        fontsize=7.2, color=C[6])
save(fig, "fig_s3_13_1_fidelity")
