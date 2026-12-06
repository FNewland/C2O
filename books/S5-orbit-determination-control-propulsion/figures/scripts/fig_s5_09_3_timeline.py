"""Figure 9.3: EOSAT-1 orbit_manoeuvre activity timeline, iodine baseline (planning/activity_types.yaml)."""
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

# nominal timing from the command sequence (iodine baseline): prop line 5 s, NOMINAL mode 10 s,
# reservoir warm-up 3 x 280 s (the simulator measures 800 s from 15 to 80 C), thermostat hand-over
# 60 s, re-assert mode, SET_BURN/ARM at lead_time_s = 1080 s, 60 s ignition, 1200 s firing,
# disarm and heater off at about 2350 s (daylight_required_at_offset_s), activity 2700 s.
segs = [("prop line on, NOMINAL mode", 0, 15, COLORS["grey"]),
        ("iodine reservoir warm-up 20 W to 80 °C", 15, 855, COLORS["accent_2"]),
        ("thermostat 85/95 °C, re-assert mode, SET_BURN, ARM", 855, 1080, COLORS["accent_4"]),
        ("ignition 35 W (neutraliser, RF, grids)", 1080, 1140, COLORS["accent_3"]),
        ("firing arc 60 W, 20 min, 0.078 m/s", 1140, 2340, COLORS["accent"]),
        ("disarm, reservoir heater off", 2340, 2350, COLORS["grey"]),
        ("margin to 2700 s", 2350, 2700, COLORS["band"])]
fig, ax = plt.subplots(figsize=(7.4, 2.9))
for i, (lab, t0, t1, c) in enumerate(segs):
    ax.barh(len(segs) - i, (t1 - t0) / 60, left=t0 / 60, color=c, edgecolor=COLORS["ink"], lw=0.5)
    ax.text(t1 / 60 + 0.4, len(segs) - i, lab, va="center", fontsize=8)
ax.axvline(1080 / 60, color=COLORS["accent_3"], lw=1.2, ls="--")
ax.axvline(2350 / 60, color=COLORS["accent_3"], lw=1.2, ls="--")
ax.text(1080 / 60 + 0.3, 0.25, "daylight needed from ARM (1080 s) to the end of the arc (2350 s)", fontsize=8, color=COLORS["accent_3"])
ax.axvline(0, color=COLORS["ink"], lw=0.8)
ax.set_yticks([]); ax.set_xlim(0, 75); ax.set_ylim(0, len(segs) + 0.8)
ax.set_xlabel("time from activity start (min)")
ax.grid(axis="y", visible=False)
save(fig, "fig_s5_09_3_timeline", OUT, strict=False)
