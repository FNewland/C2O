"""Figure 11.1: encounter-plane geometry of the synthetic EOSAT-1 conjunction: combined covariance ellipses,
miss vector, hard-body disc (enlarged), and the projected along-track direction (analysis/ch11_pc.py)."""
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
import ch11_pc as pc
P, m = pc.P, pc.m
w, V = np.linalg.eigh(P)
fig, ax = plt.subplots(figsize=(7.2, 4.4))
t = np.linspace(0, 2 * np.pi, 300)
for k, c in ((1, COLORS["accent"]), (2, COLORS["accent"]), (3, COLORS["grey"])):
    e = V @ (k * np.sqrt(w)[:, None] * np.vstack([np.cos(t), np.sin(t)]))
    ax.plot(e[1], e[0], color=c, lw=1.2 if k < 3 else 0.8)
    ax.text(e[1][75], e[0][75], f"{k}σ", fontsize=8, color=c)
ax.plot(0, 0, "+", color=COLORS["ink"], ms=10)
ax.annotate("", xy=(m[1], m[0]), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=COLORS["accent_2"], lw=1.8))
ax.annotate(f"miss vector {np.linalg.norm(m):.1f} m\n(radial {m[0]:.0f} m, horizontal {m[1]:.0f} m)", xy=(m[1] / 2, m[0] / 2), xytext=(40, 45),
            color=COLORS["accent_2"], fontsize=8, arrowprops=dict(arrowstyle="-", color=COLORS["accent_2"]))
ax.add_patch(plt.Circle((m[1], m[0]), 5 * pc.HBR, color=COLORS["accent_2"], alpha=0.3))
ax.annotate("hard-body disc, HBR 1 m (drawn ×5)", xy=(m[1], m[0] - 5), xytext=(60, -55), fontsize=8, color=COLORS["accent_2"],
            arrowprops=dict(arrowstyle="-", color=COLORS["accent_2"]))
ax.annotate("", xy=(120 * float(pc.Tp @ pc.e2), 0), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=COLORS["accent_3"], lw=1.4, ls="--"))
ax.annotate("120 m along-track shift of EOSAT-1\nmoves the miss point 41 m", xy=(41, 0), xytext=(-260, -55), fontsize=8, color=COLORS["accent_3"],
            arrowprops=dict(arrowstyle="-", color=COLORS["accent_3"]))
ax.set_xlabel("encounter-plane horizontal axis (m)"); ax.set_ylabel("radial axis (m)")
ax.set_xlim(-280, 280); ax.set_ylim(-75, 75)
save(fig, "fig_s5_11_1_encounter", OUT, strict=False)
