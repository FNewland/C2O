"""Figure 16.1: verification flow for the propulsion module, from requirement to close-out evidence. Schematic."""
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
fig, ax = plt.subplots(figsize=(8.4, 3.0)); ax.axis("off"); ax.grid(False)
steps = [("requirement\n(prop.yaml key,\nstandard clause)", COLORS["band"]), ("method\nA / T / I / R", COLORS["band"]),
         ("level\ncomponent, module,\nspacecraft", COLORS["band"]), ("planned in\nverification plan\n(VCD / matrix)", COLORS["band_2"]),
         ("evidence\nreport, test record,\ninspection sheet", COLORS["band_2"]), ("close-out\nat QR / AR;\nNCR if failed", COLORS["band_2"])]
for i, (t, c) in enumerate(steps):
    x = 0.2 + i * 1.4
    ax.add_patch(FancyBboxPatch((x, 0.8), 1.15, 1.2, boxstyle="round,pad=0.03", fc=c, ec=COLORS["ink"]))
    ax.text(x + 0.575, 1.4, t, ha="center", va="center", fontsize=7.5)
    if i < len(steps) - 1:
        ax.annotate("", (x + 1.38, 1.4), (x + 1.17, 1.4), arrowprops=dict(arrowstyle="-|>"))
ax.annotate("", (0.8, 0.75), (7.8, 0.75), arrowprops=dict(arrowstyle="-|>", color=COLORS["accent_2"], connectionstyle="arc3,rad=-0.25"))
ax.text(4.3, 0.12, "a failed or waived item returns to the requirement (design-review finding, waiver, or change)", ha="center", fontsize=7.5, color=COLORS["accent_2"])
ax.set_xlim(0, 8.7); ax.set_ylim(0, 2.3)
save(fig, "fig_s5_16_1_verification_flow", OUT, strict=False)
