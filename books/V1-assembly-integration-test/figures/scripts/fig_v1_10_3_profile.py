#!/usr/bin/env python3
"""Fig. 10.1 -- One EOSAT-1 TVAC cycle computed on the tcs.yaml network in a two-zone chamber:
chamber zones, OBC, battery and imager, with the CPT windows. Data: analysis/ch10_tvac_profile.json
(written by analysis/ch10_tvac.py)."""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools" / "c2o_core" / "src"))
import numpy as np
import matplotlib.pyplot as plt
try:
    from c2o_core.plotting import apply_style, COLORS
    apply_style()
except Exception:
    COLORS = {"ink": "#1f1f1f", "accent": "#1f4e79", "accent_2": "#c55a11", "accent_3": "#2e7d32", "accent_4": "#6a1b9a", "grey": "#6e6e6e", "grey_light": "#bdbdbd", "band": "#e8eef5"}
OUT = HERE.parent / "out" / "fig_v1_10_3_profile.png"
p = json.load(open(HERE.parents[1] / "analysis" / "ch10_tvac_profile.json"))
th, tc = p["t_hot_h"], p["t_cold_h"]; test = p["test_h"]
def cut(prefix, tstop):
    t = np.array(p[f"t{prefix}_h"]); m = t <= tstop
    return t[m], {k: np.array(p[f"{k}{prefix}"])[m] for k in ("obc", "bat", "pay", "tc", "tz")}
t1, a = cut("1", th + test)
t2, b = cut("2", tc + test)
T = np.concatenate([t1, t1[-1] + t2])
fig, ax = plt.subplots(figsize=(8.0, 4.9))
for k, lab, col, ls, lw in (("tc", "chamber main zone (shroud and baseplate)", COLORS["grey"], "-", 1.2),
                            ("tz", "chamber −Z zone (imager radiator)", COLORS["grey_light"], "--", 1.2),
                            ("obc", "OBC (0x0406)", COLORS["accent"], "-", 2.0),
                            ("bat", "battery (0x0407)", COLORS["accent_2"], "-", 2.0),
                            ("pay", "imager node", COLORS["accent_3"], "-", 2.0)):
    ax.plot(T, np.concatenate([a[k], b[k]]), color=col, ls=ls, lw=lw, label=lab)
ax.axvspan(th, th + test, color=COLORS["band"]); ax.axvspan(t1[-1] + tc, t1[-1] + tc + test, color=COLORS["band"])
ax.text(th + test / 2, 56, "hot CPT", ha="center", fontsize=8)
ax.text(t1[-1] + tc + test / 2, 56, "cold CPT", ha="center", fontsize=8)
ax.axhline(48, color=COLORS["accent"], lw=0.6, ls=":"); ax.axhline(-25, color=COLORS["accent"], lw=0.6, ls=":")
ax.text(0.2, 49, "OBC target +48 °C", fontsize=7.5, color=COLORS["accent"])
ax.text(0.2, -29, "OBC target −25 °C (AFT); imager held at −25 °C", fontsize=7.5, color=COLORS["accent"])
ax.set_xlabel("Time from start of hot transition (h)"); ax.set_ylabel("Temperature (°C)")
ax.set_ylim(-55, 62); ax.set_xlim(0, T[-1])
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), fontsize=7.5, ncol=3)
fig.tight_layout(); fig.savefig(OUT, dpi=200); print(OUT)
