#!/usr/bin/env python3
"""Fig 13.2 -- bus voltage and state of charge through a 60 s SAR take on the EOSAT-1 battery
(data: analysis/ch13_take_timeline.npz, analysis/ch13_sar_feasibility.json)."""
import json
import numpy as np
import p2style as S
import matplotlib.pyplot as plt

S.apply()
d = json.load(open(S.ANALYSIS / "ch13_sar_feasibility.json"))
z = np.load(S.ANALYSIS / "ch13_take_timeline.npz")
t, soc, v = z["t"], z["soc"], z["vbus"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.2), gridspec_kw={"width_ratios": [1, 1.4]})
m = (t >= -20) & (t <= 80)
a1.plot(t[m], v[m], color=S.COL["blue"])
for lev, lab, c in ((d["uv_v"], "load shed (uv) 28.4 V", S.COL["gold"]),
                    (d["eps_safe_v"], "EPS safe 27.7 V", S.COL["orange"]),
                    (d["aocs_safe_v"], "AOCS safe 26.1 V", S.COL["purple"])):
    a1.axhline(lev, color=c, ls="--", lw=1.0)
    a1.text(-22, lev - 0.42, lab, fontsize=7, color=c)
a1.axvspan(0, 60, color=S.COL["band2"], zorder=0)
a1.set_xlabel("Time from start of take (s)")
a1.set_ylabel("Bus voltage (V)")
a1.set_title("Bus during the take", loc="left")
a1.set_ylim(23.5, 33.5)
P = d["period_s"]
a2.plot(t / 60, soc * 100, color=S.COL["green"])
a2.axhline(d["soc_at_uv"] * 100, color=S.COL["gold"], ls="--", lw=1.0)
a2.text(t[-1] / 60 * 0.55, d["soc_at_uv"] * 100 + 1.0, "SoC at 28.4 V (open circuit)", fontsize=7, color=S.COL["gold"])
a2.axvline(P / 60, color=S.COL["grey"], lw=0.8, ls=":")
a2.text(P / 60 + 1, 92, "one orbit", fontsize=7, color=S.COL["grey"])
a2.set_xlabel("Time from start of take (min)")
a2.set_ylabel("State of charge (%)")
a2.set_title("Recharge at the orbit-average surplus", loc="left")
a2.set_ylim(40, 95)
fig.tight_layout()
S.save(fig, "fig_P2_13_2_energy")
