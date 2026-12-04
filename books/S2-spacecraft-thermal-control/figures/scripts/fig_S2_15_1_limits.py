#!/usr/bin/env python3
"""Figure 15.1: EOSAT-1 OBC and battery monitoring bands (MCS yellow/red, onboard S12, CTG-004 card)
against the allowable range and the flight-predicted range. Data: analysis/ch15_limits_audit.json and
ch13_test_levels.json (predicted operating range, [Sim]). CC BY 4.0.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = VOL.parents[1]
sys.dont_write_bytecode = True  # no __pycache__ outside the volume
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

apply_style()
A = VOL / "analysis"
OUT = VOL / "figures" / "out"
OUT.mkdir(parents=True, exist_ok=True)
a = json.loads((A / "ch15_limits_audit.json").read_text())
lv = json.loads((A / "ch13_test_levels.json").read_text())["units"]
fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2))
for ax, key, unit, pred in ((axes[0], "obc", "0x406", lv["OBC (iOBC class)"]["pred_op"]),
                            (axes[1], "battery", "0x407", lv["battery (BPX, charge)"]["pred_op"])):
    c = a["consistency"][key]
    r = a["rows"][unit]
    rows = [("allowable (X1)", r["aft"], COLORS["accent_3"]),
            ("predicted, all cases [Sim]", pred, COLORS["accent"]),
            ("MCS red", c["mcs_red"], COLORS["accent_2"]),
            ("MCS yellow", c["mcs_yellow"], COLORS["accent_5"]),
            ("CTG-004 card yellow", c["ctg004_yellow"], COLORS["grey"]),
            ("TCS event alarm", c["tcs_event_alarm"], COLORS["accent_4"]),
            ("TCS event warning", c["tcs_event_warn"], COLORS["accent_6"])]
    s12 = c.get("s12_alarm") or c.get("s12_warning")
    rows.insert(4, ("onboard S12 monitor", s12[0], COLORS["ink"]))
    for k, (lab, (lo, hi), col) in enumerate(rows):
        y = len(rows) - k
        ax.plot([lo, hi], [y, y], color=col, lw=5, solid_capstyle="butt")
        ax.text(lo - 1.5, y, f"{lo:+.0f}", ha="right", va="center", fontsize=7.5)
        ax.text(hi + 1.5, y, f"{hi:+.0f}", ha="left", va="center", fontsize=7.5)
    ax.set_yticks(range(len(rows), 0, -1))
    ax.set_yticklabels([r[0] for r in rows], fontsize=8)
    ax.axvline(r["aft"][1], color=COLORS["accent_3"], lw=0.8, ls=":")
    ax.axvline(r["aft"][0], color=COLORS["accent_3"], lw=0.8, ls=":")
    ax.set_xlabel("Temperature (°C)")
    ax.set_title({"obc": "OBC (0x0406)", "battery": "Battery (0x0407)"}[key])
    ax.grid(axis="y", visible=False)
axes[0].set_xlim(-40, 85); axes[1].set_xlim(-20, 62)
fig.tight_layout()
fig.savefig(OUT / "fig_S2_15_1_limits.png", dpi=200)
print(OUT / "fig_S2_15_1_limits.png")
