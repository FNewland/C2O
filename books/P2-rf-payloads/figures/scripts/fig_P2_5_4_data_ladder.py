#!/usr/bin/env python3
"""Fig 5.4 -- data-volume ladder against daily payload downlink capacity (data: ch05_adc_sdr.json)."""
import json
import p2style as S
import matplotlib.pyplot as plt

S.apply()
d = json.load(open(S.ANALYSIS / "ch05_adc_sdr.json"))
L = d["B_ladder_mb_day"]
A = d["A_contacts"]
labels = ["Decoded records\n(48 B/message)", "Soft bits\n(8 bit/bit)", "Burst IQ snippets\n(all messages)", "Continuous IQ\n(2 channels)"]
vals = [L["decoded_records"], L["soft_bits"], L["burst_snippets_all"], L["continuous_iq"]]
fig, ax = plt.subplots(figsize=(7.0, 3.6))
y = range(len(vals))
ax.barh(list(y), vals, color=[S.COL["green"], S.COL["blue"], S.COL["orange"], S.COL["purple"]], height=0.55)
ax.set_xscale("log")
for v, yy in zip(vals, y):
    ax.text(v * 1.15, yy, f"{v:,.0f} MB/day", va="center", fontsize=8)
for cap, lab, c in ((A["capacity_low_refined_mb_day"], "LOW, all passes", S.COL["grey"]),
                    (A["capacity_high_refined_mb_day"], "HIGH, time above 10°", S.COL["ink"])):
    ax.axvline(cap, color=c, ls="--", lw=1.1)
    ax.text(cap * 1.05, -0.55, f"{lab}\n{cap:.0f} MB/day", fontsize=7.5, color=c, va="bottom")
ax.set_yticks(list(y))
ax.set_yticklabels(labels)
ax.set_ylim(3.5, -1.0)
ax.set_xlim(10, 3e5)
ax.set_xlabel("Volume per day at 10$^6$ messages/day (MB, log scale)")
ax.grid(axis="y", visible=False)
fig.tight_layout()
S.save(fig, "fig_P2_5_4_data_ladder")
