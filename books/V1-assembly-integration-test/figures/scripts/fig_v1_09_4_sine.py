#!/usr/bin/env python3
"""Fig. 9.4 -- Protoflight sine profile (1.25 x 1.5 g lateral, SPX-RPUG Table 4-2) with the
displacement-limited segment below the crossover for a 12.7 mm 0-pk stroke (NUMBERS H2)."""
import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools" / "c2o_core" / "src"))
import numpy as np
import matplotlib.pyplot as plt
try:
    from c2o_core.plotting import apply_style, COLORS
    apply_style()
except Exception:
    COLORS = {"ink": "#1f1f1f", "accent": "#1f4e79", "accent_2": "#c55a11", "accent_3": "#2e7d32", "grey": "#6e6e6e", "grey_light": "#bdbdbd", "band": "#e8eef5"}
OUT = HERE.parent / "out" / "fig_v1_09_4_sine.png"
G0 = 9.80665; a = 1.875; d = 12.7e-3
f = np.geomspace(5, 100, 1000)
a_disp = d * (2 * np.pi * f) ** 2 / G0
prof = np.minimum(a, a_disp)
fc = math.sqrt(a * G0 / d) / (2 * math.pi)
fig, ax = plt.subplots(figsize=(7.5, 4.2))
ax.loglog(f, np.full_like(f, a), color=COLORS["grey"], ls=":", lw=1.2, label="1.25 × MPE (1.875 g)")
ax.loglog(f, a_disp, color=COLORS["accent_2"], ls="--", lw=1.2, label="12.7 mm 0-pk stroke limit")
ax.loglog(f, prof, color=COLORS["accent"], label="test profile")
ax.axvline(fc, color=COLORS["ink"], lw=0.8)
ax.text(fc * 1.04, 0.25, f"crossover {fc:.2f} Hz", fontsize=8)
ax.set_xlim(5, 100); ax.set_ylim(0.2, 5)
ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Input acceleration (g, 0-pk)")
ax.legend(loc="lower right", fontsize=8)
fig.tight_layout(); fig.savefig(OUT, dpi=200); print(OUT)
