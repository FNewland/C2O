#!/usr/bin/env python3
"""Figure 4.2: the Arcadia perspectives (operational analysis, system need analysis, logical
architecture, physical architecture, EPBS; Voirin, Bonnet and Exertier 2015) filled with the
EOSAT-1 elements used in Chapter 4, including the functional chain acquire -> store -> downlink."""
import pathlib, sys
VOL = pathlib.Path(__file__).resolve().parents[2]
ROOT = VOL.parents[1]
sys.path.insert(0, str(ROOT / "tools/c2o_core/src"))
from c2o_core.plotting import apply_style, COLORS
import matplotlib.pyplot as plt
apply_style()
lv = [("Operational analysis", "what users need to do",
       "Ocean scientist: obtain ocean-colour scenes; operator: plan and command passes;\nentities: EOSAT-1 mission, ground network, data centre"),
      ("System need analysis", "what the system must do for them",
       "System functions: acquire image, store image, downlink image, receive commands;\nfunctional chain 'deliver a scene': acquire -> store -> downlink"),
      ("Logical architecture", "how the system works, technology-free",
       "Logical components: imaging, data handling, communications, power, attitude control;\nfunctions allocated; exchanges: image data, commands, power"),
      ("Physical architecture", "how it is built",
       "Behaviour components: flight software tasks; node components: imager, OBC, S-band\ntransponder, PCDU, battery, wings, AOCS suite, propulsion module, structure"),
      ("EPBS", "what is bought or made",
       "Configuration items: imager (made), OBC, transponder, battery, wings, AOCS suite,\npropulsion module (bought), structure and harness (made)")]
fig, ax = plt.subplots(figsize=(10, 6.2)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 6.3)
cols = [COLORS["accent"], COLORS["accent_6"], COLORS["accent_3"], COLORS["accent_2"], COLORS["accent_4"]]
for i, (t, q, e) in enumerate(lv):
    y = 5.6 - i * 1.25
    ax.text(0.15, y, f"{t}\n({q})", fontsize=8.6, weight="bold", color="white", va="center",
            bbox=dict(boxstyle="round,pad=0.45", fc=cols[i], ec=cols[i]))
    ax.text(3.35, y, e, fontsize=7.8, va="center", bbox=dict(boxstyle="round,pad=0.4", fc="white", ec=cols[i]))
    if i < 4:
        ax.annotate("", (1.3, y - 0.78), (1.3, y - 0.45), arrowprops=dict(arrowstyle="-|>", color=COLORS["grey"]))
ax.text(9.9, 0.05, "Arrows: refinement and traceability between perspectives", fontsize=7.2, color=COLORS["grey"], ha="right")
fig.savefig(VOL / "figures/out/fig_d2_04_2_arcadia.png", dpi=200, bbox_inches="tight")
print("wrote fig_d2_04_2_arcadia.png")
