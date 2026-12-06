"""Figure 13.1: former EOSAT-1 propulsion schematic (LMP-103S module, baseline until 2026-12-04; values in analysis/ch09_common.py FORMER_MONOPROP): tank, pressure transducer, filter, latch valves A/B in parallel, flow-control valve, catalyst-bed heater, thruster; inhibits marked. Schematic."""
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
from matplotlib.patches import FancyBboxPatch, Circle
fig, ax = plt.subplots(figsize=(7.4, 4.4)); ax.axis("off"); ax.grid(False); ax.set_aspect("equal")
def box(x, y, w, h, t, c=COLORS["band"]):
    ax.add_patch(FancyBboxPatch((x - w/2, y - h/2), w, h, boxstyle="round,pad=0.02", fc=c, ec=COLORS["ink"], lw=1))
    ax.text(x, y, t, ha="center", va="center", fontsize=8)
def line(xs, ys): ax.plot(xs, ys, color=COLORS["ink"], lw=1.4)
# tank
ax.add_patch(Circle((1.0, 2.2), 0.75, fc="white", ec=COLORS["ink"], lw=1.2))
ax.plot([0.27, 1.73], [2.5, 2.3], color=COLORS["accent_2"], lw=1.2, ls="--")
ax.text(1.0, 3.3, "N$_2$ ullage 237 cm$^3$, 22.0 bar", ha="center", fontsize=7)
ax.text(1.0, 1.62, "LMP-103S\n0.400 kg\n323 cm$^3$", ha="center", fontsize=7)
ax.text(1.0, 1.38, "560 cm$^3$ tank, diaphragm (assumed)", ha="center", va="top", fontsize=7, color=COLORS["grey"])
line([1.75, 2.4], [2.2, 2.2]); box(2.75, 2.2, 0.7, 0.45, "fill/drain\n+ PT", "white")
line([3.1, 3.5], [2.2, 2.2]); box(3.85, 2.2, 0.7, 0.45, "filter")
line([4.2, 4.5], [2.2, 2.2]); line([4.5, 4.5], [1.6, 2.8])
line([4.5, 4.9], [2.8, 2.8]); box(5.25, 2.8, 0.7, 0.45, "latch A\n(open)", COLORS["band_2"])
line([4.5, 4.9], [1.6, 1.6]); box(5.25, 1.6, 0.7, 0.45, "latch B\n(NC)", COLORS["band_2"])
line([5.6, 6.0], [2.8, 2.8]); line([5.6, 6.0], [1.6, 1.6]); line([6.0, 6.0], [1.6, 2.8])
line([6.0, 6.4], [2.2, 2.2]); box(6.75, 2.2, 0.7, 0.45, "FCV\n(NC)", COLORS["band_2"])
line([7.1, 7.45], [2.2, 2.2]); box(7.75, 2.2, 0.6, 0.6, "catbed\n12 W\nheater")
ax.add_patch(plt.Polygon([[8.05, 2.0], [8.05, 2.4], [8.75, 2.65], [8.75, 1.75]], fc="white", ec=COLORS["ink"]))
ax.text(8.5, 1.3, "nozzle, -X face\nthrust +X", ha="center", fontsize=7)
ax.text(5.25, 3.45, "parallel branches: either one open\nlets propellant through", ha="center", fontsize=7.5, color=COLORS["accent_2"])
ax.text(4.4, 0.6, "Series inhibits as configured: one latch branch + FCV (+ arm code in software, + EPS prop line)\n"
        "Latch A is open at power-on in the simulator (prop_basic). Valves shaded orange; PT = pressure transducer (0x0B01); catbed T = 0x0409", ha="center", fontsize=7.5)
ax.set_xlim(0, 9.2); ax.set_ylim(0.2, 3.7)
save(fig, "fig_s5_13_1_schematic", OUT, strict=False)
