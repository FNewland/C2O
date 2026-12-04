#!/usr/bin/env python3
"""Fig 9.2 -- Assurance flow for a commercial plastic part (PEM) on EOSAT-1, from selection to kitting.
Steps and numbers from EEE-INST-002 Section M4 (PEM policy, Tables 1-2, Level 2 column) and the PDM DCL."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import style_ch09_12 as S
S.apply()
steps = [("Selection", "manufacturer or\nfranchised distributor;\ndate code < 3 y\nat installation"),
         ("DPA first", "package, assembly\nand die on a lot\nsample; gross\ndefects: reject lot"),
         ("Screening\n(100 %)", "visual, 20 temp.\ncycles, X-ray, C-SAM,\nelectrical; burn-in\n160 h at 125 °C static\n+ dynamic; PDA ≤ 10 %"),
         ("Qualification", "lot-specific\nsample tests; no\nqualification by\nflight history"),
         ("Radiation", "lot-specific TID\nand SEE data or\ntest (Chapter 11);\nRLAT separate from\nhermetic versions"),
         ("Storage &\nkitting", "dry, ESD-safe,\nclean; serialised;\ntraceable to lot\nand date code")]
fig, ax = plt.subplots(figsize=(9.6, 2.9)); ax.set_xlim(0, 6); ax.set_ylim(0, 2.2); ax.axis("off")
for i, (h, b) in enumerate(steps):
    x = i + 0.06
    ax.add_patch(FancyBboxPatch((x, 0.15), 0.88, 1.75, boxstyle="round,pad=0.02,rounding_size=0.06",
                                fc=S.BAND if i % 2 == 0 else S.BAND2, ec=S.BLUE, lw=0.9))
    ax.text(x + 0.44, 1.62, h, ha="center", va="center", fontsize=8.2, weight="bold")
    ax.text(x + 0.44, 0.78, b, ha="center", va="center", fontsize=7.2, linespacing=1.25)
    if i < len(steps) - 1:
        ax.annotate("", xy=(i + 1.06, 1.0), xytext=(i + 0.95, 1.0), arrowprops=dict(arrowstyle="-|>", color=S.INK, lw=0.9))
S.save(fig, "fig_d4_09_2_cots_flow")
