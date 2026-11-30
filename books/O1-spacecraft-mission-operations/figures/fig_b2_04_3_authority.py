"""Figure 4.3 — Lines of authority in the EOSAT-1 operations centre (Chapter 4 §4.4).
Structure from §4.4 and Tables 4.2-4.3; on-board FDIR services from Chapter 3
(S12 on-board monitoring, S19 event-action)."""
from b2_common import *

NAME = "fig_b2_04_3_authority"
check_consoles()
H = 3.75
fig, ax = canvas(H)

# Mission Manager and Flight Director
box(ax, 0.06, 3.02, 1.72, 0.58, "Mission Manager\n(mission-level decisions)", face="white", edge=GREY,
    fs=FS_SMALL)
box(ax, 1.95, 3.02, 1.72, 0.58, "Flight Director\n(shift authority, GO/NO-GO)", face=BAND2, edge=ORANGE,
    fs=FS_SMALL, lw=1.4, weight="bold")
line(ax, [1.78, 1.95], [3.31, 3.31], color=INK, lw=1.3)
label(ax, 0.92, 2.95, "reaches the room only\nthrough the Flight Director", fs=FS_SMALL, va="top", color=GREY,
      italic=True, ls=1.05)

# six commanding consoles
six = CONSOLES[1:]
names = ["Power &\nThermal", "Flight\nDynamics\n(AOCS)", "TT&C", "Payload\nOperations", "Propulsion",
         "FDIR /\nSystems"]
cw, ch, cy = 0.80, 0.56, 1.30
xs = [0.06 + i * (cw + 0.084) for i in range(6)]
bus_y = 2.50
line(ax, [2.81, 2.81], [3.02, bus_y], color=INK, lw=1.3)
line(ax, [xs[0] + cw / 2, xs[-1] + cw / 2], [bus_y, bus_y], color=INK, lw=1.3)
for x, n in zip(xs, names):
    box(ax, x, cy, cw, ch, n, face="white", edge=BLUE, fs=FS_SMALL)
    arrow(ax, (x + cw / 2, bus_y), (x + cw / 2, cy + ch), color=INK, lw=1.2)
label(ax, 2.88, 2.72, "GO / NO-GO", fs=FS_SMALL, ha="left", va="center", weight="bold")

# engineering support: dashed advisory lines from below
box(ax, 0.06, 0.08, 4.18, 0.40, "Engineering support / backroom: advises the console\nthat owns each subsystem; "
    "does not command", face="white", edge=GREY, fs=FS_SMALL, dashed=True)
for x in xs[:5]:
    line(ax, [x + cw / 2, x + cw / 2], [0.48, cy], color=GREY, lw=0.9, dashed=True)
line(ax, [4.24, xs[5] + 0.12], [0.40, cy], color=GREY, lw=0.9, dashed=True)
label(ax, xs[0] + cw / 2 + 0.05, 0.86, "advice", fs=FS_SMALL, ha="left", color=GREY, italic=True, bg="white")

# on-board FDIR, under the FDIR / Systems console
box(ax, 4.36, 0.08, 0.88, 0.80, "On-board\nFDIR (S12,\nS19): acts\nautonomously", face=BAND, edge=TEAL,
    fs=FS_SMALL)
arrow(ax, (xs[5] + cw / 2 + 0.10, 0.88), (xs[5] + cw / 2 + 0.10, cy), color=TEAL, lw=1.2)
label(ax, xs[5] + cw / 2 + 0.06, 1.09, "reports", fs=FS_SMALL, color=TEAL, ha="right", va="center",
      bg="white")

# note
box(ax, 3.84, 3.02, 1.40, 0.58, "FD may command\ndirectly in an\nemergency (EMG cards)", face="white",
    edge=SEV_R_EDGE, fs=FS_SMALL, dashed=True)
arrow(ax, (3.84, 3.31), (3.67, 3.31), color=SEV_R_EDGE, lw=1.0)
save(fig, NAME)
