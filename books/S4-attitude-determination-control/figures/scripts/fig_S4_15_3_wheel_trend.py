#!/usr/bin/env python3
"""Figure 15.3: synthetic 40-day RW3 current trend with a bearing degrading from
day 10, the level-rule threshold and the CTG-007 temperature criterion
(data: analysis/out/ch15_wheel_trend.csv from analysis/ch15_wheel_trend.py)."""
import csv, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; VOL = HERE.parents[1]; REPO = HERE.parents[3]
sys.path.insert(0, str(REPO/"tools/c2o_core/src"))
from c2o_core.plotting import apply_style, COLORS
import matplotlib.pyplot as plt

apply_style()
r = list(csv.DictReader((VOL/"analysis/out/ch15_wheel_trend.csv").open()))
d = [int(x["day"]) for x in r]
fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.6, 4.4), sharex=True)
a1.plot(d, [float(x["I_meas_A"])*1e3 for x in r], "o", ms=3, color=COLORS["accent"], label="daily median current")
a1.plot(d, [float(x["I_true_A"])*1e3 for x in r], color=COLORS["grey"], lw=1, label="model current")
a1.axhline(91.01, color=COLORS["accent_2"], ls="--", lw=1); a1.text(0.5, 93, "level rule: reference mean + 5σ", fontsize=7, color=COLORS["accent_2"])
a1.axvline(15, color=COLORS["accent_2"], ls=":", lw=0.9)
a1.set_ylabel("RW3 current (mA)"); a1.legend(loc="upper left", fontsize=7.5)
a2.plot(d, [float(x["T_eq_C"]) for x in r], color=COLORS["accent_3"])
a2.axhline(60, color=COLORS["ink"], ls="--", lw=1); a2.text(0.5, 56, "CTG-007 entry: 60 °C", fontsize=7)
a2.set_ylim(20, 65); a2.set_ylabel("RW3 temperature (°C)"); a2.set_xlabel("day")
fig.tight_layout()
out = VOL/"figures/out/fig_S4_15_3_wheel_trend.png"; fig.savefig(out, dpi=200); print(out)
