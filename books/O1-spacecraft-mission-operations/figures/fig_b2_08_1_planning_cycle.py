"""Figure 8.1 — The planning cycle across three horizons (Chapter 8 §8.2).
Generic, from the chapter text."""
from b2_common import *

NAME = "fig_b2_08_1_planning_cycle"
H = 3.70
fig, ax = canvas(H)
cx = 1.55
LT = cbox(ax, cx, 3.20, "Long-term\ncampaigns, seasons, budgets", w=2.00, h=0.52, face=BAND, edge=BLUE, lw=1.2)
MT = cbox(ax, cx, 2.30, "Medium-term\nweekly plan, station bookings,\nmaintenance", w=2.00, h=0.64, face=BAND,
          edge=BLUE, lw=1.2)
ST = cbox(ax, cx, 1.30, "Short-term\ndaily timeline, pass plans,\ncommand schedule", w=2.00, h=0.64,
          face=BAND, edge=BLUE, lw=1.2)
EX = cbox(ax, cx, 0.34, "Executed on board;\ntelemetry returned", w=2.00, h=0.50, face="#e6f2e6", edge=GREEN,
          lw=1.2)
for a, b in ((LT, MT), (MT, ST), (ST, EX)):
    arrow(ax, a.Bm, b.T, color=INK, lw=1.2)
# plan vs actual (inner loop) and trends (outer loop), both on the left
xa, xb = 0.36, 0.12
line(ax, [EX.l, xa, xa], [EX.cy + 0.08, EX.cy + 0.08, ST.cy - 0.10], color=ORANGE, lw=1.1)
arrow(ax, (xa, ST.cy - 0.10), (ST.l, ST.cy - 0.10), color=ORANGE, lw=1.1)
label(ax, xa + 0.06, (EX.t + ST.b) / 2, "plan vs actual", fs=FS_SMALL, ha="left", color=ORANGE, bg="white")
line(ax, [EX.l, xb, xb], [EX.cy - 0.08, EX.cy - 0.08, LT.cy], color=PURPLE, lw=1.1, dashed=True)
arrow(ax, (xb, MT.cy), (MT.l, MT.cy), color=PURPLE, lw=1.1, dashed=True)
arrow(ax, (xb, LT.cy), (LT.l, LT.cy), color=PURPLE, lw=1.1, dashed=True)
label(ax, xb - 0.04, (MT.cy + LT.cy) / 2, "trends", fs=FS_SMALL, rot=90, color=PURPLE, bg="white")
# side inputs
ix = 4.15
FDp = cbox(ax, ix, 2.70, "Flight dynamics products:\norbit, passes, eclipses", w=1.95, face="white", edge=PURPLE)
UR = cbox(ax, ix, 1.85, "User requests", w=1.95, face="white", edge=GOLD)
AR = cbox(ax, ix, 1.20, "Anomaly reports", w=1.95, face="white", edge=SEV_R_EDGE)
arrow(ax, FDp.L, (MT.r, MT.cy + 0.15), color=PURPLE, lw=1.0)
arrow(ax, (FDp.l, FDp.cy - 0.12), (ST.r, ST.cy + 0.20), color=PURPLE, lw=1.0)
arrow(ax, UR.L, (MT.r, MT.cy - 0.15), color=GOLD, lw=1.0)
arrow(ax, AR.L, (ST.r, ST.cy - 0.10), color=SEV_R_EDGE, lw=1.0)
label(ax, ix, 3.25, "Inputs", fs=FS_SMALL, weight="bold", color=GREY)
save(fig, NAME)
