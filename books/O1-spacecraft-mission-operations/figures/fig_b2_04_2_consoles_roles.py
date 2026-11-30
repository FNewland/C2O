"""Figure 4.2 — The seven EOSAT-1 consoles and the eleven roles (Chapter 4 §4.3).
Consoles: mcs/positions.yaml (Table 4.2). Roles and duty kinds: Table 4.3."""
from b2_common import *

NAME = "fig_b2_04_2_consoles_roles"
check_consoles()
H = 4.55
fig, ax = canvas(H)

# commanding boundary
bx0, by0, bx1, by1 = 0.06, 1.08, W - 0.06, 4.20
ax.add_patch(Rectangle((bx0, by0), bx1 - bx0, by1 - by0, facecolor="#f7f9fc", edgecolor=BLUE, lw=1.4,
                       zorder=0.6))
label(ax, bx0 + 0.08, by1 - 0.06, "Commanding authority (MCS consoles)", fs=FS, weight="bold", ha="left",
      va="top", color=BLUE)

cw, chd = 1.56, 0.68


def console(x, y, name, roles, *, fd=False):
    """roles: list of (text, dashed)"""
    box(ax, x, y, cw, chd, "", face=BAND2 if fd else "white", edge=ORANGE if fd else BLUE,
        lw=1.4 if fd else 1.1)
    label(ax, x + cw / 2, y + chd - 0.07, name, fs=FS, weight="bold", va="top")
    yy = y + chd - 0.34
    for t, d in roles:
        if d is not None:
            line(ax, [x + 0.10, x + 0.26], [yy, yy], color=INK, lw=1.0, dashed=d, z=3.5)
        label(ax, x + 0.31, yy, t, fs=FS_SMALL, ha="left", va="center")
        yy -= 0.17
    return (x, y)


# Flight Director top centre
fdx, fdy = (W - cw) / 2, 3.24
console(fdx, fdy, "Flight Director", [("Flight Director", False)], fd=True)
cols = [0.16, (W - cw) / 2, W - 0.16 - cw]
row1, row2 = 2.36, 1.26
pos = {}
pos["FDIR / Systems"] = console(cols[0], row1, "FDIR / Systems", [("SPACON (with OBDH,", False),
                                                                    ("FDIR engineering)", None)])
pos["Power & Thermal"] = console(cols[1], row1, "Power & Thermal", [("Power engineer", False),
                                                                      ("Thermal engineer", True)])
pos["Flight Dynamics (AOCS)"] = console(cols[2], row1, "Flight Dynamics (AOCS)",
                                        [("AOCS engineer", False), ("Flight dynamics spec.", True)])
pos["TT&C"] = console(cols[0], row2, "TT&C", [("TT&C engineer", False)])
pos["Payload Operations"] = console(cols[1], row2, "Payload Operations", [("Payload engineer", False)])
pos["Propulsion"] = console(cols[2], row2, "Propulsion", [("Propulsion engineer", False)])

# view-only arrow AOCS -> Propulsion
xa = cols[2] + cw / 2
arrow(ax, (xa + 0.35, row1), (xa + 0.35, row2 + chd), color=GREY, lw=1.0, dashed=True)
label(ax, xa + 0.30, (row1 + row2 + chd) / 2, "view only", fs=FS_SMALL, ha="right", va="center", color=GREY,
      italic=True)

# outside the boundary: support duties
sy, sw_, sh_ = 0.10, 1.50, 0.62
box(ax, cols[0], sy, sw_, sh_, "Ground segment engineer\n(station side; views\nTT&C and FD displays)",
    face="white", edge=GREY, fs=FS_SMALL, dashed=True)
box(ax, cols[1], sy, sw_, sh_, "Mission Manager\n(project room,\noff the loop)", face="white", edge=GREY,
    fs=FS_SMALL, dashed=True)
box(ax, cols[2], sy, sw_, sh_, "Flight dynamics\nworkstation\n(orbit products)", face="white", edge=GREY,
    fs=FS_SMALL, dashed=True)
kw = dict(color=GREY, lw=0.9, dashed=True)
# ground segment engineer -> TT&C
line(ax, [cols[0] + 0.75, cols[0] + 0.75], [sy + sh_, row2], **kw)
# Mission Manager -> Flight Director only, up the gap left of the centre column
gx = (cols[0] + cw + cols[1]) / 2
line(ax, [cols[1] + 0.30, cols[1] + 0.30, gx, gx, fdx], [sy + sh_, 0.92, 0.92, fdy + chd / 2, fdy + chd / 2], **kw)
label(ax, gx - 0.04, fdy + chd / 2 + 0.16, "Mission Manager\nto Flight\nDirector only", fs=FS_SMALL,
      ha="right", va="center", color=GREY, italic=True, ls=1.05)
# flight dynamics workstation -> Flight Dynamics (AOCS), up the right margin
xr = W - 0.11
line(ax, [cols[2] + 1.10, cols[2] + 1.10, xr, xr, cols[2] + cw], [sy + sh_, 0.92, 0.92, row1 + chd / 2,
     row1 + chd / 2], **kw)

# legend (positions from the rendered text widths, so the French fits too)
lx, ly = 0.16, 4.38
x = lx
line(ax, [x, x + 0.25], [ly, ly], color=INK, lw=1.0)
label(ax, x + 0.30, ly, "primary role", fs=FS_SMALL, ha="left")
x += 0.30 + tw("primary role", FS_SMALL) + 0.25
line(ax, [x, x + 0.25], [ly, ly], color=INK, lw=1.0, dashed=True)
label(ax, x + 0.30, ly, "combined or support duty", fs=FS_SMALL, ha="left")
x += 0.30 + tw("combined or support duty", FS_SMALL) + 0.25
r_ = Rectangle((x, ly - 0.07), 0.25, 0.14, facecolor="white", edgecolor=GREY, lw=0.9, linestyle="--")
r_._no_contain = True
ax.add_patch(r_)
label(ax, x + 0.30, ly, "outside the boundary", fs=FS_SMALL, ha="left")
save(fig, NAME)
