#!/usr/bin/env python3
"""Fig 10.2 -- separation-to-first-RF timeline against the CDS and SpaceX rideshare
rules: current design (H4), the simulator run of analysis/ch10_sim_timeline.py,
X8, and the X8b timer pair with a +-2 % timer tolerance band.
Numbers from analysis/ch10_inhibits.json and ch10_sim_timeline.json."""
import json
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

VOL = pathlib.Path(__file__).resolve().parents[2]
ROOT = VOL.parents[1]
sys.path.insert(0, str(ROOT / "tools/c2o_core/src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402
apply_style()
A = json.loads((VOL / "analysis/ch10_inhibits.json").read_text())
S = json.loads((VOL / "analysis/ch10_sim_timeline.json").read_text())
ev = S["events"]
on = [e["t_s"] / 60 for e in ev if e["beacon_active"] == 1 and e["phase"] <= 1]
off = [e["t_s"] / 60 for e in ev if e["beacon_active"] == 0 and e["phase"] <= 1 and e["t_s"] > 60 * on[0]]
t_ant, t_rf = A["t_antenna"]["value"], A["t_first_RF"]["value"]

fig, ax = plt.subplots(figsize=(8.2, 3.9))
rows = ["Rules", "Current design\n(manual sequence)", "Simulator run\nfrom t0_epoch", "X8: TX timer\n2700 s", "X8b: 1860 s / 2760 s\n(±2 % timers)"]
Y = {r: len(rows) - i for i, r in enumerate(rows)}
for r in rows:
    ax.axhline(Y[r], color=COLORS["grey_light"], lw=0.6, zorder=0)
# rules
ax.axvline(30, color=COLORS["accent_3"], lw=1.2, ls="--"); ax.axvline(45, color=COLORS["accent_4"], lw=1.2, ls="--")
ax.text(29.6, Y["Rules"] + 0.25, "CDS 2.4.4\ndeploy ≥ 30 min", ha="right", fontsize=7.5, color=COLORS["accent_3"])
ax.text(45.4, Y["Rules"] + 0.25, "CDS 2.4.5\nRF ≥ 45 min", ha="left", fontsize=7.5, color=COLORS["accent_4"])
ax.plot([0, 2], [Y["Rules"]] * 2, color=COLORS["ink"], lw=4)
ax.text(2.6, Y["Rules"] - 0.32, "RPUG: appendages ≥ 2 min; TX ≥ 4.5–13.5 s", fontsize=7.5)


def bar(row, a, b, c, label=None, alpha=1.0):
    ax.plot([a, b], [Y[row]] * 2, color=c, lw=7, alpha=alpha, solid_capstyle="butt")
    if label:
        ax.text((a + b) / 2, Y[row] + 0.22, label, ha="center", fontsize=7.5)


def mark(row, t, c, label, dy=0.22, ha="center"):
    ax.plot([t], [Y[row]], marker="v", color=c, ms=8)
    dx = -0.5 if ha == "right" else (0.5 if ha == "left" else 0)
    ax.text(t + dx, Y[row] + dy, label, ha=ha, fontsize=7.5)


bar(rows[1], 0, t_ant, COLORS["grey_light"], "silent: timer running")
mark(rows[1], t_ant, COLORS["accent_3"], "antenna 30.0", dy=-0.42, ha="right")
mark(rows[1], t_rf, COLORS["accent_4"], f"first RF {t_rf:.2f}", dy=-0.42, ha="left")
bar(rows[2], 0, 30, COLORS["grey_light"])
bar(rows[2], on[0], off[0], COLORS["accent_2"], f"UHF beacon radiating {on[0]:.1f}–{off[0]:.2f} min (phase 1)")
ax.texts[-1].set_x(20.0)
bar(rows[3], 0, 30, COLORS["grey_light"])
mark(rows[3], 30, COLORS["accent_3"], "antenna 30.0", dy=-0.42, ha="right")
mark(rows[3], 45, COLORS["accent_4"], "first RF 45.0", dy=-0.42, ha="left")
bar(rows[4], 0, 31, COLORS["grey_light"])
for nom, c in ((31.0, COLORS["accent_3"]), (46.0, COLORS["accent_4"])):
    ax.plot([nom * 0.98, nom * 1.02], [Y[rows[4]]] * 2, color=c, lw=3)
    ax.plot([nom], [Y[rows[4]]], marker="v", color=c, ms=8)
ax.text(29.5, Y[rows[4]] - 0.42, "deploy 31.0 ± 0.6", ha="right", fontsize=7.5)
ax.text(45.5, Y[rows[4]] - 0.42, "first RF 46.0 ± 0.9", ha="left", fontsize=7.5)
ax.set_yticks([Y[r] for r in rows]); ax.set_yticklabels(rows, fontsize=8)
ax.set_xlim(0, 52); ax.set_ylim(0.4, len(rows) + 0.75)
ax.set_xlabel("Time after separation (min)")
ax.grid(axis="y", visible=False)
fig.savefig(VOL / "figures/out/fig_v2_10_2_timeline.png", dpi=200, bbox_inches="tight")
print("wrote fig_v2_10_2_timeline.png")
