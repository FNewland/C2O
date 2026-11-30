"""Figure 1.1 (rev 4b): a plane EM wave drawn in oblique 3-D so that E and H are unmistakably in phase.
x (E) is up, y (H) points out of the page toward the reader (drawn down-left), z (travel) is to the right.
Both fields are sampled at the same z points; thin rungs join each axis point to both curves, so a crest of E
and a crest of H share a rung. Writes svgsrc/ch01_d01.svg (run from the book root), then convert with
tools/svg2pdf.py.  1 SVG unit = 1 pt before scaling; 15 units = 7.5 pt in print at 640 units wide."""
import math

W, H = 640, 300
X0, Y0 = 112, 142          # where the z axis starts (z = 0)
LAM = 228                  # one wavelength along z, in units
NZ = 2.0                   # wavelengths drawn
AE = 70                    # E amplitude (vertical, units)
AH = 58                    # H amplitude along the oblique y direction (units)
DX, DY = -0.34, 0.46       # screen direction of +y (toward the reader), per unit amplitude
SIG, ACC, INK, MUT = "fig-sig", "fig-acc", "currentColor", "#7d8a96"

def P(z, ex=0.0, hy=0.0):
    return (X0 + z + hy * DX, Y0 - ex + hy * DY)

def path(pts):
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)

zs = [i * (LAM * NZ) / 400 for i in range(401)]
E = [AE * math.sin(2 * math.pi * z / LAM) for z in zs]
Hh = [AH * math.sin(2 * math.pi * z / LAM) for z in zs]   # same phase as E: E x H points along +z
o = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="A plane wave travelling along z. E oscillates vertically and '
     f'H horizontally, toward and away from the reader; both cross zero and peak at the same points.">',
     '<defs><marker id="c01a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
     '<path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>']
# light planes for each field
ze = LAM * NZ
o.append(f'<path d="{path([P(0, AE), P(ze, AE), P(ze, -AE), P(0, -AE)])}z" fill="#a2275d" fill-opacity="0.05" stroke="none"/>')
o.append(f'<path d="{path([P(0, 0, AH), P(ze, 0, AH), P(ze, 0, -AH), P(0, 0, -AH)])}z" fill="#0b6e83" fill-opacity="0.06" stroke="none"/>')
# rungs every 1/16 wavelength
for k in range(int(16 * NZ) + 1):
    z = k * LAM / 16
    e = AE * math.sin(2 * math.pi * z / LAM); h = AH * math.sin(2 * math.pi * z / LAM)
    if abs(e) > 2:
        (x1, y1), (x2, y2) = P(z), P(z, e)
        o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#a2275d" stroke-opacity="0.45" stroke-width="0.8"/>')
        (x1, y1), (x2, y2) = P(z), P(z, 0, h)
        o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#0b6e83" stroke-opacity="0.45" stroke-width="0.8"/>')
# H first (behind), then the axis, then E
o.append(f'<path class="{ACC}" fill="none" stroke-width="2.2" d="{path([P(z, 0, h) for z, h in zip(zs, Hh)])}"/>')
ax0, ax1 = P(-14), P(ze + 40)
o.append(f'<line x1="{ax0[0]:.1f}" y1="{ax0[1]:.1f}" x2="{ax1[0]:.1f}" y2="{ax1[1]:.1f}" stroke="{INK}" stroke-width="1.2" marker-end="url(#c01a)"/>')
o.append(f'<path class="{SIG}" fill="none" stroke-width="2.2" d="{path([P(z, e) for z, e in zip(zs, E)])}"/>')
# labels on the curves
xe, ye = P(LAM * 0.25, AE)
o.append(f'<text x="{xe - 6:.1f}" y="{ye - 10:.1f}" font-size="15" class="{SIG}" text-anchor="middle">E</text>')
xh, yh = P(LAM * 1.25, 0, AH)
o.append(f'<text x="{xh - 4:.1f}" y="{yh + 20:.1f}" font-size="15" class="{ACC}" text-anchor="middle">H</text>')
o.append(f'<text x="{ax1[0] + 6:.1f}" y="{ax1[1] + 5:.1f}" font-size="15" fill="{INK}">z</text>')
# wavelength between the first two E crests
c1, c2 = P(LAM * 0.25, AE), P(LAM * 1.25, AE)
yl = c1[1] - 30
o.append(f'<line x1="{c1[0]:.1f}" y1="{yl:.1f}" x2="{c2[0]:.1f}" y2="{yl:.1f}" stroke="{INK}" stroke-width="1" marker-end="url(#c01a)"/>')
o.append(f'<line x1="{c2[0]:.1f}" y1="{yl:.1f}" x2="{c1[0]:.1f}" y2="{yl:.1f}" stroke="{INK}" stroke-width="1" marker-end="url(#c01a)"/>')
for c in (c1, c2):
    o.append(f'<line x1="{c[0]:.1f}" y1="{yl + 4:.1f}" x2="{c[0]:.1f}" y2="{c[1] - 4:.1f}" stroke="{MUT}" stroke-width="0.8" stroke-dasharray="2 3"/>')
o.append(f'<text x="{(c1[0] + c2[0]) / 2:.1f}" y="{yl - 7:.1f}" font-size="15" fill="{INK}" text-anchor="middle">one wavelength λ</text>')
# axis key (lower left): E up, H toward the reader, travel along z
kx, ky = 44, 258
o.append(f'<line x1="{kx}" y1="{ky}" x2="{kx}" y2="{ky - 34}" class="{SIG}" stroke-width="1.6" marker-end="url(#c01a)"/>')
o.append(f'<text x="{kx + 5}" y="{ky - 36}" font-size="15" class="{SIG}">E</text>')
o.append(f'<line x1="{kx}" y1="{ky}" x2="{kx + 34 * DX / math.hypot(DX, DY) * 1.0:.1f}" y2="{ky + 34 * DY / math.hypot(DX, DY):.1f}" class="{ACC}" stroke-width="1.6" marker-end="url(#c01a)"/>')
o.append(f'<line x1="{kx}" y1="{ky}" x2="{kx + 40}" y2="{ky}" stroke="{INK}" stroke-width="1.6" marker-end="url(#c01a)"/>')
hx, hy = kx + 34 * DX / math.hypot(DX, DY), ky + 34 * DY / math.hypot(DX, DY)
o.append(f'<text x="{hx - 6:.1f}" y="{hy + 6:.1f}" font-size="15" class="{ACC}" text-anchor="end">H</text>')
o.append(f'<text x="{kx + 46}" y="{ky + 5}" font-size="15" fill="{INK}">z: direction of travel, speed c</text>')
o.append(f'<text x="{kx + 46}" y="{ky + 24}" font-size="15" class="{ACC}">H points toward and away from you</text>')
o.append(f'<text x="{W - 12}" y="{24}" font-size="15" fill="{INK}" text-anchor="end">E and H peak together (in phase)</text>')
o.append("</svg>")
open("tools/diagram_geometry/out/ch01_d01.svg", "w").write("\n".join(o))
print("wrote svgsrc/ch01_d01.svg")
