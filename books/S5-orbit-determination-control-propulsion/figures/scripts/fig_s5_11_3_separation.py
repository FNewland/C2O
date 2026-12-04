"""Figure 11.3: separation of EOSAT-1 from its unmanoeuvred position against lead time for tangential burns
of 10-100 mm/s (CW), with numerical two-body + J2 checks for 29.4 mm/s (analysis/ch11_cam_sizing.py)."""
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
d = J("ch11_cam_sizing")
T = d["T_s"]; n = d["n"]
t = np.linspace(0, 15 * T, 3000)
fig, ax = plt.subplots(figsize=(6.8, 4.2))
for dv, c in ((0.010, COLORS["accent_3"]), (0.0294, COLORS["accent"]), (0.100, COLORS["accent_2"])):
    x = 2 * dv / n * (1 - np.cos(n * t)); y = dv / n * (4 * np.sin(n * t) - 3 * n * t)
    ax.plot(t / T, np.hypot(x, y), color=c, label=f"{dv*1e3:.1f} mm/s, CW total")
    ax.plot(t / T, np.abs(x), color=c, lw=0.8, ls=":")
for key, k in (("check_1orbit_J2", 1), ("check_15orbit_J2_29mm", 15)):
    ax.plot(k, d[key]["total_m"], "o", color=COLORS["ink"], ms=5)
ax.plot([], [], "o", color=COLORS["ink"], label="numerical, two-body + J2")
ax.plot([], [], ":", color=COLORS["grey"], label="radial component (CW)")
ax.axhline(500, color=COLORS["grey"], lw=0.8, ls="--"); ax.text(10.5, 560, "500 m", fontsize=8, color=COLORS["grey"])
ax.set_yscale("log"); ax.set_ylim(1, 5e4)
ax.set_xlabel("lead time from burn to TCA (orbits)"); ax.set_ylabel("displacement at TCA (m)")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=3, fontsize=8)
save(fig, "fig_s5_11_3_separation", OUT, strict=False)
