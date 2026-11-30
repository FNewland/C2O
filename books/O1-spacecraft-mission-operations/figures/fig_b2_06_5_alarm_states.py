"""Figure 6.5 — The alarm life cycle (Chapter 6 §6.7.2, Table 6.8). States and
transitions as in the open MCS (sim/packages/smo-mcs/src/smo_mcs/alarm_state.py:
ISA-18.2-style UNACK/ACK x ACTIVE/RTN; event alarms close on acknowledgement;
played-back telemetry never raises or clears a live alarm). Drawn from the
chapter text; no figure copied."""
from b2_common import *

NAME = "fig_b2_06_5_alarm_states"
H = 3.75
fig, ax = canvas(H)
bw, bh = 1.72, 0.62
xl, xr = 0.40, 3.12
yt, yb = 2.55, 0.95
S = {}
S["ua"] = cbox(ax, xl + bw / 2, yt + bh / 2, "UNACK, ACTIVE\nshown and annunciated", w=bw, h=bh, face=SEV_Y,
               edge=GOLD, lw=1.3)
S["aa"] = cbox(ax, xr + bw / 2, yt + bh / 2, "ACK, ACTIVE\nstanding alarm", w=bw, h=bh, face="white", edge=GOLD,
               lw=1.1)
S["ur"] = cbox(ax, xl + bw / 2, yb + bh / 2, "UNACK, RETURNED\nTO NORMAL\nshown, marked RTN", w=bw, h=bh + 0.12,
               face="white", edge=GOLD, lw=1.1)
S["ar"] = cbox(ax, xr + bw / 2, yb + bh / 2, "ACK, RETURNED TO\nNORMAL: removed from\nlive list; kept in journal",
               w=bw, h=bh + 0.12, face="#eeeeee", edge=GREY, lw=1.1)
# condition raised -> UA
arrow(ax, (S["ua"].cx, H - 0.10), S["ua"].T, color=INK, lw=1.2)
label(ax, S["ua"].cx + 0.06, H - 0.18, "condition raised", fs=FS_SMALL, ha="left", va="center")
# acknowledge: left -> right, both rows
for a, b in (("ua", "aa"), ("ur", "ar")):
    arrow(ax, (S[a].r, S[a].cy + 0.08), (S[b].l, S[b].cy + 0.08), color=BLUE, lw=1.1)
    label(ax, (S[a].r + S[b].l) / 2, S[a].cy + 0.13, "operator\nacknowledges", fs=FS_SMALL, va="bottom",
          color=BLUE, ls=1.0)
# condition clears: top -> bottom, both columns
for a, b in (("ua", "ur"), ("aa", "ar")):
    arrow(ax, (S[a].cx - 0.20, S[a].b), (S[b].cx - 0.20, S[b].t), color=GREEN, lw=1.1)
    label(ax, S[a].cx - 0.26, (S[a].b + S[b].t) / 2, "condition\nclears", fs=FS_SMALL, ha="right",
          color=GREEN, ls=1.0)
# re-raise from RTN states back to ACTIVE (UNACK)
arrow(ax, (S["ur"].cx + 0.25, S["ur"].t), (S["ua"].cx + 0.25, S["ua"].b), color=ORANGE, lw=1.0, dashed=True)
label(ax, S["ur"].cx + 0.31, (S["ur"].t + S["ua"].b) / 2, "re-raised", fs=FS_SMALL, ha="left", color=ORANGE)
arrow(ax, (S["ar"].l + 0.15, S["ar"].t), (S["ua"].r - 0.10, S["ua"].b), color=ORANGE, lw=1.0, dashed=True)
label(ax, (S["ar"].l + 0.15 + S["ua"].r - 0.10) / 2 - 0.02, (S["ar"].t + S["ua"].b) / 2 + 0.28, "re-raised",
      fs=FS_SMALL, ha="left", color=ORANGE)
# event alarms
ey = 0.30
e1 = cbox(ax, 1.05, ey, "Event alarm: UNACK", face=SEV_Y, edge=GOLD)
e2 = cbox(ax, 3.05, ey, "closed (journal)", face="#eeeeee", edge=GREY)
arrow(ax, e1.R, e2.L, color=BLUE, lw=1.1)
label(ax, (e1.r + e2.l) / 2, ey + 0.06, "ack", fs=FS_SMALL, va="bottom", color=BLUE)
# note
box(ax, 3.95, 0.04, 1.30, 0.72, "Played-back\ntelemetry never\nraises or clears\na live alarm", face="white",
    edge=TEAL, fs=FS_SMALL, dashed=True)
save(fig, NAME)
