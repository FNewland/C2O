#!/usr/bin/env python3
"""Figure 3.1: EOSAT-1 EIRP chain waterfall, PA output to radiated EIRP, with the E4
breakdown of the 2.0 dB implementation loss (analysis/ch03_downlink_budget.py)."""
import sys, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve()
VOL = HERE.parents[2]
REPO = VOL.parents[1]
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, COLORS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
spec = importlib.util.spec_from_file_location("dl", VOL / "analysis" / "ch03_downlink_budget.py")
dl = importlib.util.module_from_spec(spec); spec.loader.exec_module(dl)
e = dl.main()["eirp_chain"]
E4 = e["e4"]
steps = [("PA output\n2.0 W", e["pa_output_dbw"], "abs"),
         ("Coax +\n2 SMA", -E4["coax_and_two_sma_db"], "rel"),
         ("RF switch\n(E3)", -E4["rf_switch_db"], "rel"),
         ("Mismatch\nallowance", -E4["mismatch_vswr1p5_db"], "rel"),
         ("Into patch", None, "sub"),
         ("Patch gain\n3.0 dBi", 3.0, "rel"),
         ("Radiated\nEIRP", None, "sub")]
apply_style()
fig, ax = plt.subplots(figsize=(8.0, 3.8))
level = 0.0
for i, (lab, v, kind) in enumerate(steps):
    if kind == "abs":
        level = v
        ax.bar(i, v, color=COLORS["accent"], width=0.6)
        ax.text(i, v + 0.1, f"{v:.2f}", ha="center", fontsize=8)
    elif kind == "rel":
        bottom = level if v > 0 else level + v
        ax.bar(i, abs(v), bottom=bottom, color=COLORS["accent_3"] if v > 0 else COLORS["accent_2"], width=0.6)
        ax.text(i, max(level, level + v) + 0.1, f"{v:+.2f}", ha="center", fontsize=8)
        ax.plot([i - 1 + 0.3, i - 0.3], [level, level], color=COLORS["grey"], lw=0.8)
        level += v
    else:
        ax.bar(i, level, color=COLORS["accent"], width=0.6, alpha=0.75)
        ax.text(i, level + 0.1, f"{level:.2f}", ha="center", fontsize=8)
ax.axhline(e["config_eirp_dbw"], color=COLORS["ink"], ls="--", lw=1.0)
ax.text(6.45, e["config_eirp_dbw"] + 0.08, "configured EIRP 6.0 dBW\n(feed losses booked in the\n2.0 dB implementation loss)", fontsize=7, ha="right", va="bottom")
ax.set_xticks(range(len(steps))); ax.set_xticklabels([s[0] for s in steps], fontsize=7.5)
ax.set_ylabel("Level (dBW)"); ax.set_ylim(0, 7.6)
ax.text(0.01, 0.97, f"Modem implementation loss {E4['modem_implementation_db']:.1f} dB stays in the budget's loss column",
        transform=ax.transAxes, fontsize=7, va="top")
fig.tight_layout()
out = VOL / "figures" / "out" / "fig_s8_03_1_eirp_waterfall.png"
fig.savefig(out, dpi=200, bbox_inches="tight"); print("wrote", out)
