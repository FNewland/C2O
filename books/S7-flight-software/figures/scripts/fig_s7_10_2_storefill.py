#!/usr/bin/env python3
"""Figure 10.2: fill of the circular HK store (S15 store 1, 18 000 packets) over 48 h with
all 11 SIDs enabled, routine five-station network against the LEOP pair Iqaluit + Troll.
Data: analysis/ch10_store_fill.json (assumptions A10.1-A10.3 in ch10_store_fill.py)."""
import json
from _s7fig import plt, COLORS, save, ANALYSIS
d = json.loads((ANALYSIS / "ch10_store_fill.json").read_text())["fill"]
fig, ax = plt.subplots(figsize=(10, 4.2))
for key, c, lab in (("leop_all", COLORS["accent_2"], "Iqaluit + Troll (LEOP), all SIDs"),
                    ("routine_all", COLORS["accent"], "five stations (routine), all SIDs"),
                    ("leop_boot", COLORS["accent_3"], "Iqaluit + Troll, boot set SIDs 1 and 11")):
    tr = d[key]["trace"]
    ax.plot([t / 3600 for t, _ in tr], [o / 18000 * 100 for _, o in tr], color=c, lw=1.3, label=lab)
ax.axhline(100, color=COLORS["grey"], ls="--", lw=1)
ax.text(30, 102, "store full: oldest packets overwritten", fontsize=8, color=COLORS["grey"])
ax.set_xlim(0, 48); ax.set_ylim(0, 130)
ax.set_xlabel("time from T-0 (h)"); ax.set_ylabel("HK store occupancy (% of 18 000 packets)")
ax.legend(loc="upper left", ncol=3, fontsize=8)
save(fig, "fig_s7_10_2_storefill")
