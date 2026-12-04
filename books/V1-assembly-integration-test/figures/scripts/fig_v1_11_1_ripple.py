#!/usr/bin/env python3
"""Fig. 11.3 -- Synthetic bus-ripple measurement on the 28.8 V bus (labelled synthetic): a 300 kHz converter
ripple, a 4 kHz load step and broadband noise, against the 200 mV (GEVS App. B, 12 V) and 480 mV scaled limits."""
import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools" / "c2o_core" / "src"))
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Circle, Polygon
try:
    from c2o_core.plotting import apply_style, COLORS
    apply_style()
except Exception:
    COLORS = {"ink": "#1f1f1f", "accent": "#1f4e79", "accent_2": "#c55a11", "accent_3": "#2e7d32", "accent_4": "#6a1b9a", "grey": "#6e6e6e", "grey_light": "#bdbdbd", "band": "#e8eef5"}

OUT = HERE.parent / "out" / "fig_v1_11_1_ripple.png"
rng = np.random.default_rng(7)
t = np.linspace(0, 1e-3, 20001)
v = 0.060 * np.sin(2 * np.pi * 300e3 * t) + 0.035 * np.sign(np.sin(2 * np.pi * 4e3 * t)) + rng.normal(0, 0.012, t.size)
burst = (t > 0.62e-3) & (t < 0.64e-3)
v[burst] += 0.11 * np.sin(2 * np.pi * 2e6 * t[burst]) * np.exp(-(t[burst] - 0.62e-3) / 5e-6)
fig, ax = plt.subplots(figsize=(7.5, 3.8))
ax.plot(t * 1e3, v * 1e3, color=COLORS["accent"], lw=0.6, label="synthetic ripple (1 MHz bandwidth)")
for lim, lab, col in ((100, "±100 mV (200 mV p-p, GEVS on 12 V)", COLORS["accent_2"]), (240, "±240 mV (480 mV p-p, scaled to 28.8 V)", COLORS["grey"])):
    ax.axhline(lim, color=col, ls="--", lw=1); ax.axhline(-lim, color=col, ls="--", lw=1, label=lab)
pp = v.max() - v.min()
ax.text(0.02, 205, f"measured {pp*1e3:.0f} mV p-p", fontsize=8)
ax.set_xlabel("Time (ms)"); ax.set_ylabel("Bus ripple (mV)"); ax.set_ylim(-300, 300)
ax.legend(loc="lower right", fontsize=7.5)
fig.tight_layout(); fig.savefig(OUT, dpi=200); print(OUT)
