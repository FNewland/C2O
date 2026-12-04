#!/usr/bin/env python3
"""Figure 15.3 -- in-orbit capacity estimation (WE15.2): single-orbit estimates
from the routine eclipse swing, their running mean, and the planned
extended-discharge test, against the true faded capacity.
Data: out/ch15_capacity_estimation.json."""
from s3a_style import apply, save, plt, data, C
import numpy as np

apply()
d = data("ch15_capacity_estimation.json")
est = np.array(d["A_estimates"]); rm = np.array(d["A_running_mean"]); n = np.arange(1, est.size + 1)
sd = np.std(est, ddof=1)
fig, ax = plt.subplots(figsize=(6.6, 3.8))
ax.plot(n, est, "o", ms=3, color=C[6], label="single orbit (method A)")
ax.plot(n, rm, color=C[0], label="running mean")
ax.fill_between(n, rm - 2 * sd / np.sqrt(n), rm + 2 * sd / np.sqrt(n), color=C[0], alpha=0.15, lw=0, label="2 standard errors")
B = np.array(d["B_estimates"])
ax.errorbar([42], [B.mean()], yerr=[2 * B.std(ddof=1)], fmt="s", color=C[1], capsize=3, label="planned deep discharge (method B, 2 sd)")
ax.axhline(d["C_true"], color="black", lw=1, ls="--", label="true capacity 3.125 Ah (10 % fade)")
ax.axhline(d["C_name"], color=C[2], lw=1, ls=":", label="nameplate 3.472 Ah")
ax.set_xlabel("orbits"); ax.set_ylabel("capacity estimate (Ah)"); ax.set_xlim(0, 44); ax.set_ylim(2.7, 3.6)
ax.legend(fontsize=7, loc="upper right", ncol=2)
save(fig, "fig_s3_15_3_capacity")
