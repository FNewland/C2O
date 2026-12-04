#!/usr/bin/env python3
"""Figure 4.4 -- polychromatic optics x detector MTF at Nyquist across the field for
the wavefront-error allocation (analysis/ch04_focus.json, "field_mtf")."""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = HERE.parents[3]
sys.dont_write_bytecode = True   # no __pycache__ outside the volume (review 2026-12-03)
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core import plotting as cp  # noqa: E402
cp.apply_style()
import matplotlib.pyplot as plt  # noqa: E402

d = json.load(open(VOL / "analysis" / "ch04_focus.json"))["field_mtf"]
fig, ax = plt.subplots(figsize=(7, 4.3))
cols = {"443": cp.COLORS["accent"], "560": cp.COLORS["accent_3"], "665": cp.COLORS["accent_4"], "865": cp.COLORS["accent_2"]}
for b, v in d.items():
    f = [x * 14.928 for x in v["field"]]
    ax.plot(f, v["mtf_optics_det"], "o-", color=cols[b], label=f"{b} nm, allocation model")
    x = 90.909e3 * int(b) * 1e-9 * 2.8
    dl = 2 / math.pi * (math.acos(x) - x * math.sqrt(1 - x * x)) * 2 / math.pi
    ax.plot([0, 14.928], [dl, dl], ls=":", color=cols[b], lw=1)
    ax.plot([0, 14.928], [dl * 0.75] * 2, ls="--", color=cols[b], lw=0.8)
ax.set_xlabel("Field angle (deg)")
ax.set_ylabel("Optics × detector MTF at Nyquist")
ax.text(0.2, 0.555, "dotted: diffraction limit; dashed: 0.75 × diffraction (A-01)", fontsize=8)
ax.set_ylim(0.3, 0.58)
ax.legend(fontsize=8, loc="lower left")
cp.save(fig, "fig_P1_04_4_mtf_field", VOL / "figures" / "out")
