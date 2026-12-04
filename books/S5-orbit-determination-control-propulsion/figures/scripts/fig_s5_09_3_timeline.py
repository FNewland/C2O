"""Figure 9.3: EOSAT-1 orbit_manoeuvre activity timeline (planning/activity_types.yaml)."""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
REPO = HERE.parents[4]
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
sys.path.insert(0, str(VOL / "analysis"))
import numpy as np
import matplotlib.pyplot as plt
from c2o_core.plotting import apply_style, save, COLORS
apply_style()
OUT = VOL / "figures" / "out"
def J(name):
    return json.loads((VOL / "analysis" / f"{name}_out.json").read_text())

# nominal timing from the command sequence: power 5 s, mode 10 s, latch 5 s, preheat 1200 s,
# re-assert mode 10 s, set/arm/execute, burn dwell 120 s, catbed wait up to 600 s (worst)
segs = [("prop line on, NOMINAL mode, latch valves open", 0, 20, COLORS["grey"]),
        ("catalyst-bed preheat 12 W", 20, 1220, COLORS["accent_2"]),
        ("re-assert mode, SET_BURN, ARM", 1220, 1230, COLORS["accent_4"]),
        ("burn (0.85 m/s ≈ 32 s at BOL) + 120 s dwell", 1230, 1350, COLORS["accent"]),
        ("disarm, close valves, heater off", 1350, 1360, COLORS["grey"]),
        ("margin to 2100 s (catbed wait up to 600 s)", 1360, 2100, COLORS["band"])]
fig, ax = plt.subplots(figsize=(7.4, 2.9))
for i, (lab, t0, t1, c) in enumerate(segs):
    ax.barh(len(segs) - i, (t1 - t0) / 60, left=t0 / 60, color=c, edgecolor=COLORS["ink"], lw=0.5)
    ax.text(t1 / 60 + 0.4, len(segs) - i, lab, va="center", fontsize=8)
ax.axvline(1230 / 60, color=COLORS["accent_3"], lw=1.2, ls="--")
ax.text(1230 / 60 + 0.2, 0.25, "daylight and contact needed from here (lead 1230 s)", fontsize=8, color=COLORS["accent_3"])
ax.axvline(0, color=COLORS["ink"], lw=0.8)
ax.set_yticks([]); ax.set_xlim(0, 60); ax.set_ylim(0, len(segs) + 0.8)
ax.set_xlabel("time from activity start (min)")
ax.grid(axis="y", visible=False)
save(fig, "fig_s5_09_3_timeline", OUT, strict=False)
