import math
SX, SY, D = 50, 104, 150
def arc(r, deg):
    a = math.radians(deg)
    x0, y0 = SX + r*math.cos(a), SY - r*math.sin(a)
    x1, y1 = SX + r*math.cos(a), SY + r*math.sin(a)
    return f'<path d="M{x0:.1f} {y0:.1f} A{r} {r} 0 0 1 {x1:.1f} {y1:.1f}" fill="none" stroke="currentColor" stroke-dasharray="4 4"/>'
h = 28; xe = 410; he = h*(xe-SX)/D
svg = f'''<svg viewBox="0 0 640 214" role="img" aria-label="A point source radiates into expanding spheres. A patch at distance d and the patch covered by the same cone at distance 2d, which has four times the area, so the power per square metre is a quarter.">
<circle cx="{SX}" cy="{SY}" r="6" class="fig-sig"/>
<text x="8" y="136" font-size="15" fill="currentColor">source,</text>
<text x="8" y="154" font-size="15" fill="currentColor">P watts</text>
{arc(D, 34)}
{arc(2*D, 15)}
<g class="fig-sig" fill="none" stroke-width="1" opacity=".55">
<line x1="{SX+6}" y1="{SY-h*6/D:.1f}" x2="{xe}" y2="{SY-he:.1f}"/><line x1="{SX+6}" y1="{SY+h*6/D:.1f}" x2="{xe}" y2="{SY+he:.1f}"/>
</g>
<rect x="{SX+D-6}" y="{SY-h}" width="12" height="{2*h}" class="fig-acc" fill-opacity=".35"/>
<rect x="{SX+2*D-6}" y="{SY-2*h}" width="12" height="{4*h}" class="fig-acc" fill-opacity=".15" stroke-dasharray="3 2"/>
<text x="{SX+D}" y="204" font-size="15" fill="currentColor" text-anchor="middle">distance d</text>
<text x="{SX+2*D}" y="204" font-size="15" fill="currentColor" text-anchor="middle">distance 2d</text>
<text x="424" y="74" font-size="15" fill="currentColor">the same cone of power</text>
<text x="424" y="92" font-size="15" fill="currentColor">covers 4× the area at 2d,</text>
<text x="424" y="110" font-size="15" fill="currentColor">so S falls to ¼ (−6 dB)</text>
<text x="424" y="142" font-size="15" fill="currentColor">S = P / (4πd²)</text>
</svg>'''
open('tools/diagram_geometry/out/ch01_d03.svg', 'w').write(svg)
