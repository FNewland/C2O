#!/usr/bin/env python3
"""Figure 1.3: housekeeping generation per SID. Data: analysis/00_baseline_check.json per_sid
(from telemetry/hk_structures.yaml); boot set from simulation.yaml default_enabled_sids."""
import json
from _s7fig import plt, COLORS, save, ANALYSIS
d = json.load(open(ANALYSIS / "00_baseline_check.json"))["per_sid"]
d = sorted(d, key=lambda r: -r["bps"])
fig, ax = plt.subplots(figsize=(8.5, 4.2))
SHORT = {1: "EPS", 2: "AOCS", 3: "TCS", 4: "Platform", 5: "Payload", 6: "TTC", 7: "AOCS det.",
         8: "EPS PM", 9: "Prop.", 11: "Beacon", 12: "GPS nav"}
lab = [f"SID {r['sid']}\n{SHORT[r['sid']]}" for r in d]
col = [COLORS["accent_2"] if r["sid"] in (1, 11) else COLORS["accent"] for r in d]
b = ax.bar(range(len(d)), [r["bps"] for r in d], color=col)
for i, r in enumerate(d):
    ax.text(i, r["bps"] + 12, f"{r['bps']:.0f}" if r["bps"] >= 10 else f"{r['bps']:.1f}", ha="center", fontsize=7.5)
ax.set_xticks(range(len(d))); ax.set_xticklabels(lab, fontsize=7)
ax.set_ylabel("Generation rate (bit/s)")
ax.set_title("EOSAT-1 housekeeping, all 11 SIDs: 1755.4 bit/s", fontsize=10.5)
ax.grid(axis="x", visible=False)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=COLORS["accent_2"], label="enabled at application boot (SIDs 1, 11)"),
                   Patch(color=COLORS["accent"], label="enabled by ground")], loc="upper right")
save(fig, "fig_s7_01_3_hk_per_sid")
