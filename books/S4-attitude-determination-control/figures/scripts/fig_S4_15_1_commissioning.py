#!/usr/bin/env python3
"""Figure 15.1: EOSAT-1 AOCS commissioning dependency graph, LEOP to the
NOMINAL declaration (data: procedure NEXT: pointers and entry states, as read by
analysis/ch15_commissioning_order.py; manual 02_aocs.md section 8)."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; VOL = HERE.parents[1]; REPO = HERE.parents[3]
sys.path.insert(0, str(REPO/"tools/c2o_core/src"))
from c2o_core.plotting import apply_style, COLORS
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

apply_style()
cards = [("LEOP-007", "suite power-on\nDETUMBLE commanded", "mag, MTQ, GPS on"),
         ("LEOP-005", "B-dot -> COARSE_SUN\n(automatic)", "rates < 0.5 °/s, 30 s"),
         ("LEOP-006 / -003", "time sync, PVT,\nphase 5", "GPS fix >= 2"),
         ("COM-001 / -002", "EPS and TCS\ncheckout", "lines, heaters"),
         ("COM-004", "wheels enabled,\nNOMINAL commanded", "att_error < 5° in 900 s"),
         ("COM-003", "gyros on, ST in loop,\nbias calibration", "rate < 0.10 °/s gate"),
         ("COM-005", "mode truth table\nFINE gated", "fine_ready = 0"),
         ("COM-013", "closure, phase 6\nNOMINAL declared", "consolidated readback")]
fig, ax = plt.subplots(figsize=(7.4, 3.6)); ax.set_xlim(0, 16); ax.set_ylim(0, 7.2); ax.axis("off")
for i, (cid, what, go) in enumerate(cards):
    row = i // 4; col = i % 4
    x = 0.2 + col*4.0; y = 4.0 - row*3.6
    fc = COLORS["band"] if cid.startswith("LEOP") else COLORS["band_2"]
    ax.add_patch(FancyBboxPatch((x, y), 3.3, 2.6, boxstyle="round,pad=0.02,rounding_size=0.1", fc=fc, ec=COLORS["ink"], lw=0.9))
    ax.text(x+1.65, y+2.4, cid, ha="center", va="top", fontsize=8.8, weight="semibold")
    ax.text(x+1.65, y+1.75, what, ha="center", va="top", fontsize=7.2, linespacing=1.25)
    ax.text(x+1.65, y+0.42, "GO: " + go, ha="center", va="center", fontsize=6.6, color=COLORS["accent"])
    if col < 3:
        ax.annotate("", (x+4.0, y+1.3), (x+3.3, y+1.3), arrowprops=dict(arrowstyle="-|>", lw=1))
ax.text(8.0, 3.3, "row 1 continues into row 2.  Ruling Q16: COM-004 before COM-003 (wheels make the 0.10 °/s calibration gate reachable)",
        ha="center", fontsize=6.8, color=COLORS["accent_2"])
fig.tight_layout()
out = VOL/"figures/out/fig_S4_15_1_commissioning.png"; fig.savefig(out, dpi=200); print(out)
