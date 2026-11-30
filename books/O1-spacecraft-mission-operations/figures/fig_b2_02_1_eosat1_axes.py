"""Figure 2.1 — EOSAT-1 in its nominal attitude: body axes and the units an
operator commands. Isometric line drawing; dimensions from geometry.yaml
(bus 0.100 x 0.226 x 0.366 m; wings 2 x 0.209 x 0.342 m panels per side);
unit faces from geometry.yaml, manual/00_mission_overview.md §4.1,
subsystems/ttc.yaml sband_antennas and subsystems/prop.yaml thrust_axis.
The magnetometer boom's face is not given in the configuration: it is drawn
schematically (note on the figure)."""
import math
from b2_common import *

NAME = "fig_b2_02_1_eosat1_axes"
geo = load_yaml("geometry.yaml")
bx, by, bz = geo["bus"]["size_m"]
pw, ph = geo["wings"][0]["panel_size_m"]
npan = geo["wings"][0]["panels"]

H = 3.85
fig, ax = canvas(H)
S = 2.55                       # inches per metre
C = math.cos(math.radians(30))
OX, OY = 2.62, 1.92            # screen position of the body centre


def P(x, y, z):
    return (OX + S * (-C * x + C * y), OY + S * (-0.5 * x - 0.5 * y + z))


def poly(pts, face, edge=INK, lw=0.9, ls="-", z=2, alpha=1.0, hatch=None):
    ax.add_patch(Polygon([P(*p) for p in pts], closed=True, facecolor=face, edgecolor=edge, lw=lw,
                         linestyle=ls, zorder=z, alpha=alpha, hatch=hatch))


hx, hy, hz = bx / 2, by / 2, bz / 2
CELL = "#cfd9e6"


def wing(sign, zo):
    y0 = sign * hy
    for k in range(npan):
        ya, yb = y0 + sign * k * pw, y0 + sign * (k + 1) * pw
        poly([(0, ya, -ph / 2), (0, yb, -ph / 2), (0, yb, ph / 2), (0, ya, ph / 2)], CELL,
             edge=BLUE, lw=0.9, z=zo)
        # cell grid
        for f in (0.33, 0.67):
            yy = ya + (yb - ya) * f
            a, b = P(0, yy, -ph / 2), P(0, yy, ph / 2)
            line(ax, [a[0], b[0]], [a[1], b[1]], color=BLUE, lw=0.35, z=zo + 0.1)
    # drive shaft stub
    a, b = P(0, y0, 0), P(0, y0 + sign * 0.02, 0)
    line(ax, [a[0], b[0]], [a[1], b[1]], color=INK, lw=2.0, z=zo + 0.2)


wing(-1, 1.0)                  # -Y wing, behind the body
# body: visible faces +X, +Y, +Z
poly([(hx, -hy, -hz), (hx, hy, -hz), (hx, hy, hz), (hx, -hy, hz)], "#e9eef4", z=3)        # +X
poly([(-hx, hy, -hz), (hx, hy, -hz), (hx, hy, hz), (-hx, hy, hz)], "#dfe6ee", z=3)        # +Y
poly([(-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)], "#f4f6f9", z=3)        # +Z
# hidden edges (dashed) of the -X / -Z faces
for a, b in (((-hx, -hy, -hz), (hx, -hy, -hz)), ((-hx, -hy, -hz), (-hx, hy, -hz)),
             ((-hx, -hy, -hz), (-hx, -hy, hz))):
    pa, pb = P(*a), P(*b)
    line(ax, [pa[0], pb[0]], [pa[1], pb[1]], color=GREY, lw=0.6, dashed=True, z=3.1)
wing(+1, 4.0)                  # +Y wing, in front

# units on the visible faces
def dot(x, y, z, r=0.035, face="white", edge=INK, zo=5, shape="c"):
    cx, cy = P(x, y, z)
    if shape == "c":
        ax.add_patch(Ellipse((cx, cy), r * 2, r * 1.3, facecolor=face, edgecolor=edge, lw=0.8, zorder=zo))
    else:
        ax.add_patch(Rectangle((cx - r, cy - r * 0.7), 2 * r, 1.4 * r, facecolor=face, edgecolor=edge,
                               lw=0.8, zorder=zo))
    return cx, cy


st1 = dot(*geo["star_trackers"][0]["position_m"], face=INK)
st2 = dot(*geo["star_trackers"][1]["position_m"], face=INK)
# ST2 boresight canted 45 deg towards +Y
b0 = P(*geo["star_trackers"][1]["position_m"])
b1 = P(0.025, 0.06 + 0.07, 0.183 + 0.07)
arrow(ax, b0, b1, color=INK, lw=0.8, ms=5, z=5.5)
b1a = P(0.025, -0.06, 0.183 + 0.10)
arrow(ax, st1, b1a, color=INK, lw=0.8, ms=5, z=5.5)
sbz = dot(*[a for a in geo["antennas"] if a["id"] == "sband_patch_zenith"][0]["position_m"],
          r=0.05, face=ORANGE, edge=ORANGE, shape="s")
