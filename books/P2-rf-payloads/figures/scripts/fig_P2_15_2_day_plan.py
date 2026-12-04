#!/usr/bin/env python3
"""Fig 15.1 -- one day of EOSAT-1/AIS operations: receive periods, contacts and the AIS record
store (data: analysis/ch15_day_plan.npz, ch15_day_plan.json)."""
import json
import numpy as np
import p2style as S
import matplotlib.pyplot as plt

S.apply()
z = np.load(S.ANALYSIS / "ch15_day_plan.npz")
d = json.load(open(S.ANALYSIS / "ch15_day_plan.json"))
t = z["t"] / 3600.0
fig, (a1, a2) = plt.subplots(2, 1, figsize=(7.4, 3.6), sharex=True, gridspec_kw={"height_ratios": [1.1, 1]})

def spans(ax, mask, y, h, c, lab):
    on = False
    for i, m in enumerate(mask):
        if m and not on:
            s = t[i]; on = True
        if (not m or i == len(mask) - 1) and on:
            ax.broken_barh([(s, t[i] - s)], (y, h), color=c, label=lab); lab = None; on = False

spans(a1, z["in_roi"], 2.1, 0.7, S.COL["blue"], "AIS RECEIVE (north of 45° N)")
spans(a1, z["any5"], 1.1, 0.7, S.COL["grey_l"], "contact above 5° (LOW)")
spans(a1, z["any10"], 0.1, 0.7, S.COL["green"], "contact above 10° (HIGH playback)")
a1.set_yticks([0.45, 1.45, 2.45]); a1.set_yticklabels(["HIGH", "LOW", "AIS"])
a1.set_ylim(0, 3.0); a1.grid(axis="y", visible=False)
a1.legend(loc="upper center", bbox_to_anchor=(0.5, 1.42), ncol=3, fontsize=7)
a2.plot(t, z["fill"] / 1e3, color=S.COL["orange"], lw=1.0)
a2.set_ylabel("AIS records\nin store (kB)")
a2.set_xlabel("Hours from the TLE epoch")
a2.set_xlim(0, 24)
fig.tight_layout()
S.save(fig, "fig_P2_15_2_day_plan")
