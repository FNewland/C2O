"""Figure 12.2: specific impulse against thrust for CubeSat propulsion units, from public datasheets
(SOURCES section E), with EOSAT-1 blowdown range. Data typed in from the cited pages, checked 2026-12-01."""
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
# (name, thrust min N, thrust max N, Isp min s, Isp max s, source key)
rows = [("ECAPS 1N HPGP", 0.25, 1.0, 204, 231, "ECAPS-1N", (2.0, 600)),
        ("ECAPS 100mN HPGP", 0.03, 0.10, 196, 209, "ECAPS-100mN", (2e-3, 450)),
        ("Busek BGT-X5", 0.5, 0.5, 220, 225, "BUSEK-BGTX5", (2.0, 330)),
        ("VACCO MiPS (R134a)", 0.010, 0.010, 40, 40, "VACCO-MIPS", (2e-2, 34)),
        ("ENPULSION NANO R3 (at 350 µN)", 350e-6, 350e-6, 2500, 2500, "ENPULSION-NANO", (4e-3, 2700)),
        ("ThrustMe NPT30-I2-1U, 0.3–1.1 mN, Isp up to 2400 s (lower edge: EOSAT-1 design)", 0.3e-3, 1.1e-3, 1165, 2400, "THRUSTME-NPT30", (1.2e-4, 4300)),
        ("EOSAT-1 iodine, design point 0.80 mN, 1165 s", 0.8e-3, 0.8e-3, 1165, 1165, "prop.yaml", (2e-3, 1500)),
        ("former EOSAT-1 module (22→9.33 bar)", 0.14, 0.33, 196, 220, "FORMER_MONOPROP", (0.6, 120))]
fig, ax = plt.subplots(figsize=(6.8, 4.3))
for i, (n, f0, f1, i0, i1, src, pos) in enumerate(rows):
    c = COLORS["accent_2"] if "EOSAT" in n else COLORS["accent"]
    if f0 == f1 and i0 == i1:
        ax.plot(f0, i0, "o", color=c)
    else:
        ax.add_patch(plt.Rectangle((f0, i0), f1 - f0, max(i1 - i0, 2), color=c, alpha=0.35))
        if n.startswith("former EOSAT"):   # Isp linear in P and F proportional to P: a line
            ax.plot([f0, f1], [i0, i1], color=c, lw=1.8)
    ax.annotate(f"{n} [{src}]", xy=(np.sqrt(f0 * f1), np.sqrt(i0 * i1)), xytext=pos, fontsize=7.5, color=c,
                arrowprops=dict(arrowstyle="-", color=c, lw=0.7))
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(1e-4, 30); ax.set_ylim(25, 5000)
ax.set_xlabel("thrust (N)"); ax.set_ylabel("specific impulse (s)")
save(fig, "fig_s5_12_2_isp_thrust", OUT, strict=False)
