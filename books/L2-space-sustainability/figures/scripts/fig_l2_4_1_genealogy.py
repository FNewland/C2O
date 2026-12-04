#!/usr/bin/env python3
"""Figure 4.1 -- genealogy of the debris-mitigation instruments, 2002-2028, as a dated list
coloured by kind of instrument. Dates from the documents themselves (SOURCES.md):
IADC-02-01 revision history (2002, 2007, 2020, 2021, 2025); UN debris guidelines endorsed by
GA resolution 62/217 (22 Dec 2007), published as ST/SPACE/49 (2010); ESSB-ST-U-004 (Dec 2017);
LTS guidelines (A/74/20, Jun 2019); NASA-STD-8719.14C (Nov 2021); FCC 22-74 (Sep 2022; applies to
satellites launched after 29 Sep 2024); ISO 24113:2023 (May 2023); ESSB-ST-U-007 (Oct 2023) and
ESA/ADMIN/IPOL(2023)1 (Nov 2023); ECSS-U-AS-10C Rev.2 (Feb 2024); Zero Debris Charter signatures
(May 2024); ESSB-HB-U-002 Issue 3 (Jun 2025) and ESSB-HB-U-003 (Sep 2025); ISED SMSE-009-26
(Apr 2026; applies to satellites launched from about Apr 2028, Decision D19 as read in O1 Ch. 19)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import l2_fig_early_common as c  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

c.apply_style()
C = c.COLORS
K = {"g": ("International guideline", C["accent"]), "s": ("Standard", C["accent_3"]),
     "a": ("Agency requirement or policy", C["accent_4"]), "l": ("Licence condition", C["accent_2"]),
     "c": ("Charter", C["accent_5"])}
ev = [
    (2002.79, "g", "IADC guidelines, first issue (IADC-02-01)"),
    (2007.67, "g", "IADC Rev. 1"),
    (2007.97, "g", "UN debris guidelines endorsed (GA res. 62/217); ST/SPACE/49, 2010"),
    (2017.92, "a", "ESSB-ST-U-004, ESA re-entry safety (casualty < 1e-4)"),
    (2019.47, "g", "UN guidelines for long-term sustainability (A/74/20)"),
    (2020.17, "g", "IADC Rev. 2: disposal success at least 90 %"),
    (2021.44, "g", "IADC Rev. 3"),
    (2021.85, "a", "NASA-STD-8719.14C"),
    (2022.75, "l", "FCC 22-74: five-year disposal rule (US)"),
    (2023.37, "s", "ISO 24113:2023, 4th edition"),
    (2023.83, "a", "ESSB-ST-U-007 and ESA policy: 5 years, zero debris by 2030"),
    (2024.11, "s", "ECSS-U-AS-10C Rev. 2 adopts ISO 24113"),
    (2024.39, "c", "Zero Debris Charter: first national signatures"),
    (2024.75, "l", "FCC rule applies to satellites launched from here"),
    (2025.04, "g", "IADC Rev. 4: constellations, trackability"),
    (2025.49, "a", "ESSB-HB-U-002 Issue 3 (verification); ESSB-HB-U-003 (demise)"),
    (2026.29, "l", "ISED SMSE-009-26: five years, 90 % (Canada)"),
    (2028.29, "l", "ISED conditions apply to satellites launched from here (D19)"),
]
fig, ax = plt.subplots(figsize=(7.4, 4.6))
n = len(ev)
for i, (x, k, t) in enumerate(ev):
    y = n - i
    col = K[k][1]
    ax.plot([2001, x], [y, y], color=C["grey_light"], lw=0.5, zorder=0)
    ax.plot(x, y, "o", color=col, ms=5)
    ax.text(x + 0.35, y, t, va="center", fontsize=6.9, color=C["ink"])
ax.set_xlim(2001, 2046)
ax.set_ylim(0.3, n + 0.7)
ax.set_yticks([])
ax.spines["left"].set_visible(False)
ax.set_xticks(range(2002, 2030, 4))
ax.tick_params(axis="x", labelsize=7)
ax.spines["bottom"].set_bounds(2001, 2029)
h = [Line2D([], [], marker="o", ls="", color=v[1], label=v[0]) for v in K.values()]
ax.legend(handles=h, fontsize=6.8, loc="upper right")
c.save(fig, "fig_l2_4_1_genealogy")
