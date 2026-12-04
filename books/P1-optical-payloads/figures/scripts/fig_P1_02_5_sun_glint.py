#!/usr/bin/env python3
"""Figure 2.5 -- solar zenith at nadir and minimum glint angle in the swath along
the ascending (day) pass, equinox and solstices (analysis/ch02_sun_glint.json)."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VOL = HERE.parents[1]
REPO = HERE.parents[3]
sys.dont_write_bytecode = True   # no __pycache__ outside the volume (review 2026-12-03)
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core import plotting as cp  # noqa: E402
cp.apply_style()
import matplotlib.pyplot as plt  # noqa: E402

r = json.load(open(VOL / "analysis" / "ch02_sun_glint.json"))
fig, ax = plt.subplots(figsize=(7.4, 5.6))
cols = {"equinox": cp.COLORS["accent"], "june_solstice": cp.COLORS["accent_2"], "december_solstice": cp.COLORS["accent_3"]}
names = {"equinox": "equinox", "june_solstice": "June solstice", "december_solstice": "December solstice"}
for k, d in r["cases"].items():
    ax.plot(d["lat"], d["sza"], color=cols[k], label=f"solar zenith at nadir, {names[k]}")
    gm = [g if (z < 88 and g < 180) else float("nan") for g, z in zip(d["glint_min"], d["sza"])]
    ax.plot(d["lat"], gm, color=cols[k], ls="--", lw=1.3, label=f"min glint angle in swath, {names[k]}")
ax.axhline(80, color=cp.COLORS["grey"], lw=0.8)
ax.text(-85, 81.5, "solar elevation 10° gate (planner)", fontsize=8, color=cp.COLORS["grey"])
ax.axhspan(0, r["glint_limit_deg"], color=cp.COLORS["band_2"], zorder=0)
ax.text(-85, 3, f"glint angle < {r['glint_limit_deg']:.0f}° (illustrative limit)", fontsize=8, color=cp.COLORS["accent_2"])
ax.set_xlabel("Latitude of the sub-satellite point, ascending pass (deg)")
ax.set_ylabel("Angle (deg)")
ax.set_xlim(-85, 85)
ax.set_ylim(0, 100)
ax.legend(fontsize=7.5, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.16))
cp.save(fig, "fig_P1_02_5_sun_glint", VOL / "figures" / "out")
