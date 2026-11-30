import math
CX, CY, R = 100, 125, 70
tx, ty = CX + R*math.cos(math.pi/4), CY - R*math.sin(math.pi/4)
X0, X1, P, A = 300, 620, 140, 36
def tr(y0, f):
    n = 320
    return "M" + " L".join(f"{X0+(X1-X0)*i/n:.1f} {y0 - A*f(2*math.pi*((X1-X0)*i/n)/P):.1f}" for i in range(n+1))
xm = X0 + P/8
svg = f'''<svg viewBox="0 0 640 296" role="img" aria-label="An arrow rotating in a circle. Its horizontal projection traced over time is a cosine, labelled I; its vertical projection is a sine, labelled Q.">
<defs><marker id="c01arr2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker>
<marker id="c01arr3" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" class="fig-sig"/></marker></defs>
<circle cx="{CX}" cy="{CY}" r="{R}" fill="none" stroke="currentColor" stroke-opacity=".35"/>
<line x1="20" y1="{CY}" x2="192" y2="{CY}" stroke="currentColor" stroke-width=".8" marker-end="url(#c01arr2)"/>
<line x1="{CX}" y1="212" x2="{CX}" y2="36" stroke="currentColor" stroke-width=".8" marker-end="url(#c01arr2)"/>
<text x="158" y="148" font-size="15" fill="currentColor">I (real)</text>
<text x="108" y="34" font-size="15" fill="currentColor">Q (imaginary)</text>
<line x1="{CX}" y1="{CY}" x2="{tx:.1f}" y2="{ty:.1f}" class="fig-sig" stroke-width="2.4" marker-end="url(#c01arr3)"/>
<path d="M {CX+26} {CY} A 26 26 0 0 0 {CX+26*math.cos(math.pi/4):.1f} {CY-26*math.sin(math.pi/4):.1f}" fill="none" stroke="currentColor"/>
<text x="{CX+30}" y="{CY-6}" font-size="15" fill="currentColor">θ</text>
<line x1="{tx:.1f}" y1="{ty:.1f}" x2="{tx:.1f}" y2="{CY}" stroke="currentColor" stroke-dasharray="3 3"/>
<line x1="{tx:.1f}" y1="{ty:.1f}" x2="{CX}" y2="{ty:.1f}" stroke="currentColor" stroke-dasharray="3 3"/>
<circle cx="{tx:.1f}" cy="{CY}" r="3.5" class="fig-acc"/><circle cx="{CX}" cy="{ty:.1f}" r="3.5" class="fig-acc"/>
<line x1="{X0}" y1="72" x2="{X1}" y2="72" stroke="currentColor" stroke-width=".6"/>
<line x1="{X0}" y1="190" x2="{X1}" y2="190" stroke="currentColor" stroke-width=".6"/>
<path class="fig-acc" fill="none" stroke-width="2" d="{tr(72, math.cos)}"/>
<path class="fig-sig" fill="none" stroke-width="2" d="{tr(190, math.sin)}"/>
<circle cx="{xm}" cy="{72-A*math.cos(math.pi/4):.1f}" r="3.5" class="fig-acc"/>
<circle cx="{xm}" cy="{190-A*math.sin(math.pi/4):.1f}" r="3.5" class="fig-acc"/>
<text x="620" y="22" font-size="15" fill="currentColor" text-anchor="end">I(t) = A cos(2πft + φ)</text>
<text x="620" y="250" font-size="15" fill="currentColor" text-anchor="end">Q(t) = A sin(2πft + φ)</text>
<line x1="204" y1="72" x2="292" y2="72" stroke="currentColor" stroke-dasharray="2 3"/>
<line x1="204" y1="190" x2="292" y2="190" stroke="currentColor" stroke-dasharray="2 3"/>
<text x="206" y="94" font-size="15" fill="currentColor">shadow on I</text>
<text x="206" y="212" font-size="15" fill="currentColor">shadow on Q</text>
<text x="62" y="284" font-size="15" fill="currentColor">A·e<tspan dy="-6" font-size="14.4">jθ</tspan><tspan dy="6"> = A cos θ + j·A sin θ;  θ = 2πft + φ, turning anticlockwise</tspan></text>
</svg>'''
open('tools/diagram_geometry/out/ch01_d05.svg', 'w').write(svg)