gps = dot(-0.025, 0.07, hz, r=0.03, face=GREEN, edge=GREEN)          # +Z face, position indicative
css_x = dot(hx, -0.07, 0.12, r=0.025, face=GOLD, edge=GOLD, shape="s")   # one CSS head per face
css_y = dot(-0.02, hy, 0.13, r=0.025, face=GOLD, edge=GOLD, shape="s")
# UHF whip (dipole near the top of -X, deployed along -X)
u = [a for a in geo["antennas"] if a["id"] == "uhf_dipole"][0]
ua = P(*u["position_m"])
ub = P(u["position_m"][0] - u["length_m"], 0.0, u["position_m"][2])
line(ax, [ua[0], ub[0]], [ua[1], ub[1]], color=PURPLE, lw=1.6, z=2.5)
# magnetometer boom (schematic: the configuration does not give its face)
ma, mb = P(hx, -hy, -0.15), P(hx + 0.05, -hy - 0.12, -0.17)
line(ax, [ma[0], mb[0]], [ma[1], mb[1]], color=INK, lw=1.2, z=4.5)
ax.add_patch(Circle(mb, 0.035, facecolor="white", edgecolor=INK, lw=0.8, zorder=4.6))
# imager aperture on -Z (hidden): dashed ellipse below
im = P(0, 0, -hz)
ax.add_patch(Ellipse(im, 0.16, 0.09, facecolor="none", edgecolor=GREY, lw=0.8, ls="--", zorder=3.2))
# thruster on -X, thrust along +X
th = P(-hx, 0, 0)
ax.add_patch(Circle(th, 0.03, facecolor="none", edgecolor=GREY, lw=0.8, ls="--", zorder=3.2))
ta, tb = P(hx, 0.0, -0.02), P(hx + 0.30, 0.0, -0.02)
arrow(ax, ta, tb, color=ORANGE, lw=1.4, ms=8, z=6)

# ---------------------------------------------------------------- labels
def lab(xy_anchor, xy_text, text, ha="left", color=INK, dashed=False):
    line(ax, [xy_anchor[0], xy_text[0] + (-0.03 if ha == "left" else 0.03)],
         [xy_anchor[1], xy_text[1]], color=GREY, lw=0.6, dashed=dashed, z=7)
    label(ax, xy_text[0], xy_text[1], text, fs=FS, ha=ha, va="center", color=color, z=8, ls=1.1)


lab(st1, (1.45, 3.68), "Star tracker 1")
lab(st2, (2.55, 3.62), "Star tracker 2\n(canted 45° to +Y)")
lab(sbz, (3.95, 3.28), "S-band patch (+Z;\nsecond patch on −Z)")
lab(gps, (3.95, 2.92), "GPS antenna (+Z)")
lab(ub, (3.95, 2.62), "UHF beacon whip")
lab(P(0, hy + 1.5 * pw, ph / 2 - 0.03), (3.95, 2.30), "Deployable wing")
lab(P(0, hy + 0.01, 0.02), (3.95, 1.95), "Solar array\ndrive (Y axis)")
lab(css_x, (0.05, 2.55), "Coarse Sun sensor\n(one on each face)")
lab(mb, (0.05, 1.95), "Magnetometer on a\nboom (schematic)")
lab(tb, (0.05, 1.40), "Thrust axis +X\n(nozzle on −X)", color=ORANGE)
lab(im, (0.05, 0.85), "Imager aperture and\nradiator (−Z, nadir)", dashed=True)

# Earth (nadir) and Sun arrows
e0 = P(0, 0, -hz)
arrow(ax, (e0[0], e0[1] - 0.15), (e0[0], 0.42), color=GREEN, lw=1.4)
label(ax, e0[0] + 0.07, 0.36, "To Earth (nadir, −Z)", fs=FS, ha="left", color=GREEN)
arrow(ax, (0.80, 3.30), (1.30, 3.02), color=GOLD, lw=1.6)
label(ax, 0.05, 3.55, "Sun: on the −Y\nside all year\n(β −21° to −31°)", fs=FS, ha="left", va="center")

# body-axis triad
tx, ty = 4.62, 0.98
for v in ((0.22, 0, 0), (0, 0.22, 0), (0, 0, 0.22)):
    d = (S * (-C * v[0] + C * v[1]), S * (-0.5 * v[0] - 0.5 * v[1] + v[2]))
    arrow(ax, (tx, ty), (tx + d[0], ty + d[1]), color=INK, lw=1.1)
label(ax, tx - 0.40, ty - 0.38, "+X\nvelocity", fs=FS, ha="center", va="top")
label(ax, tx + 0.40, ty - 0.38, "+Y orbit\nnormal", fs=FS, ha="center", va="top")
label(ax, tx, ty + 0.60, "+Z zenith", fs=FS, ha="center", va="bottom")

save(fig, NAME)
