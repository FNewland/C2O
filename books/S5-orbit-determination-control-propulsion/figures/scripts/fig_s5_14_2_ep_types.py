"""Figure 14.2: principle of the four electric thruster families (resistojet, gridded ion, Hall, electrospray/FEEP), redrawn from first principles. Schematic."""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
REPO = HERE.parents[4]
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
sys.path.insert(0, str(VOL / "analysis"))
import numpy as np
import matplotlib.pyplot as plt
from c2o_core.plotting import apply_style, save, COLORS
apply_style()
OUT = VOL / "figures" / "out"
def J(name):
    return json.loads((VOL / "analysis" / f"{name}_out.json").read_text())
from matplotlib.patches import Rectangle
fig, axs = plt.subplots(1, 4, figsize=(10, 3.0))
titles = ["Resistojet", "Gridded ion", "Hall effect", "Electrospray / FEEP"]
notes = ["heater raises gas T;\nnozzle converts heat\nv ~ sqrt(T/M)", "ions from a plasma,\naccelerated across\ngrids at voltage V;\nneutraliser", "axial E, radial B;\nelectrons trapped in\nazimuthal E x B drift;\nions accelerated", "ions from a liquid\nmetal or ionic-liquid\nmeniscus in a strong\nfield; neutraliser"]
for ax, t, n in zip(axs, titles, notes):
    ax.axis("off"); ax.grid(False); ax.set_xlim(0, 4); ax.set_ylim(0, 4)
    ax.set_title(t, fontsize=10)
    ax.text(2, 0.55, n, ha="center", va="center", fontsize=7.5)
a = axs[0]; a.add_patch(Rectangle((0.4, 2.0), 1.6, 0.8, fc=COLORS["band_2"], ec=COLORS["ink"])); a.text(1.2, 2.4, "heated\nchamber", ha="center", va="center", fontsize=7)
a.add_patch(plt.Polygon([[2.0, 2.15], [2.0, 2.65], [3.4, 3.1], [3.4, 1.7]], fc="white", ec=COLORS["ink"])); a.annotate("", (3.9, 2.4), (3.4, 2.4), arrowprops=dict(arrowstyle="-|>"))
a = axs[1]; a.add_patch(Rectangle((0.4, 1.6), 1.6, 1.6, fc=COLORS["band"], ec=COLORS["ink"])); a.text(1.2, 2.4, "plasma", ha="center", fontsize=7)
for x in (2.15, 2.45): a.plot([x, x], [1.6, 3.2], color=COLORS["ink"], lw=2, ls=(0, (2, 1)))
a.text(2.3, 3.35, "+  -", ha="center", fontsize=8); a.annotate("", (3.6, 2.4), (2.6, 2.4), arrowprops=dict(arrowstyle="-|>")); a.text(3.1, 2.6, "ions", fontsize=7)
a.plot(3.4, 1.4, "o", color=COLORS["accent_2"]); a.text(3.5, 1.2, "e$^-$", fontsize=7)
a = axs[2]
for y in (1.6, 2.9): a.add_patch(Rectangle((0.6, y), 1.8, 0.35, fc=COLORS["grey_light"], ec=COLORS["ink"]))
a.text(1.5, 2.45, "annular channel\n(anode at back)", ha="center", va="center", fontsize=7); a.annotate("", (3.7, 2.4), (2.5, 2.4), arrowprops=dict(arrowstyle="-|>")); a.text(2.8, 2.6, "ions", fontsize=7)
a.text(1.5, 3.45, "B radial", ha="center", fontsize=7, color=COLORS["accent"])
a = axs[3]; a.add_patch(plt.Polygon([[0.6, 1.8], [0.6, 3.0], [2.0, 2.45], [2.0, 2.35]], fc=COLORS["band"], ec=COLORS["ink"])); a.text(1.0, 2.4, "emitter", fontsize=7, va="center")
a.plot([2.4, 2.4], [1.7, 2.25], color=COLORS["ink"], lw=2); a.plot([2.4, 2.4], [2.55, 3.1], color=COLORS["ink"], lw=2); a.text(2.4, 3.25, "extractor", ha="center", fontsize=7)
a.annotate("", (3.7, 2.4), (2.1, 2.4), arrowprops=dict(arrowstyle="-|>"))
fig.tight_layout()
save(fig, "fig_s5_14_2_ep_types", OUT, strict=False)
