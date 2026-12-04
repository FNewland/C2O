"""Figure 9.1: burn directions in the RSW (radial, along-track, cross-track) frame and the element each one changes. Schematic."""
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

fig, ax = plt.subplots(figsize=(7.2, 4.6))
ax.set_aspect("equal"); ax.axis("off"); ax.grid(False)
th = np.linspace(0, 2 * np.pi, 400)
ax.plot(3 * np.cos(th), 1.1 * np.sin(th), color=COLORS["grey_light"], lw=1.2)
ax.add_patch(plt.Circle((0, 0), 0.9, color=COLORS["band"], zorder=0))
ax.text(0, 0, "Earth", ha="center", va="center", fontsize=9, color=COLORS["grey"])
p = np.array([2.2, 0.75])
ax.plot(*p, "o", color=COLORS["ink"], ms=6)
def arrow(d, c, lab, off):
    ax.annotate("", xy=p + d, xytext=p, arrowprops=dict(arrowstyle="-|>", color=c, lw=2))
    ax.text(*(p + d + off), lab, color=c, fontsize=9, ha="left", va="center")
rhat = p / np.linalg.norm(p)
that = np.array([-rhat[1], rhat[0]])
arrow(1.1 * rhat, COLORS["accent_2"], "R: radial\nchanges e, ω; no secular drift", np.array([0.05, 0.25]))
arrow(1.3 * that, COLORS["accent"], "S: along-track (+X thrust\nin NOMINAL attitude)\nchanges a and e", np.array([-1.9, 0.45]))
arrow(np.array([0.9, -0.35]), COLORS["accent_3"], "W: cross-track (out of page)\nchanges i (at node), Ω (at poles)", np.array([0.1, -0.25]))
ax.annotate("", xy=p - 1.0 * that, xytext=p, arrowprops=dict(arrowstyle="-|>", color=COLORS["accent_4"], lw=2, ls="--"))
ax.text(*(p - 1.0 * that + np.array([-1.6, -0.25])), "retrograde: needs\n180° yaw of +X", color=COLORS["accent_4"], fontsize=9)
ax.set_xlim(-3.4, 5.2); ax.set_ylim(-1.6, 2.9)
save(fig, "fig_s5_09_1_burn_geometry", OUT, strict=False)
