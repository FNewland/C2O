import math
X0, L, A, Y = 40, 180, 78, 140
def path(f, z1, n=400):
    pts = [f(X0 + (z1 - X0) * i / n) for i in range(n + 1)]
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
z1 = X0 + 2.25 * L
E = path(lambda z: (z, Y - A * math.sin(2 * math.pi * (z - X0) / L)), z1)
H = path(lambda z: (z + 20 * math.sin(2 * math.pi * (z - X0) / L), Y + 40 * math.sin(2 * math.pi * (z - X0) / L)), z1)
c1, c2 = X0 + L / 4, X0 + 5 * L / 4
guides = "".join(f'<line x1="{x}" y1="{Y}" x2="{x}" y2="{Y - A if k % 2 == 0 else Y + A}"/>' for k, x in enumerate([X0 + L / 4 + j * L / 2 for j in range(4)]))
svg = f'''<svg viewBox="0 0 640 266" role="img" aria-label="A wave travelling to the right. The electric field oscillates vertically, the magnetic field horizontally in perspective, and one wavelength is marked between two crests.">
<defs><marker id="c01arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>
<line x1="24" y1="{Y}" x2="606" y2="{Y}" stroke="currentColor" stroke-width="1.2" marker-end="url(#c01arr)"/>
<text x="612" y="{Y + 5}" font-size="15" fill="currentColor">z</text>
<path class="fig-sig" fill="none" stroke-width="2.2" d="{E}"/>
<path class="fig-acc" fill="none" stroke-width="2" d="{H}"/>
<g stroke="currentColor" stroke-width="0.6" opacity=".5">{guides}</g>
<text x="462" y="76" font-size="15" class="fig-sig" stroke="none">E (electric field)</text>
<text x="486" y="194" font-size="15" class="fig-acc" stroke="none">H (magnetic field,</text>
<text x="486" y="212" font-size="15" class="fig-acc" stroke="none">in perspective)</text>
<line x1="{c1}" y1="36" x2="{c2}" y2="36" stroke="currentColor" marker-end="url(#c01arr)" marker-start="url(#c01arr)"/>
<text x="{(c1 + c2) / 2}" y="26" font-size="15" fill="currentColor" text-anchor="middle">one wavelength λ</text>
<text x="632" y="256" font-size="15" fill="currentColor" text-anchor="end">direction of travel along z, at speed c</text>
</svg>'''
open('tools/diagram_geometry/out/ch01_d01.svg', 'w').write(svg)
