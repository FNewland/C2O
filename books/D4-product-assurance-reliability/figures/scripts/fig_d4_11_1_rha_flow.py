#!/usr/bin/env python3
"""Fig 11.1 -- RHA decision flow for one EEE part, following ECSS-Q-ST-60-15C Rev.1 (TID MRDM 1.2;
RVT on each flight lot when RDM < 2; LETth thresholds 15 and 60 MeV cm2/mg for SEE analysis)."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import style_ch09_12 as S
S.apply()
fig, ax = plt.subplots(figsize=(8.4, 6.2)); ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
def box(x, y, w, h, txt, fc=S.BAND):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc=fc, ec=S.BLUE, lw=0.9))
    ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=7.0, linespacing=1.2)
def arrow(x1, y1, x2, y2, lab=None):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color=S.INK, lw=0.8))
    if lab: ax.text((x1 + x2) / 2 + 0.08, (y1 + y2) / 2, lab, fontsize=7, color=S.GREY)
box(3.3, 9.0, 3.4, 0.8, "Part on the DCL (active, TID-sensitive technology)")
box(0.2, 7.0, 4.4, 1.35, "TID: TIDL from dose-depth curve at the part's\nshielding (sector or ray trace for flight);\nTIDS from data at 90 % survival / 90 % confidence")
box(5.4, 7.0, 4.4, 1.35, "SEE: LETth from heavy-ion data\n> 60: no analysis; 15-60: heavy ions;\n< 15: heavy ions and protons", fc=S.BAND2)
arrow(4.4, 9.0, 2.4, 8.35); arrow(5.6, 9.0, 7.6, 8.35)
box(0.2, 4.95, 4.4, 1.55, "RDM = TIDS / TIDL\nRDM < 1.2: mitigate (shield, replace, WCA)\n1.2 ≤ RDM < 2: RVT if the flight lot differs\nfrom the tested lot\nRDM ≥ 2: no RVT (optoelectronics excepted)")
arrow(2.4, 7.0, 2.4, 6.5)
box(5.4, 4.95, 4.4, 1.55, "Destructive (SEL, SEB, SEGR): rate x life\n< 0.1 x intrinsic failure rate, or carry it\nin the reliability model; protection circuit\ncharacterised on flight-like hardware", fc=S.BAND2)
arrow(7.6, 7.0, 7.6, 6.5)
box(5.4, 2.85, 4.4, 1.6, "Non-destructive (SEU, SET, SEFI): criticality\nat unit and system level; rate in background\nand solar-event environments; proton rate\nfrom heavy-ion data carries RDM 10", fc=S.BAND2)
arrow(7.6, 4.95, 7.6, 4.45)
box(0.2, 2.85, 4.4, 1.6, "No data and no heritage on this lot:\ntest (ESCC 22900 / MIL-STD-883 TM 1019\nfor TID; heavy-ion and proton for SEE)\nor justify replacement")
arrow(2.4, 4.95, 2.4, 4.45)
box(2.3, 0.6, 5.4, 1.5, "Radiation analysis report (draft at PDR, final at CDR for\nequipment categories C/D); RVT results compared with the\nanalysis; nonconformities raised as NCRs", fc="white")
arrow(2.4, 2.85, 4.0, 2.1); arrow(7.6, 2.85, 6.0, 2.1)
S.save(fig, "fig_d4_11_1_rha_flow")
