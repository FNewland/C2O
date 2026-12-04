"""Figure 10.3: altitude under +/-1 km deadband control over 2 years, design density and 1.5x (analysis/ch10_deadband.py)."""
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
d = J("ch10_deadband")
rate = d["adot_m_per_day"] / 1000.0      # km/day
fig, axs = plt.subplots(2, 1, figsize=(7.2, 4.6), sharex=True)
for ax, (fac, c, lab) in zip(axs, ((1.0, COLORS["accent"], "design density"), (1.5, COLORS["accent_2"], "1.5 × design density"))):
    t = np.linspace(0, 730.5, 20000)
    h = 1.0 - ((-rate * fac * t) % 2.0)
    ax.plot(t, 513 + h, color=c, lw=1.2, label=f"{lab}: cycle {2/(-rate*fac):.1f} d, {730.5*(-rate*fac)/2:.1f} corrections")
    ax.set_ylabel("altitude (km)"); ax.set_ylim(511.7, 514.8); ax.legend(loc="upper right", fontsize=8)
axs[1].set_xlabel("days from start of routine phase")
save(fig, "fig_s5_10_3_deadband", OUT, strict=False)
