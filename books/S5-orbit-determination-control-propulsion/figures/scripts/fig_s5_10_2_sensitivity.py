"""Figure 10.2: budget margin against drag scale factor (density x area), with the ballistic coefficients of
the configuration and of the geometry marked (analysis/ch10_sensitivity.py)."""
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
d1 = b["drag_rate_m_s_per_yr"]; F = b["factor"]; disp = b["lines"]["End-of-life disposal 513 -> 390 km perigee"]
k = np.linspace(0.5, 4.0, 400)
tot = (2 * d1 * k + 6.1 + disp) * F
fig, ax = plt.subplots(figsize=(6.8, 4.2))
for cap, lab, ls in ((b["cap_mean_isp"], "mean-Isp capability", "-"), (b["cap_blowdown"], "blowdown capability", "--"),
                     (b["cap_blowdown_5g_floor"], "blowdown, 5 g floor", ":")):
    ax.plot(k, cap - tot, color=COLORS["accent"], ls=ls, label=lab)
ax.axhline(0, color=COLORS["ink"], lw=0.8)
for name, lab in (("configured", "B = 77.9 (config)"), ("body_only_wet", "B = 68.1 (body face only)"),
                  ("tumbling_dry", "B = 25.5 (tumbling)"), ("tracking_wet", "B = 21.3 (Sun-tracking wings)")):
    kk = 77.9 / s["B"][name]
    ax.axvline(kk, color=COLORS["accent_2"], lw=0.8, ls="-.")
    ax.text(kk + 0.03, -22, lab, rotation=90, fontsize=8, color=COLORS["accent_2"], va="bottom")
ax.axvline(1.5, color=COLORS["grey"], lw=0.8)
ax.text(1.53, 4, "1.5 × design density", fontsize=8, color=COLORS["grey"], rotation=90)
ax.set_xlabel("drag scale factor k = (ρ/ρ_design)(77.9 kg/m² / B)")
ax.set_ylabel("margin, capability − required (m/s)")
ax.set_ylim(-50, 10); ax.legend(loc="lower left", fontsize=8)
save(fig, "fig_s5_10_2_sensitivity", OUT, strict=False)
