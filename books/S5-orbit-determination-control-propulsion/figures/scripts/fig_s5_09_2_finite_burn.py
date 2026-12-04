"""Figure 9.2: finite-burn loss against burn arc. Lines: analytic (sinc) results; markers: numerical
integration from analysis/ch09_finite_burn.py."""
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

d = J("ch09_finite_burn")
th = np.linspace(0.5, 120, 400)
x = np.radians(th)
sinc = np.sin(x / 2) / (x / 2)
fig, ax = plt.subplots(figsize=(6.8, 4.2))
ax.loglog(th, 100 * (1 - sinc), color=COLORS["accent"], label="a, inertially fixed thrust: 1 − sinc(θ/2)")
ax.loglog(th, 100 * (1 - sinc) / 2, color=COLORS["accent_2"], label="perigee lowering, velocity-tracking: (1 − sinc)/2")
rows = d["arc_table"]
ax.loglog([r["theta_deg"] for r in rows], [r["loss_a_inertial_num_pct"] for r in rows], "o", color=COLORS["accent"], label="numerical, inertially fixed")
ax.loglog([r["theta_deg"] for r in rows], [max(r["loss_a_tracking_num_pct"], 1e-7) for r in rows], "s", color=COLORS["grey"], label="numerical, tracking (a)")
da = d["disposal_arc"]
ax.loglog([da["theta_deg"]], [da["loss_num_pct"]], "D", color=COLORS["accent_2"], label="numerical, disposal part (449.5 s)")
ax.annotate("planner burn 0.85 m/s\n32 s, 2.0°", xy=(rows[0]["theta_deg"], rows[0]["loss_a_inertial_num_pct"]),
            xytext=(4, 2e-3), fontsize=8, arrowprops=dict(arrowstyle="-", color=COLORS["grey"]))
ax.set_xlabel("burn arc θ = nΔt (deg)"); ax.set_ylabel("loss (%)")
ax.set_ylim(1e-7, 50)
ax.legend(loc="lower right", fontsize=8)
save(fig, "fig_s5_09_2_finite_burn", OUT, strict=False)
