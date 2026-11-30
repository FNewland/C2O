# ch04_d03 TLE anatomy. Rev 3 change ported: monospace TLE in DejaVu Sans Mono (rev 3 PDF), textLength dropped so
# the boxes line up with the real glyph advance (0.602 em). Checksums of both lines verified (3 and 9).
import sys; sys.path.insert(0, 'tools/diagram_geometry'); from meas import W
VW = 564; FM = 13; CW = 0.6021*FM; X0 = 12; FS = 13.5
L1 = '1 68433U 26067T   26277.89093162  .00003925  00000+0  19483-3 0  9993'
L2 = '2 68433  97.4700 234.7214 0007083  51.4103 308.7765 15.18257310 28579'
cx = lambda i: X0 + CW*i
o = []
def box(i0, i1, y, cls, op):
    o.append(f'<rect x="{cx(i0)-1:.1f}" y="{y}" width="{CW*(i1-i0)+2:.1f}" height="21" class="{cls}" fill-opacity="{op}"/>')
y1, y2 = 70, 162
for i0, i1, c, op in [(2, 7, "fig-acc", ".18"), (18, 32, "fig-sig", ".18"), (53, 61, "fig-noise", ".25")]: box(i0, i1, y1 - 15, c, op)
for i0, i1, c, op in [(8, 16, "fig-acc", ".18"), (17, 25, "fig-noise", ".2"), (26, 33, "fig-sig", ".18"), (34, 42, "fig-noise", ".2"), (43, 51, "fig-noise", ".12"), (52, 63, "fig-acc", ".28")]: box(i0, i1, y2 - 15, c, op)
o.append(f'<text x="{X0}" y="{y1}" font-family="DejaVu Sans Mono" font-size="{FM}" fill="currentColor" xml:space="preserve">{L1}</text><text x="{X0}" y="{y2}" font-family="DejaVu Sans Mono" font-size="{FM}" fill="currentColor" xml:space="preserve">{L2}</text>')
def T(x, y, s): o.append(f'<text x="{x:.1f}" y="{y}" font-size="{FS}" fill="currentColor">{s}</text>'); return x + W(s, FS)
T(cx(2) - 4, y1 - 22, "NORAD id")
T(cx(18), y1 - 40, "epoch: year 2026, day 277.89093"); T(cx(18), y1 - 22, "= 4 October, 21:22.9 UTC")
T(cx(53), y1 + 26, "B*: drag term")
T(cx(17), y2 - 22, "RAAN 234.72°"); T(cx(34), y2 - 22, "arg. of perigee"); e = T(cx(52), y2 - 22, "mean motion"); assert e < VW - 4
T(cx(8) - 20, y2 + 26, "inclination 97.47°"); T(cx(43), y2 + 26, "mean anomaly")
T(cx(26) - 20, y2 + 44, "eccentricity 0.0007083")
e = T(X0, y2 + 66, "mean motion 15.18257 rev/day → a = 6889 km (Worked example 4.1)"); assert e < VW - 4, e
H = y2 + 76
svg = f'<svg viewBox="0 0 {VW} {H}" role="img" aria-label="The two-line element set of T-MicroSat-2, NORAD 68433, with fields annotated. Line 1: NORAD id 68433, epoch 26277.89093162, B-star drag term 19483-3. Line 2: inclination 97.4700 degrees, right ascension of the ascending node 234.7214 degrees, eccentricity 0.0007083, argument of perigee 51.4103, mean anomaly 308.7765, mean motion 15.18257310 revolutions per day.">' + "\n".join(o) + '</svg>'
open('tools/diagram_geometry/out/ch04_d03.svg', 'w').write(svg); print(H, cx(69))
