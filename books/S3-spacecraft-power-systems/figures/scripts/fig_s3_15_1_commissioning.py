#!/usr/bin/env python3
"""Figure 15.1 -- commissioning baseline (WE15.1): simulated housekeeping
generation and load over orbits 2-3 at BOL, with the fitted model K x A(t) x
sun fraction. Data: out/ch15_baseline_fit.json."""
from s3a_style import apply, save, plt, data, C
import numpy as np

apply()
d = data("ch15_baseline_fit.json")
t = np.array(d["t_s"]) / 60; a, b = d["win"]
P, Pf, Pc, e = (np.array(d[k])[a:b] for k in ("P", "Pfit", "Pc", "ecl"))
tt = t[a:b] - t[a]
fig, (ax, bx) = plt.subplots(2, 1, figsize=(6.8, 4.8), sharex=True, gridspec_kw={"height_ratios": [2.2, 1]})
ax.fill_between(tt, 0, 95, where=e > 0, color="#eeeeee", step="mid", label="eclipse")
ax.plot(tt, P, color=C[6], lw=0.8, label="power_gen telemetry (0x0107)")
ax.plot(tt, Pf, color=C[0], lw=1.3, label=f"fit, K = {d['numbers']['K_fit_gen']['value']:.1f} W/m2")
ax.plot(tt, Pc, color=C[1], lw=0.8, label="power_cons telemetry (0x0106)")
ax.set_ylim(0, 112); ax.set_ylabel("power (W)"); ax.legend(fontsize=7.2, ncol=2, loc="upper right")
ax.set_title("EOSAT-1 commissioning, BOL, 2026-08-26, nominal attitude", loc="left")
bx.plot(tt, P - Pf, color=C[0], lw=0.7)
bx.set_ylabel("residual (W)"); bx.set_xlabel("time (min)"); bx.set_ylim(-2, 2)
fig.tight_layout()
save(fig, "fig_s3_15_1_commissioning")
