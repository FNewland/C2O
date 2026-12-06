"""Figure 10.2: firing arcs (cycles) needed for the mission against the drag scale factor (density x area),
iodine baseline, with the iodine limit, the published qualification, the 1272-cycle life test and the
ballistic coefficients of the configuration and of the geometry marked (analysis/ch10_sensitivity.py)."""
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
b = J("ch10_budget"); s = J("ch10_sensitivity")
bi = b["iodine"]
d1 = b["drag_rate_m_s_per_yr"]; F = b["factor"]
disp = bi["lines"]["End-of-life disposal 513 -> 390 km perigee"]["low_thrust"]
other = sum(v["low_thrust"] for kk, v in bi["lines"].items() if not kk.startswith(("Drag", "End-of-life")))
k = np.linspace(0.5, 6.0, 400)
tot = (2 * d1 * k + other + disp) * F
arcs = tot / bi["dv_per_arc_m_s"]
fig, ax = plt.subplots(figsize=(6.8, 4.2))
ax.plot(k, arcs, color=COLORS["accent"], label="firing arcs (cycles) for the mission")
usable = (bi["iodine_loaded_kg"] - bi["residual_kg"]) / (bi["sim_mg_per_arc"] * 1e-6)
ax.axhline(usable, color=COLORS["accent_2"], ls="--", label=f"iodine limit at 213 mg per arc: {usable:.0f} arcs")
ax.axhline(109, color=COLORS["grey"], ls=":", label="published ground qualification: 109 cycles")
ax.axhline(1272, color=COLORS["accent_4"], ls="-.", label="life test required for the baseline: 1272 cycles")
for name, lab in (("configured", "B = 77.9 (config)"), ("body_only_wet", "B = 68.1 (body face)"),
                  ("tumbling_dry", "B = 25.5 (tumbling)"), ("tracking_wet", "B = 21.3 (wings tracking)")):
    kk = 77.9 / s["B"][name]
    ax.axvline(kk, color=COLORS["ink"], lw=0.6, ls="-.")
    ax.text(kk + 0.04, 2250, lab, rotation=90, fontsize=7.5, color=COLORS["ink"], va="bottom")
ax.set_xlabel("drag scale factor k = (ρ/ρ_design)(77.9 kg/m² / B)")
ax.set_ylabel("firing arcs of 20 min")
ax.set_ylim(0, 3300); ax.legend(loc="lower right", fontsize=7.5, framealpha=0.95)
save(fig, "fig_s5_10_2_sensitivity", OUT, strict=False)
