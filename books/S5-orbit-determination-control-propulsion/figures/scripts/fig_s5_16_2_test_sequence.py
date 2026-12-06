"""Figure 16.2: test sequence for EOSAT-1's iodine thruster from the supplier's unit tests to the spacecraft. Schematic."""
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
from matplotlib.patches import FancyBboxPatch
rows = [("Unit (supplier)", ["firing in vacuum:\nF, Isp, P (N1, LOW)", "neutralisers:\nemission, switchover", "reservoir warm-up,\nthermostat, loss", "cycle-life test\n(qual. unit, 1270)"]),
        ("Unit (delivered,\niodine loaded)", ["mass, CG,\nthrust axis", "functional:\nPPU, heater, TM", "electrical:\n82 W line, trip", "EMC: RF discharge,\ngrid HV"]),
        ("Spacecraft\n(environment)", ["vibration and shock\nwith iodine loaded", "TVAC: warm-up,\nmodule temperature", "functional\nrepeat", "plume view and\ncontamination check"]),
        ("Spacecraft\n(final)", ["inhibit check\n(each one)", "arm/abort\nsoftware tests", "mass properties,\nthrust offset", "hazardous-material\ndeclaration"])]
fig, ax = plt.subplots(figsize=(8.6, 4.2)); ax.axis("off"); ax.grid(False)
for j, (lab, items) in enumerate(rows):
    y = 3.3 - j * 1.0
    ax.text(0.1, y, lab, fontsize=8.5, va="center", weight="semibold")
    for i, t in enumerate(items):
        x = 1.7 + i * 1.75
        ax.add_patch(FancyBboxPatch((x, y - 0.35), 1.5, 0.7, boxstyle="round,pad=0.02", fc=COLORS["band"] if j % 2 == 0 else COLORS["band_2"], ec=COLORS["ink"]))
        ax.text(x + 0.75, y, t, ha="center", va="center", fontsize=7)
        if i < 3: ax.annotate("", (x + 1.73, y), (x + 1.52, y), arrowprops=dict(arrowstyle="-|>"))
    if j < 3: ax.annotate("", (1.2, y - 0.62), (1.2, y - 0.38), arrowprops=dict(arrowstyle="-|>"))
ax.set_xlim(0, 8.8); ax.set_ylim(-0.2, 3.8)
save(fig, "fig_s5_16_2_test_sequence", OUT, strict=False)
