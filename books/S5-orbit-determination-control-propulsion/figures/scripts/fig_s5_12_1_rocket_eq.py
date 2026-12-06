"""Figure 12.1: Delta-v against propellant mass fraction for Isp 40-3000 s, EOSAT-1 marked (analysis/ch12_rocket_eq.py)."""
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
d = J("ch12_rocket_eq")
G0 = 9.80665
f = np.logspace(-3, np.log10(0.5), 300)
fig, ax = plt.subplots(figsize=(6.8, 4.3))
for isp, lab in ((40, "40 s cold gas (R134a)"), (70, "70 s butane"), (208, "208 s LMP-103S (former EOSAT-1 mean)"),
                 (1165, "1165 s iodine ion (EOSAT-1 design)"), (2500, "2500 s FEEP"), (3000, "3000 s")):
    ax.loglog(f * 100, isp * G0 * np.log(1 / (1 - f)), label=lab)
io = d["iodine"]
ax.plot(io["prop_fraction"] * 100, io["dv_full_m_s"], "o", color=COLORS["ink"], ms=7)
ax.annotate(f"EOSAT-1 iodine: {io['prop_fraction']*100:.2f} %, {io['dv_full_m_s']:.0f} m/s",
            xy=(io["prop_fraction"] * 100, io["dv_full_m_s"]),
            xytext=(0.12, 2500), fontsize=8, arrowprops=dict(arrowstyle="-", color=COLORS["ink"]))
ax.plot(d["prop_fraction"] * 100, d["dv_mean"], "s", color=COLORS["grey"], ms=6)
ax.annotate(f"former monopropellant: {d['prop_fraction']*100:.2f} %, {d['dv_mean']:.1f} m/s",
            xy=(d["prop_fraction"] * 100, d["dv_mean"]),
            xytext=(0.12, 8), fontsize=8, arrowprops=dict(arrowstyle="-", color=COLORS["grey"]))
ax.axhline(65.76, color=COLORS["grey"], ls="--", lw=0.8); ax.text(6, 45, "EOSAT-1 required 65.8 m/s", fontsize=8, color=COLORS["grey"])
ax.set_xlabel("propellant mass fraction m_p/m_0 (%)"); ax.set_ylabel("Δv (m/s)")
ax.set_ylim(0.3, 3e4); ax.legend(fontsize=8, loc="upper left")
save(fig, "fig_s5_12_1_rocket_eq", OUT, strict=False)
