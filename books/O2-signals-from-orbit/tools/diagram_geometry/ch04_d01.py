import math, sys; sys.path.insert(0, 'tools/diagram_geometry'); from meas import W, sub
F = 15; CX, CY, RE, RO = 150, 142, 72, 112
th = math.radians(40)
Sx, Sy = CX + RO*math.cos(th), CY - RO*math.sin(th)
ur = (-math.cos(th), math.sin(th))            # inward radial (unit)
ut = (math.sin(th), math.cos(th))             # tangent, clockwise
gx, gy = Sx + 50*ur[0], Sy + 50*ur[1]
vx, vy = Sx + 82*ut[0], Sy + 82*ut[1]
RE_ = sub("R", "E")
svg = f'''<svg viewBox="0 0 640 276" role="img" aria-label="A circular orbit. Earth at the centre, radius R_E. The satellite at radius a equals R_E plus h. Gravity points to the centre; the velocity v is tangent to the orbit. Gravity supplies the centripetal force m v squared over a.">
<defs><marker id="c04a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker>
<marker id="c04as" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" class="fig-sig"/></marker></defs>
<circle cx="{CX}" cy="{CY}" r="{RE}" class="fig-acc" fill-opacity=".12" stroke="currentColor"/>
<circle cx="{CX}" cy="{CY}" r="{RO}" fill="none" stroke="currentColor" stroke-dasharray="5 4"/>
<line x1="{CX}" y1="{CY}" x2="{CX+RE}" y2="{CY}" stroke="currentColor" stroke-opacity=".6"/>
<line x1="{CX}" y1="{CY}" x2="{Sx:.1f}" y2="{Sy:.1f}" stroke="currentColor" stroke-opacity=".4" stroke-dasharray="3 3"/>
<line x1="{Sx:.1f}" y1="{Sy:.1f}" x2="{gx:.1f}" y2="{gy:.1f}" class="fig-sig" stroke-width="1.8" fill="none" marker-end="url(#c04as)"/>
<line x1="{Sx:.1f}" y1="{Sy:.1f}" x2="{vx:.1f}" y2="{vy:.1f}" stroke="currentColor" stroke-width="1.8" fill="none" marker-end="url(#c04a)"/>
<rect x="{Sx-7:.1f}" y="{Sy-5:.1f}" width="14" height="10" class="fig-sig"/>
<text x="{CX+20}" y="{CY+20}" font-size="{F}" fill="currentColor">{RE_}</text>
<text x="10" y="30" font-size="{F}" fill="currentColor">a = {RE_} + h</text>
<text x="{Sx+12:.1f}" y="{Sy-8:.1f}" font-size="{F}" fill="currentColor">satellite</text>
<text x="{vx+6:.1f}" y="{vy+8:.1f}" font-size="{F}" fill="currentColor">velocity v</text>
<text x="{vx+6:.1f}" y="{vy+26:.1f}" font-size="{F}" fill="currentColor">(tangent)</text>
<text x="{Sx-30:.1f}" y="{Sy-4:.1f}" font-size="{F}" class="fig-sig" stroke="none" text-anchor="end">gravity</text>
<text x="100" y="{CY+40}" font-size="{F}" fill="currentColor">Earth</text>
<text x="10" y="268" font-size="{F}" fill="currentColor">orbit, radius a</text>
<g font-size="{F}" fill="currentColor">
<text x="380" y="150">gravity = centripetal force</text>
<text x="380" y="178">G M m / a²  =  m v² / a</text>
<text x="380" y="206">⇒  v = √(μ / a)</text>
<text x="380" y="234">⇒  T = 2π a / v</text>
</g>
</svg>'''
open('tools/diagram_geometry/out/ch04_d01.svg', 'w').write(svg)
print(Sx, Sy, gx, gy, vx, vy)
