#!/usr/bin/env python3
"""Figure 15.2 -- array trending over the first year (synthetic, true rate
1 %/yr): raw orbit-average generation, and the yield against the commissioning
model with and without the Sun-distance factor. Data: out/ch15_trending.json."""
from s3a_style import apply, save, plt, data, C
import numpy as np

apply()
d = data("ch15_trending.json")
days = np.array(d["days"])
fig, (a, b) = plt.subplots(2, 1, figsize=(6.8, 5.0), sharex=True)
a.plot(days, d["meas"], ".", ms=2, color=C[6], label="daily orbit-average generation")
a.plot(days, d["pred"], color=C[0], lw=1.2, label="commissioning model, no Sun distance")
a.set_ylabel("generation (W)"); a.legend(fontsize=7.4, loc="upper right")
a.set_title("Synthetic first year from 2026-08-20, BOL, nominal attitude", loc="left")
ya, yb = np.array(d["y_a"]), np.array(d["y_b"])
b.plot(days, 100 * yb, ".", ms=2, color=C[1], label="yield, model without Sun distance")
b.plot(days, 100 * ya, ".", ms=2, color=C[0], label="yield, model with Sun distance")
r = d["numbers"]["rate_a_365d_pct_per_yr"]["value"]
b.plot(days, 100 * (1 - r / 100 * days / 365.25), color="black", lw=1, label=f"fit: {r:.2f} %/yr")
b.set_ylabel("yield (%)"); b.set_xlabel("days after the TLE epoch"); b.legend(fontsize=7.2, loc="lower left")
fig.tight_layout()
save(fig, "fig_s3_15_2_yield")
