#!/usr/bin/env python3
"""Figure 9.3: expected open PDR actions against time, exponential closure model of
ch09_reviews.py (E9-2), with CDR marked."""
import json, math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools" / "c2o_core" / "src"))
from c2o_core.plotting import apply_style, save, COLORS, plt  # noqa: E402

apply_style()
r = json.load(open(HERE.parents[1] / "analysis" / "ch09_results.json"))["rid"]
nmaj = r["major"]; nmin = r["with_action"] - nmaj
t = np.linspace(0, 45, 400)
mn = nmin * np.exp(-t / r["tau_minor"]); mj = nmaj * np.exp(-t / r["tau_major"])
fig, ax = plt.subplots(figsize=(7.5, 4))
ax.plot(t, mn + mj, color=COLORS["accent"], label="All actions from accepted RIDs")
ax.plot(t, mj, color=COLORS["accent_2"], label="Actions from major RIDs")
ax.axvline(r["pdr_cdr_wk"], color=COLORS["grey"], ls="--", lw=1)
ax.text(r["pdr_cdr_wk"] + 0.5, 30, "CDR", color=COLORS["grey"])
ax.axvline(r["t90_wk"], color=COLORS["accent_3"], ls=":", lw=1)
ax.text(r["t90_wk"] + 0.5, 24, "90 % closed", color=COLORS["accent_3"])
ax.set_xlabel("Weeks after the PDR board"); ax.set_ylabel("Expected open actions")
ax.set_xlim(0, 45); ax.set_ylim(0, 36); ax.legend()
save(fig, "fig_d2_09_3_rids", HERE.parent / "out", strict=False)
