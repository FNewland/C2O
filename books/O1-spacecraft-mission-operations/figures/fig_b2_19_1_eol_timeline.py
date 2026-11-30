"""Figure 19.1 — The end-of-life timeline for a Canadian-licensed LEO satellite
(Chapter 19 §19.4, Table 19.2; re-entry predictions from §19.5 / Table 19.3,
subsystems/prop.yaml). Not to scale."""
from b2_common import *

NAME = "fig_b2_19_1_eol_timeline"
H = 4.20
fig, ax = canvas(H)
y0 = 2.10
x0, x1 = 0.12, 5.20
arrow(ax, (x0, y0), (x1, y0), color=INK, lw=1.4)
marks = [  # x, above, below, below-level (1 near, 2 far)
    (0.20, "End-of-life\nreview\n(T − 6 months)", "notice to ISED;\ndisposal plan\nconfirmed", 1),
    (1.15, "Decision to\ndiscontinue", "notice to the remote-\nsensing authority,\nwithout delay", 2),
    (1.95, "End of\noperational\nlife", "start of the\nfive-year\nwindow", 1),
    (2.62, "NOM-014\nburns", "about a day", 2),
    (3.28, "EOL-001\npassivation", "one or two\npasses", 1),
    (4.05, "EOL-002 last\nemission =\ndecommissioning", "", 2),
    (4.95, "Re-entry", "removal notice\nto ISED; registry\ndate", 2),
]
for i, (x, up, dn, lvl) in enumerate(marks):
    diamond(ax, x, y0, 0.12, 0.12, face=SEV_R if up == "Re-entry" else INK, edge=INK)
    lu = y0 + (0.22 if i % 2 == 0 else 0.80)
    ld = y0 - (0.22 if lvl == 1 else 0.85)
    line(ax, [x, x], [y0 + 0.06, lu - 0.02], color=GREY, lw=0.6)
    ha = "right" if x > 4.5 else "left"
    dx = 0.03 if ha == "right" else -0.03
    label(ax, x + dx, lu, up, fs=FS_SMALL, va="bottom", ha=ha, ls=1.0, weight="bold")
    if dn:
        line(ax, [x, x], [y0 - 0.06, ld + 0.02], color=GREY, lw=0.6)
        label(ax, x + dx, ld, dn, fs=FS_SMALL, va="top", ha=ha, ls=1.0)
# five-year window bracket from end of operational life
yb = 3.95
line(ax, [1.95, 1.95, 5.15, 5.15], [yb - 0.06, yb, yb, yb - 0.06], color=SEV_R_EDGE, lw=1.0)
label(ax, 3.50, yb + 0.04, "five years: de-orbit or controlled re-entry (ISED)", fs=FS_SMALL, va="bottom",
      color=SEV_R_EDGE)
# 60-day final report bracket after decommissioning
yr = 0.55
line(ax, [4.05, 4.05, 4.70, 4.70], [yr + 0.06, yr, yr, yr + 0.06], color=BLUE, lw=1.0)
label(ax, 4.38, yr - 0.04, "final report\n≤ 60 days", fs=FS_SMALL, va="top", color=BLUE, ls=1.0)
label(ax, 5.15, 3.62, "re-entry predicted after 1.5 years (mean)\nor 4.2 years (solar minimum)", fs=FS_SMALL, ha="right",
      va="center", color=GREY, ls=1.0)
# failure branch (an alternative ending, not on the main line)
box(ax, 0.10, 0.10, 2.85, 0.32, "If the satellite fails instead: report within 21 days", face="white",
    edge=SEV_R_EDGE, dashed=True, fs=FS_SMALL, color=SEV_R_EDGE)
label(ax, 0.10, H - 0.06, "Not to scale", fs=FS_SMALL, ha="left", va="top", italic=True, color=GREY)
save(fig, NAME)
