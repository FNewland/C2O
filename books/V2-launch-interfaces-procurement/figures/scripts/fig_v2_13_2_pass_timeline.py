#!/usr/bin/env python3
"""Fig 13.2 -- (a) station passes in the first 12 h after a separation at orbit.yaml t0_epoch with
the silent period for the configured timer and for X8; (b) first usable contact against separation
time over one day, Iqaluit + Troll, both timer designs (data: analysis/ch13_results.json)."""
import json, math, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
OUT = VOL / "figures" / "out"
AN = VOL / "analysis"
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS as C
apply_style()
def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    print("wrote", OUT / f"{name}.png")

import numpy as np
R = json.loads((AN / "ch13_results.json").read_text())
P = R["_pass_table_12h"]; S = R["_sweep"]
st = ["Iqaluit", "Troll", "Svalbard", "Inuvik", "O'Higgins"]
fig, axs = plt.subplots(2, 1, figsize=(7.4, 5.6), gridspec_kw={"height_ratios": [1.1, 1]})
ax = axs[0]
for p in P:
    y = len(st) - st.index(p["station"])
    col = C["accent"] if p["station"] in ("Iqaluit", "Troll") else C["grey_light"]
    ax.barh(y, p["los_min"] - p["aos_min"], left=p["aos_min"], height=0.6, color=col)
ax.axvspan(0, R["C.first_RF_now"]["value"], color=C["band_2"], zorder=0)
ax.axvline(R["C.first_RF_now"]["value"], color=C["accent_2"], lw=1.0)
ax.axvline(R["C.first_RF_X8"]["value"], color=C["accent_4"], lw=1.0, ls="--")
ax.text(R["C.first_RF_now"]["value"] + 3, 5.6, "first RF 31.7 min", fontsize=7.5, color=C["accent_2"])
ax.text(R["C.first_RF_X8"]["value"] + 3, 0.35, "X8: 45.0 min", fontsize=7.5, color=C["accent_4"])
ax.set_yticks(range(1, len(st) + 1)); ax.set_yticklabels(st[::-1], fontsize=8)
ax.set_xlim(0, 720); ax.set_ylim(0.2, 6.0); ax.set_xlabel("Minutes after separation at 2026-08-20 12:00 UTC")
ax.set_title("(a) Passes in the first 12 h (LEOP stations in blue)", fontsize=10, loc="left")
ax.grid(axis="y", visible=False)
ax = axs[1]
ts = np.arange(0, 86400, 300.0) / 3600
ax.plot(ts, np.array(S["LEOP"]["now"]) / 60, color=C["accent_2"], lw=1.4, label="configured timer (first RF 31.7 min)")
ax.plot(ts, np.array(S["LEOP"]["x8"]) / 60, color=C["accent_4"], lw=1.0, ls="--", label="X8 timer (first RF 45.0 min)")
ax.set_xlim(0, 24); ax.set_xlabel("Separation time (h after 2026-08-20 12:00 UTC)")
ax.set_ylabel("First usable contact (min)")
ax.set_title("(b) First usable Iqaluit or Troll contact against separation time", fontsize=10, loc="left")
ax.legend(loc="upper right", fontsize=8)
fig.tight_layout()
save(fig, "fig_v2_13_2_pass_timeline")
