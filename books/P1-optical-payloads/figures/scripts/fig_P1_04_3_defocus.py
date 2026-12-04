#!/usr/bin/env python3
"""Figure 4.3 -- diffraction MTF at Nyquist versus defocus, relative to focus, per band
(analysis/ch04_focus.json), with the quarter-wave depths of focus marked."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = HERE.parents[3]
sys.dont_write_bytecode = True   # no __pycache__ outside the volume (review 2026-12-03)
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core import plotting as cp  # noqa: E402
cp.apply_style()
import matplotlib.pyplot as plt  # noqa: E402

d = json.load(open(VOL / "analysis" / "ch04_focus.json"))["dof"]
fig, ax = plt.subplots(figsize=(7, 4.3))
cols = {"443": cp.COLORS["accent"], "560": cp.COLORS["accent_3"], "665": cp.COLORS["accent_4"], "865": cp.COLORS["accent_2"]}
for b, v in d.items():
    c = np.array(v["curve"])
    ax.plot(c[:, 0], c[:, 1], color=cols[b], label=f"{b} nm")
    ax.plot([v["dz_quarter_um"]], [v["ratio_at_quarter"]], "o", color=cols[b])
ax.axhline(0.9, color=cp.COLORS["grey"], ls=":", lw=0.9)
ax.text(45, 0.91, "10 % loss", fontsize=8, color=cp.COLORS["grey"])
ax.set_xlabel("Defocus (µm)")
ax.set_ylabel("MTF(Nyquist) / MTF at focus")
ax.set_xlim(0, 60)
ax.set_ylim(0, 1.02)
ax.legend(title="dots: ±2λN² (quarter wave)", fontsize=8, title_fontsize=8)
cp.save(fig, "fig_P1_04_3_defocus", VOL / "figures" / "out")
