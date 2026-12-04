#!/usr/bin/env python3
"""Figure 14.3: in-orbit correlation from 60 s housekeeping: -Y and +X panel temperatures over one
orbit, simulated telemetry, starting model and fitted model; eclipse shaded. Data: ch14_inflight.json.
CC BY 4.0.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
sys.dont_write_bytecode = True  # no __pycache__ outside the volume
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

apply_style()
A = VOL / "analysis"
OUT = VOL / "figures" / "out"
OUT.mkdir(parents=True, exist_ok=True)
d = json.loads((A / "ch14_inflight.json").read_text())["fig"]
for k in list(d):
    if k.startswith(("meas_", "start_", "fit_")):
        d[k] = (np.array(d[k]) - 273.15).tolist()
t = np.array(d["t_min"]); lit = np.array(d["lit"])
P = 94.488
sel = t <= P + 1
fig, axes = plt.subplots(1, 2, figsize=(10.5, 4), sharex=True)
for ax, key, title in ((axes[0], "my", "-Y panel (0x0403, sun side)"), (axes[1], "px", "+X panel (0x0400)")):
    ecl = (lit == 0) & sel
    tt = t[sel]
    ax.fill_between(t[sel], -40, 60, where=ecl[sel], color=COLORS["band"], lw=0, label="eclipse")
    ax.plot(tt, np.array(d[f"meas_{key}"])[sel], ".", ms=3, color=COLORS["ink"], label="telemetry (simulated)")
    ax.plot(tt, np.array(d[f"start_{key}"])[sel],
            color=COLORS["accent_2"], lw=1.2, ls="--", label="model, start (+/-30 %)")
    ax.plot(tt, np.array(d[f"fit_{key}"])[sel], color=COLORS["accent"], lw=1.4, label="model, fitted")
    ax.set_title(title)
    ax.set_xlabel("Time (min)")
    lo = min(np.min(np.array(d[f"meas_{key}"])[sel]), np.min(np.array(d[f"start_{key}"])[sel])) - 2
    hi = max(np.max(np.array(d[f"meas_{key}"])[sel]), np.max(np.array(d[f"start_{key}"])[sel])) + 2
    ax.set_ylim(lo, hi)
axes[0].set_ylabel("Temperature (°C)")
axes[1].legend(loc="lower right", fontsize=7.5)
fig.tight_layout()
fig.savefig(OUT / "fig_S2_14_3_inflight.png", dpi=200)
print(OUT / "fig_S2_14_3_inflight.png")
