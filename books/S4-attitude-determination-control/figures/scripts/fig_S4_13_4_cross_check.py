#!/usr/bin/env python3
"""Figure 13.4: detumble from 14 deg/s, simulator versus an independently
written rigid-body model (data: analysis/out/ch13_detumble_xcheck.csv from
analysis/ch13_cross_check_detumble.py)."""
import csv, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; VOL = HERE.parents[1]; REPO = HERE.parents[3]
sys.path.insert(0, str(REPO/"tools/c2o_core/src"))
from c2o_core.plotting import apply_style, COLORS
import matplotlib.pyplot as plt

apply_style()
rows = list(csv.DictReader((VOL/"analysis/out/ch13_detumble_xcheck.csv").open()))
P = 5669.3
fig, ax = plt.subplots(figsize=(6.6, 3.6))
for name, col, lab in (("independent", COLORS["accent"], "independent RK4 model (ideal B-dot)"),
                       ("simulator", COLORS["accent_2"], "EOSAT-1 simulator (50 nT noise, IIR filter)")):
    t = [float(r["t_s"])/P for r in rows if r["model"] == name]
    w = [float(r["rate_dps"]) for r in rows if r["model"] == name]
    ax.plot(t, w, color=col, label=lab)
ax.axhline(0.5, color=COLORS["grey"], lw=1.0, ls="--")
ax.text(0.02, 0.62, "DETUMBLE exit 0.5 °/s for 30 s", fontsize=7.5, color=COLORS["grey"])
ax.axvline(4086/P, color=COLORS["accent"], lw=0.8, ls=":")
ax.axvline(3439/P, color=COLORS["accent_2"], lw=0.8, ls=":")
ax.set_yscale("log"); ax.set_xlabel("time since DETUMBLE entry (orbits)"); ax.set_ylabel("|ω| (°/s)")
ax.set_xlim(0, 0.8); ax.set_ylim(0.1, 20); ax.legend(loc="upper right")
fig.tight_layout()
out = VOL/"figures/out/fig_S4_13_4_cross_check.png"; fig.savefig(out, dpi=200); print(out)
