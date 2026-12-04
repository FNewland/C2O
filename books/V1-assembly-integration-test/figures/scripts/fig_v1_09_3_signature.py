#!/usr/bin/env python3
"""Fig. 9.3 -- Pre/post low-level signature (synthetic SDOF: 100 Hz Q 10 before, 92 Hz Q 8 after)."""
import sys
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
OUT = HERE.parent / "out" / "fig_v1_09_3_signature.png"
f = np.geomspace(20, 2000, 4000)
def T(fn, q):
    z = 1 / (2 * q); r = f / fn
    return np.sqrt((1 + (2 * z * r) ** 2) / ((1 - r ** 2) ** 2 + (2 * z * r) ** 2))
pre, post = T(100, 10), T(92, 8)
fig, ax = plt.subplots(figsize=(7.5, 4.2))
ax.axvspan(90, 110, color=COLORS["band"], label="±10 % of pre-test f₁")
ax.axhspan(pre.max() * 0.7, pre.max() * 1.3, xmin=0, xmax=1, color="#fdf0e6", alpha=0.7, label="±30 % of pre-test peak")
ax.loglog(f, pre, color=COLORS["accent"], label="pre-test (synthetic)")
ax.loglog(f, post, color=COLORS["accent_2"], ls="--", label="post-test (synthetic)")
ax.set_xlim(20, 2000); ax.set_ylim(0.05, 20)
ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Transmissibility (response / input)")
ax.legend(loc="lower left", fontsize=8)
ax.annotate("f₁ −8.1 %, peak −19.7 %:\nboth inside the criteria", xy=(92, post.max()), xytext=(250, 6), fontsize=8,
            arrowprops=dict(arrowstyle="->", color=COLORS["ink"]))
fig.tight_layout(); fig.savefig(OUT, dpi=200); print(OUT)
