import sys; sys.path.insert(0, 'tools/diagram_geometry'); from meas import W, sub
F = 15; R = sub("R", "E")
eq = [(146, "angle OGS = 90° + ε"), (176, "law of cosines:"), (196, f"({R}+h)² = {R}² + d²"), (216, f"      + 2{R} d sin ε"),
      (246, "solve the quadratic for d:"), (266, f"d = √(({R}+h)² − {R}² cos²ε)"), (286, f"      − {R} sin ε")]
eqs = "\n".join(f'<text x="404" y="{y}" font-size="{F}" fill="currentColor" xml:space="preserve">{s}</text>' for y, s in eq)
svg = f'''<svg viewBox="0 0 640 308" role="img" aria-label="Triangle between Earth's centre O, the station G and the satellite S. OG has length R_E, OS has length R_E plus h, GS is the slant range d. Arcs mark the Earth's surface through G and the orbit through S. The angle at G between the local vertical and the line to the satellite is 90 degrees plus the elevation epsilon. The law of cosines gives the slant range.">
<defs><marker id="c04b" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>
<path d="M90.9 218.4 A180 180 0 0 1 291.3 102.7" fill="none" stroke="currentColor" stroke-opacity=".5"/>
<path d="M10.6 147.4 A282.4 282.4 0 0 1 163.4 14.6" fill="none" stroke="currentColor" stroke-opacity=".5" stroke-dasharray="2 3"/>
<text x="62" y="248" font-size="{F}" fill="currentColor">Earth's surface</text>
<text x="8" y="176" font-size="{F}" fill="currentColor">orbit</text>
<circle cx="260" cy="280" r="4" fill="currentColor"/>
<line x1="260" y1="280" x2="260" y2="100" stroke="currentColor"/>
<line x1="260" y1="280" x2="88" y2="56" stroke="currentColor" stroke-opacity=".7"/>
<line x1="260" y1="100" x2="88" y2="56" class="fig-sig" stroke-width="2"/>
<rect x="80" y="50" width="16" height="12" class="fig-sig"/>
<circle cx="260" cy="100" r="5" class="fig-acc"/>
<line x1="150" y1="100" x2="356" y2="100" stroke="currentColor" stroke-dasharray="4 3" stroke-opacity=".7"/>
<line x1="260" y1="100" x2="260" y2="40" stroke="currentColor" stroke-dasharray="2 3" marker-end="url(#c04b)"/>
<path d="M215 100 A45 45 0 0 1 216.5 89" fill="none" stroke="currentColor"/>
<text x="268" y="296" font-size="{F}" fill="currentColor">O (Earth's centre)</text>
<text x="270" y="92" font-size="{F}" fill="currentColor">G (station)</text>
<text x="20" y="40" font-size="{F}" fill="currentColor">S (satellite)</text>
<text x="268" y="196" font-size="{F}" fill="currentColor">{R}</text>
<text x="120" y="212" font-size="{F}" fill="currentColor">{R} + h</text>
<text x="150" y="68" font-size="{F}" class="fig-sig" stroke="none">d</text>
<text x="192" y="97" font-size="{F}" fill="currentColor">ε</text>
<text x="270" y="120" font-size="{F}" fill="currentColor">local horizon</text>
<text x="268" y="46" font-size="{F}" fill="currentColor">up</text>
{eqs}
</svg>'''
open('tools/diagram_geometry/out/ch04_d04.svg', 'w').write(svg)
for y, s in eq: print(round(384 + W(s.replace('<tspan dy="4" font-size="14.4">','').replace('</tspan><tspan dy="-4">​</tspan>',''))), s[:20])
