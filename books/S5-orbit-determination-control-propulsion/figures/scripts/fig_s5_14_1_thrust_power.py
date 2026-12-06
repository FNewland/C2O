"""Figure 14.1: thrust per unit input power against specific impulse for total efficiencies 0.1-0.7, the 75 mN/kW line of [SST-SOA-4] and the NANO R3 datasheet point (analysis/ch14_ep_sizing.py)."""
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
d = J("ch14_ep_sizing")["E1"]
isp = np.logspace(np.log10(50), np.log10(5000), 300)
fig, ax = plt.subplots(figsize=(6.6, 4.1))
for eta in (0.1, 0.3, 0.5, 0.7):
    ax.loglog(isp, 2 * eta / (isp * 9.80665) * 1e6, label=f"η = {eta}")
ax.axhline(75, color=COLORS["grey"], ls="--", lw=1); ax.text(55, 85, "75 mN/kW", fontsize=8, color=COLORS["grey"])
ax.plot(2500, d["nano_mN_per_kW"], "s", color=COLORS["ink"]); ax.annotate("NANO R3 (350 µN, 45 W)", (2500, d["nano_mN_per_kW"]), xytext=(-150, -12), textcoords="offset points", fontsize=8)
e8 = J("ch14_ep_sizing")["E8"]
ax.plot(e8["isp_s"], e8["thrust_to_power_mN_kW"], "o", color=COLORS["accent_2"])
ax.annotate("EOSAT-1 iodine (0.80 mN, 60 W, 1165 s)", (e8["isp_s"], e8["thrust_to_power_mN_kW"]), xytext=(-60, 14), textcoords="offset points", fontsize=8, color=COLORS["accent_2"])
ax.set_xlabel("specific impulse (s)"); ax.set_ylabel("thrust per input power (mN/kW)"); ax.legend(fontsize=8)
ax.set_ylim(1, 3e3)
save(fig, "fig_s5_14_1_thrust_power", OUT, strict=False)
