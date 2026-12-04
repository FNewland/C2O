#!/usr/bin/env python3
"""Figure 12.2: EOSAT-1 model philosophy (series baseline: protoflight model plus engineering
models for avionics and imager, no separate QM; open simulator as the operations model)."""
import json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, save, COLORS, SERIES, plt  # noqa: E402
apply_style()
AN = HERE.parents[1] / "analysis"
fig, ax = plt.subplots(figsize=(10, 4.6)); ax.axis("off")
def box(x, y, t, w=2.2, h=0.8, c=COLORS["band"]):
    ax.add_patch(plt.Rectangle((x - w / 2, y - h / 2), w, h, fc=c, ec=COLORS["grey"], lw=0.7))
    ax.text(x, y, t, ha="center", va="center", fontsize=7.6)
def arr(a, b): ax.annotate("", b, a, arrowprops=dict(arrowstyle="->", color=COLORS["grey"], lw=0.9))
box(1.3, 3.2, "Imager EM\noptics + cooled FPA\nTVAC, imaging test", c="#fde0c8")
box(1.3, 1.8, "Avionics EM / FlatSat\nOBC, S-band, EPS boards\nsoftware integration")
box(1.3, 0.4, "Structural / thermal\nanalysis models\n(no STM built)", c="#f2f2f2")
box(4.6, 1.8, "Protoflight model (PFM)\nprotoflight levels and durations\nqualification + acceptance", w=2.6, h=1.0, c="#dbe5f1")
box(4.6, 3.4, "Open simulator\n(operations validation)", c="#e8f5e9")
box(8.0, 3.2, "QR\ndesign qualified, margins shown")
box(8.0, 1.8, "AR\nas-built = as-designed,\nno workmanship defects")
box(8.0, 0.4, "ORR\ncards validated on simulator")
arr((2.4, 3.2), (3.3, 2.1)); arr((2.4, 1.8), (3.3, 1.8)); arr((2.4, 0.4), (3.3, 1.5))
arr((5.9, 2.0), (6.9, 3.1)); arr((5.9, 1.8), (6.9, 1.8)); arr((5.7, 3.4), (6.9, 0.5))
ax.text(1.3, 3.85, "TRL 5 -> 6 (CDR)", ha="center", fontsize=7.5, color=COLORS["accent_2"])
ax.set_xlim(0, 9.4); ax.set_ylim(-0.2, 4.1)
save(fig, "fig_d2_12_2_models", HERE.parent / "out", strict=False)
