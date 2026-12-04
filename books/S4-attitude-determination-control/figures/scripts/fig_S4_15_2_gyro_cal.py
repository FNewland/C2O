#!/usr/bin/env python3
"""Figure 15.2: the COM-003 gyro bias calibration arc on the simulator, injected
0.01 deg/s per axis (data: analysis/out/ch15_gyro_cal.csv from
analysis/ch15_gyro_cal.py)."""
import csv, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; VOL = HERE.parents[1]; REPO = HERE.parents[3]
sys.path.insert(0, str(REPO/"tools/c2o_core/src"))
from c2o_core.plotting import apply_style, COLORS
import matplotlib.pyplot as plt

apply_style()
r = list(csv.DictReader((VOL/"analysis/out/ch15_gyro_cal.csv").open()))
t = [float(x["t_s"]) for x in r]
fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.6, 4.4), sharex=True, gridspec_kw=dict(height_ratios=[2, 1]))
for k, lab, c in (("bx_dps", "X", COLORS["accent"]), ("by_dps", "Y", COLORS["accent_2"]), ("bz_dps", "Z", COLORS["accent_3"])):
    a1.plot(t, [1e3*float(x[k]) for x in r], color=c, label=f"filter bias estimate, {lab}")
a1.axhline(10.0, color=COLORS["grey"], ls="--", lw=0.9); a1.text(5, 10.6, "injected 10 m°/s", fontsize=7, color=COLORS["grey"])
a1.axvspan(0, 30, color=COLORS["band"]); a1.text(2, 2, "settle\n30 s", fontsize=7)
a1.annotate("compensation loaded,\nfilter bias state reset", (300, 0.3), (205, 4.0), fontsize=7, arrowprops=dict(arrowstyle="->", lw=0.8))
a1.set_ylabel("bias (m°/s)"); a1.legend(loc="center left", fontsize=7.5)
a2.plot(t, [float(x["progress"]) for x in r], color=COLORS["ink"])
a2.set_ylabel("progress (%)"); a2.set_xlabel("time since AOCS_GYRO_CALIBRATION (s)")
fig.tight_layout()
out = VOL/"figures/out/fig_S4_15_2_gyro_cal.png"; fig.savefig(out, dpi=200); print(out)
