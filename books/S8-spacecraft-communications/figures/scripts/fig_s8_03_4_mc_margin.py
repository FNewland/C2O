#!/usr/bin/env python3
"""Figure 3.4: Monte Carlo distribution of the HIGH-rung margin at Troll, 5 deg, with the
design value, the mean, mean - 2 sigma and the worst-case stack (analysis/ch03_margin_statistics.py)."""
import sys, subprocess
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
REPO = VOL.parents[1]
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
npz = VOL / "analysis" / "ch03_mc_samples.npz"
subprocess.run([sys.executable, str(VOL / "analysis" / "ch03_margin_statistics.py"), "--samples", str(npz)],
               check=True, capture_output=True)
d = np.load(npz)
apply_style()
fig, ax = plt.subplots(figsize=(7.6, 3.6))
ax.hist(d["dl"], bins=120, density=True, color=COLORS["accent"], alpha=0.6, lw=0)
for v, lab, c, ls in ((float(d["design"]), "design", COLORS["ink"], "-"),
                      (float(d["mean"]), "mean", COLORS["accent_3"], "-"),
                      (float(d["mean"] - 2 * d["sd"]), "mean − 2σ", COLORS["accent_2"], "--"),
                      (float(d["worst"]), "worst case", COLORS["accent_4"], ":")):
    ax.axvline(v, color=c, ls=ls, lw=1.4)
    ax.text(v, ax.get_ylim()[1] * 0.95, f" {lab}\n {v:.1f} dB", fontsize=7, color=c, va="top")
ax.set_xlabel("Margin, HIGH rung at Troll, 5° (dB)"); ax.set_ylabel("Probability density (1/dB)")
fig.tight_layout()
out = VOL / "figures" / "out" / "fig_s8_03_4_mc_margin.png"
fig.savefig(out, dpi=200, bbox_inches="tight"); print("wrote", out)
