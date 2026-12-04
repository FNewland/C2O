#!/usr/bin/env python3
"""Figure 13.1: EOSAT-1 AOCS software functional chain and its rates
(data: sim aocs_basic.AOCSBasicModel.tick order; aocs.yaml integration.h_s)."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; VOL = HERE.parents[1]; REPO = HERE.parents[3]
sys.path.insert(0, str(REPO/"tools/c2o_core/src"))
from c2o_core.plotting import apply_style, COLORS
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

apply_style()
fig, ax = plt.subplots(figsize=(7.2, 4.2)); ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")


def box(x, y, w, h, title, body, fc):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fc, ec=COLORS["ink"], lw=0.9))
    ax.text(x+w/2, y+h-0.18, title, ha="center", va="top", fontsize=8.6, weight="semibold")
    ax.text(x+w/2, y+h-0.52, body, ha="center", va="top", fontsize=7.0, linespacing=1.25)


def arrow(x0, y0, x1, y1, txt=None, dy=0.12):
    ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="-|>", lw=1.0, color=COLORS["ink"]))
    if txt:
        ax.text((x0+x1)/2, (y0+y1)/2+dy, txt, ha="center", fontsize=6.6, color=COLORS["grey"])

B = COLORS["band"]; B2 = COLORS["band_2"]
box(0.1, 2.2, 1.75, 1.9, "Sensors", "ST1/ST2 quaternion\ngyro rate, bias comp.\nmagnetometer, 6 CSS\nGPS PVT", B)
box(2.15, 2.2, 1.75, 1.9, "Determination", "MEKF6 (ST + gyro)\nTRIAD (CSS + mag)\nknowledge 3σ\ninnovation gate", B)
box(4.2, 2.2, 1.75, 1.9, "Guidance", "reference q, ω:\nLVLH nadir, sun,\ninertial, slew\nprofile (SLERP)", B)
box(6.25, 2.2, 1.75, 1.9, "Control", "quaternion PD + FF\nFINE integral\nB-dot, mag. sun law\ncross-product dump", B)
box(8.3, 2.2, 1.6, 1.9, "Actuation", "pseudo-inverse\n+ null-space bias\ntorque clamp\nrod dipole clamp", B)
for x in (1.85, 3.9, 5.95, 8.0):
    arrow(x, 3.15, x+0.3, 3.15)
box(2.15, 4.55, 5.85, 1.25, "Mode management and AOCS FDIR",
    "ten modes, guards, dwell times, emergency rate check,\nfine-ready mask (0x02C5), "
    "desat entry at 70 % envelope; FDIR rules (fdir.yaml)", B2)
box(0.1, 0.2, 3.6, 1.45, "Telecommand / telemetry",
    "PUS S8.1 functions 0-15, 84-91, 96 (AOCS_SET_MODE ...)\nS3 housekeeping SID 2 and SID 7 (4 s each)\nS5 events 0x0200-0x0212, S20 parameters", B2)
box(4.2, 0.2, 5.7, 1.45, "Plant (truth model in the simulator)",
    "RK4 rigid body + wheel gyroscopic coupling, h = 0.5 s sub-steps\nwheel lag and friction, rod clamp; four disturbance torques\n"
    "control and disturbance torques recomputed every sub-step", COLORS["white"])
arrow(9.1, 2.2, 9.1, 1.65)
for x in (1.0, 3.0, 5.1, 7.1):
    ax.plot([x, x], [4.1, 4.55], color=COLORS["grey"], lw=0.8, ls=":")
arrow(5.0, 1.65, 1.0, 2.2)
ax.text(3.15, 1.7, "truth -> sensor models", fontsize=6.6, color=COLORS["grey"], rotation=-8)
arrow(3.0, 1.65, 3.0, 2.2)
ax.text(5.0, 5.92, "one engine tick = 1 s: sensors -> estimator -> calibration -> mode/FDIR checks -> mode tick (2 control sub-steps)",
        ha="center", fontsize=6.8, color=COLORS["grey"])
fig.tight_layout()
out = VOL/"figures/out/fig_S4_13_1_sw_chain.png"; fig.savefig(out, dpi=200); print(out)
