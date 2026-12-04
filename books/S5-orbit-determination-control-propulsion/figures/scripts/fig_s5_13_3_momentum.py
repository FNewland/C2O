"""Figure 13.3: momentum put into the wheels by the 5 mm thrust offset against burn size, with the wheel-array authority from aocs.yaml (analysis/ch13_interfaces.py)."""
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
d = J("ch13_interfaces")["I3"]
dv = np.logspace(-2, 1.6, 200)
fig, ax = plt.subplots(figsize=(6.6, 4.0))
for off, ls in ((5.0, "-"), (1.0, "--"), (0.5, ":")):
    ax.loglog(dv, off * 1e-3 * 12.3 * dv, ls=ls, color=COLORS["accent"], label=f"offset {off} mm")
ax.axhline(d["h_xy"], color=COLORS["accent_2"], lw=1); ax.text(0.011, d["h_xy"] * 1.12, f"X/Y axis authority {d['h_xy']*1e3:.1f} mN m s", fontsize=8, color=COLORS["accent_2"])
ax.axhline(2 * d["h_xy"], color=COLORS["accent_2"], lw=1, ls="--"); ax.text(0.011, 2 * d["h_xy"] * 1.12, "pre-biased (twice)", fontsize=8, color=COLORS["accent_2"])
for k, v in d["burns"].items():
    ax.plot(v["dv"], v["H_Nms"], "o", color=COLORS["ink"], ms=5)
    ax.annotate(k, (v["dv"], v["H_Nms"]), xytext=(4, -10), textcoords="offset points", fontsize=7)
ax.set_xlabel("burn Δv (m/s)"); ax.set_ylabel("momentum to absorb (N m s)"); ax.legend(fontsize=8, loc="lower right")
save(fig, "fig_s5_13_3_momentum", OUT, strict=False)
