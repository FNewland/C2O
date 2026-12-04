#!/usr/bin/env python3
"""Figure 9.2: timeline from a bus under-voltage crossing to the safe configuration.
Data: analysis/ch09_fdir_latency.json (tick, OBCP 2 delays, latencies)."""
import json
from _s7fig import plt, COLORS, save, ANALYSIS
d = {k: v["value"] for k, v in json.loads((ANALYSIS / "ch09_fdir_latency.json").read_text()).items()}
T = d["tick"]; delays = d["obcp2_delays"]
fig, ax = plt.subplots(figsize=(10, 4.2))
ax.axvspan(0, d["det_latency_max"], color=COLORS["band"], lw=0)
ax.text(d["det_latency_max"] / 2, 5.6, "detection\n(R = 1)", ha="center", fontsize=8)
events = [(0.0, 5, "bus voltage crosses 27.7 V", COLORS["accent_2"]),
          (d["det_latency_max"], 4, "S12 ALARM, TM(12,12), S5 event;\nthreshold rule: EPS SAFE", COLORS["accent"])]
t = d["det_latency_max"] + T
names = ["EPS mode SAFE", "payload mode OFF", "payload line OFF", "FPA cooler line OFF", "AOCS COARSE_SUN"]
for i, (dl, nm) in enumerate(zip(delays, names)):
    t += dl if i else 0.0
    events.append((t, 3.4 - 0.55 * i, f"OBCP 2 step {i+1}: {nm}", COLORS["accent_3"]))
for x, y, txt, c in events:
    ax.plot([x, x], [0, y], color=c, lw=1.2)
    ax.plot(x, y, "o", color=c, ms=5)
    ax.text(x + 0.08, y + 0.05, txt, fontsize=7.6, va="bottom")
ax.set_xlim(-0.3, 9.5); ax.set_ylim(0, 6.6)
ax.set_yticks([]); ax.set_xlabel("time after the threshold crossing (s), 1 Hz on-board cycle")
ax.text(2.2, 5.3, "steps run only if OBCP 2 is started on board in the detection tick:\nno S19 rule can start it today (S7-DR finding)",
        fontsize=7.6, color=COLORS["grey"])
ax.spines["left"].set_visible(False); ax.grid(axis="y", visible=False)
save(fig, "fig_s7_09_2_safe")
