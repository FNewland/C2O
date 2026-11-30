import math, sys; sys.path.insert(0, 'tools/diagram_geometry'); from meas import W, sub
F = 15; YT = 50; ST = (320, 210); XS = (60, 320, 560); V = 70
fD = sub("f", "D")
def comp(x, sign):
    dx, dy = ST[0] - x, ST[1] - YT; L = math.hypot(dx, dy); u = (dx/L, dy/L)
    c = V*abs(u[0])                                  # |v . u| : projection of v on the line of sight
    return (x + sign*c*u[0], YT + sign*c*u[1]), c
(a_end, ca) = comp(XS[0], 1); (r_end, cr) = comp(XS[2], -1)
print("component/v =", ca/V)
o = [f'<line x1="10" y1="{YT}" x2="632" y2="{YT}" stroke="currentColor" stroke-dasharray="5 4"/>',
     f'<circle cx="{ST[0]}" cy="{ST[1]}" r="6" class="fig-acc"/>',
     '<g stroke="currentColor" fill="none" stroke-opacity=".45">' + "".join(f'<line x1="{ST[0]}" y1="{ST[1]}" x2="{x}" y2="{YT}"/>' for x in XS) + '</g>',
     "".join(f'<rect x="{x-8}" y="{YT-6}" width="16" height="12" class="fig-sig"/>' for x in XS),
     '<g stroke="currentColor" fill="none" stroke-width="1.8">' + "".join(f'<line x1="{x}" y1="{YT}" x2="{x+V}" y2="{YT}" marker-end="url(#c04c)"/>' for x in XS) + '</g>',
     f'<g class="fig-sig" stroke-width="2" fill="none"><line x1="{XS[0]}" y1="{YT}" x2="{a_end[0]:.1f}" y2="{a_end[1]:.1f}" marker-end="url(#c04cs)"/><line x1="{XS[2]}" y1="{YT}" x2="{r_end[0]:.1f}" y2="{r_end[1]:.1f}" marker-end="url(#c04cs)"/></g>']
def T(x, y, s, anchor="middle"): o.append(f'<text x="{x}" y="{y}" font-size="{F}" fill="currentColor" text-anchor="{anchor}">{s}</text>')
T(64, 30, "approaching"); T(320, 30, "closest approach"); T(522, 30, "receding")
T(95, 128, "toward station:"); o.append(f'<text x="34" y="146" font-size="{F}" fill="currentColor">{fD} large, positive</text>')
T(326, 82, "across the line of", "start"); o.append(f'<text x="326" y="100" font-size="{F}" fill="currentColor">sight: {fD} = 0,</text>'); T(326, 118, "changing fastest", "start")
T(560, 128, "away from station:"); o.append(f'<text x="494" y="146" font-size="{F}" fill="currentColor">{fD} large, negative</text>')
T(ST[0], ST[1] + 26, "station")
svg = f'''<svg viewBox="0 0 640 246" role="img" aria-label="A straight satellite track past a station. At three positions the velocity is split into a component along the line of sight. Approaching: large component toward the station, positive Doppler. At closest approach: zero component, zero Doppler, changing fastest. Receding: large component away, negative Doppler.">
<defs><marker id="c04c" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker>
<marker id="c04cs" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" class="fig-sig"/></marker></defs>
''' + "\n".join(o) + '</svg>'
open('tools/diagram_geometry/out/ch04_d05.svg', 'w').write(svg)
