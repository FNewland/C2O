import math, sys; sys.path.insert(0, 'tools/diagram_geometry'); from meas import W
F = 15; K = 18.0; CX, CY = 186, 140; RE = 6371
r = lambda alt: (RE + alt)/RE*K
rp, ra = (RE + 500)/RE, (RE + 40000)/RE
a = (rp + ra)/2; c = a - rp; b = math.sqrt(a*a - c*c)
rot = -20
ecx = CX + c*K*math.cos(math.radians(rot)); ecy = CY + c*K*math.sin(math.radians(rot))
o = [f'<circle cx="{CX}" cy="{CY}" r="{K}" class="fig-acc" fill-opacity=".25" stroke="currentColor"/>',
     f'<circle cx="{CX}" cy="{CY}" r="{r(600):.1f}" fill="none" class="fig-sig" stroke-width="1.6"/>',
     f'<circle cx="{CX}" cy="{CY}" r="{r(20200):.1f}" fill="none" stroke="currentColor" stroke-dasharray="4 3"/>',
     f'<circle cx="{CX}" cy="{CY}" r="{r(35786):.1f}" fill="none" stroke="currentColor"/>',
     f'<ellipse cx="{ecx:.1f}" cy="{ecy:.1f}" rx="{a*K:.1f}" ry="{b*K:.1f}" fill="none" stroke="currentColor" stroke-dasharray="1.5 3" transform="rotate({rot} {ecx:.1f} {ecy:.1f})"/>']
# labels
o.append(f'<line x1="{CX-15:.1f}" y1="{CY+15:.1f}" x2="{CX-30}" y2="{CY+32}" class="fig-sig" stroke-width="0.8"/>')
o.append(f'<text x="{CX-32}" y="{CY+46}" font-size="{F}" class="fig-sig" stroke="none" text-anchor="end">LEO</text>')
o.append(f'<line x1="{CX+8:.1f}" y1="{CY-16:.1f}" x2="{CX+14}" y2="{CY-40}" stroke="currentColor" stroke-width="0.8"/>')
o.append(f'<text x="{CX+2}" y="{CY-44}" font-size="{F}" fill="currentColor">Earth</text>')
o.append(f'<text x="{CX-24}" y="{CY-r(20200)-6:.1f}" font-size="{F}" fill="currentColor" text-anchor="end">MEO</text>')
apx = CX + ra*K*math.cos(math.radians(rot)); apy = CY + ra*K*math.sin(math.radians(rot))
o.append(f'<text x="{apx+6:.1f}" y="{apy-4:.1f}" font-size="{F}" fill="currentColor">HEO</text>')
o.append(f'<text x="{CX+70}" y="{CY+r(35786)+6:.1f}" font-size="{F}" fill="currentColor">GEO (35 786 km)</text>')
T = [("radius, Earth radii", True), ("LEO 600 km: 1.09", False), ("MEO 20 200 km: 4.2", False), ("GEO 35 786 km: 6.6", False), (f"HEO apogee: about {ra:.0f}", False)]
for i, (s, bold) in enumerate(T):
    o.append(f'<text x="420" y="{40+22*i}" font-size="{F}" fill="currentColor"{" font-weight=\"700\"" if bold else ""}>{s}</text>')
for i, s in enumerate(["All radii are to scale,", "and so is the Molniya", "ellipse (perigee 500 km,", "apogee 40 000 km)."]):
    o.append(f'<text x="420" y="{170+18*i}" font-size="{F}" fill="currentColor">{s}</text>'); assert 420 + W(s) < 636, s
H = int(CY + r(35786) + 14)
svg = f'<svg viewBox="0 0 640 {H}" role="img" aria-label="Orbit classes drawn around the Earth to scale in radius: LEO hugging the Earth, MEO at about four Earth radii, GEO at about six and a half Earth radii, and a Molniya ellipse for HEO with perigee near Earth and apogee far out on one side.">' + "\n".join(o) + '</svg>'
open('tools/diagram_geometry/out/ch04_d02.svg', 'w').write(svg); print(H, a, b, c, ra)
