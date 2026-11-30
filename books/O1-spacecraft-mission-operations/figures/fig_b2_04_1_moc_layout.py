"""Figure 4.1 — Generic floor plan of a mission operations centre (Chapter 4 §4.2).
Plan view, not to scale; illustrative. Room types from §4.2 (main control room,
support rooms, flight dynamics, project room, network control, separate
simulation room, backup centre at another site). Console names: the seven
EOSAT-1 consoles (mcs/positions.yaml). Drawn from the chapter's own description,
not from any published floor plan."""
import math
from b2_common import *

NAME = "fig_b2_04_1_moc_layout"
check_consoles()
H = 4.50
fig, ax = canvas(H)

# main control room
mx0, my0, mw, mh = 0.80, 0.95, 3.60, 3.10
ax.add_patch(Rectangle((mx0, my0), mw, mh, facecolor="#fbfbfb", edgecolor=INK, lw=1.6, zorder=1))
label(ax, mx0 + 0.08, my0 + 0.06, "Main control room", fs=FS, weight="bold", ha="left", va="bottom")
# wall display (four panels)
pan = ["Ground track,\ncountdown", "Spacecraft\noverview", "Alarm\nsummary", "Plan\ntimeline"]
pw = (mw - 0.30 - 0.09) / 4
wx0, wy = mx0 + 0.15, my0 + mh - 0.40
for i, t in enumerate(pan):
    box(ax, wx0 + i * (pw + 0.03), wy - 0.04, pw, 0.40, t, face=INK, edge=INK, fs=FS_SMALL, color="white",
        style="rect", lw=0.6)
label(ax, mx0 + mw / 2, wy - 0.10, "Shared wall display", fs=FS_SMALL, va="top", italic=True, color=GREY)

# consoles in two shallow arcs facing the wall
cw, ch = 0.84, 0.55
front = ["Power &\nThermal", "Flight\nDynamics\n(AOCS)", "TT&C", "Payload\nOperations"]
back = ["FDIR /\nSystems", "Flight\nDirector", "Propulsion"]
seats = {}
fxs = [mx0 + 0.10 + k * (cw + 0.04) for k in range(4)]
fys = [2.82, 2.70, 2.70, 2.82]
for nm, x, y in zip(front, fxs, fys):
    box(ax, x, y, cw, ch, nm, face=BAND, edge=BLUE, fs=FS_SMALL, lw=0.9, style="rect")
    seats[nm] = (x + cw / 2, y, y + ch)
bxs = [mx0 + 0.35, mx0 + mw / 2 - cw / 2, mx0 + mw - 0.35 - cw]
bys = [1.82, 1.70, 1.82]
for nm, x, y in zip(back, bxs, bys):
    fd = "Director" in nm
    box(ax, x, y, cw, ch, nm, face=BAND2 if fd else BAND, edge=ORANGE if fd else BLUE, fs=FS_SMALL,
        lw=1.4 if fd else 0.9, style="rect")
    seats[nm] = (x + cw / 2, y, y + ch)
fx, fyb, fyt = seats["Flight\nDirector"]
for nm, (x, yb_, yt_) in seats.items():
    if "Director" in nm:
        continue
    if yb_ > fyt:           # front row: line from FD top to console bottom
        line(ax, [fx, x], [fyt, yb_], color=ORANGE, lw=0.7, dashed=True, z=1.2)
    else:                   # same row: line from FD side
        sx = fx + (-cw / 2 if x < fx else cw / 2)
        line(ax, [sx, x + (cw / 2 if x < fx else -cw / 2)], [fyb + ch / 2, yb_ + ch / 2], color=ORANGE,
             lw=0.7, dashed=True, z=1.2)
label(ax, fx, fyb - 0.08, "Flight Director: line of sight to every console", fs=FS_SMALL, va="top",
      color=ORANGE)

# surrounding rooms
def room(x, y, w, h, t, dashed=False, glass=False):
    ax.add_patch(Rectangle((x, y), w, h, facecolor="white", edgecolor=INK, lw=1.0,
                           linestyle="--" if dashed else "-", zorder=1))
    label(ax, x + w / 2, y + h / 2, t, fs=FS_SMALL, ls=1.1)


room(0.05, 2.75, 0.70, 1.30, "Support\nroom\n(back-\nroom\nengineers)")
room(0.05, 0.95, 0.70, 1.70, "Flight\ndynamics\nroom")
room(4.45, 2.75, 0.80, 1.30, "Project /\ncustomer\nroom")
# glass wall between project room and MCR
line(ax, [4.40, 4.40], [2.85, 3.95], color=TEAL, lw=3.0, z=2)
label(ax, 4.45 + 0.40, 2.83, "glass wall", fs=FS_SMALL, va="bottom", color=TEAL, italic=True)
room(4.45, 0.95, 0.80, 1.70, "Network\nand\nstation\ncontrol")
# simulation room: separate, below, not adjoining the MCR
room(0.05, 0.05, 1.95, 0.58, "Simulation room\n(separate; training only)", dashed=True)
# backup control centre, off-site, with a network link
box(ax, 3.25, 0.05, 2.00, 0.58, "Backup control centre\n(another site)", face="white", edge=INK, fs=FS_SMALL,
    dashed=True, style="rect")
line(ax, [4.25, 4.25], [0.63, 0.95], color=GREY, lw=1.0, ls=(0, (1, 1.5)))
label(ax, 4.30, 0.79, "network link", fs=FS_SMALL, ha="left", va="center", color=GREY, italic=True)
label(ax, 2.62, 4.40, "Plan view; illustrative, not to scale", fs=FS_SMALL, va="center", italic=True, color=GREY)

save(fig, NAME)
