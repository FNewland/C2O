#!/usr/bin/env python3
"""Figure 14.1 - RF verification flow for EOSAT-1 from unit test to launch site (schematic)."""
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
OUT = Path(__file__).resolve().parent.parent/"out"; OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 7.5, "figure.facecolor": "white"})
steps = [
 ("Unit level\n(supplier + EM)", "Conducted: power, spectrum,\nspurious, frequency, sensitivity,\nBER, modulation quality; TVAC\nfunctional at unit level"),
 ("Antenna level", "Patch and dipole patterns,\ngain, axial ratio, return loss;\ndeployment test of dipole"),
 ("Subsystem\n(radio + feed + antennas)", "Cable-loss and VSWR check;\nend-to-end conducted link\nthrough attenuators"),
 ("Spacecraft (PFM)", "Radiated functional test;\npattern on mock-up/PFM; EMC\n(CE, RE, self-compatibility);\nRF in TVAC; flight-software E2E"),
 ("Ground compatibility", "Recorded and live signals\nthrough station modem;\nall rungs + UHF beacon"),
 ("Launch site", "Inhibit check; abbreviated\nfunctional through RF hat\nor cable; no radiation"),
]
fig, ax = plt.subplots(figsize=(7.0, 3.4))
w, gap = 1.05, 0.12
for i, (t, d) in enumerate(steps):
    x = i*(w+gap)
    ax.add_patch(FancyBboxPatch((x, 1.6), w, 0.75, boxstyle="round,pad=0.02", fc="#1f4e79", ec="none"))
    ax.text(x+w/2, 1.975, t, ha="center", va="center", color="white", fontsize=7.5, weight="bold")
    ax.add_patch(FancyBboxPatch((x, 0.1), w, 1.35, boxstyle="round,pad=0.02", fc="#e8eef5", ec="#1f4e79", lw=0.6))
    ax.text(x+w/2, 0.78, d, ha="center", va="center", fontsize=6.4)
    if i < len(steps)-1:
        ax.annotate("", (x+w+gap, 1.975), (x+w, 1.975), arrowprops=dict(arrowstyle="->", lw=1.0))
ax.set_xlim(-0.05, len(steps)*(w+gap)); ax.set_ylim(0, 2.45); ax.axis("off")
fig.tight_layout(); fig.savefig(OUT/"fig_s8_14_1_test_flow.png", dpi=200, bbox_inches="tight")
