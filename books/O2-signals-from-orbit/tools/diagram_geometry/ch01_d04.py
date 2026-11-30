c = 299792458
X0, S = 112, 480   # 1 m = 480 units
rows = [("145.9 MHz", 145.9e6, "λ/2 = 1.03 m"), ("437.25 MHz", 437.25e6, "λ/2 = 34 cm"), ("2.2 GHz", 2.2e9, "λ/2 = 6.8 cm"), ("8.2 GHz", 8.2e9, "λ/2 = 1.8 cm")]
o = ['<svg viewBox="0 0 640 240" role="img" aria-label="Half-wavelength bars drawn to the same scale: 1.03 metres at 145.9 megahertz, 0.34 metres at 437 megahertz, 6.8 centimetres at 2.2 gigahertz and 1.8 centimetres at 8.2 gigahertz.">']
for i, (lab, f, txt) in enumerate(rows):
    y = 22 + 48*i; w = S*c/f/2
    o.append(f'<text x="8" y="{y+13}" font-size="15" fill="currentColor">{lab}</text>')
    o.append(f'<rect x="{X0}" y="{y}" width="{w:.1f}" height="16" rx="{3 if w > 20 else 2}" class="fig-sig" fill-opacity=".8"/>')
    if i == 0:
        o.append(f'<text x="{X0+w:.1f}" y="{y+36}" font-size="15" fill="currentColor" text-anchor="end">{txt}</text>')
    else:
        o.append(f'<text x="{X0+w+10:.1f}" y="{y+13}" font-size="15" fill="currentColor">{txt}</text>')
ya = 226
o.append(f'<line x1="{X0}" y1="{ya}" x2="{X0+S+10}" y2="{ya}" stroke="currentColor"/>')
for v, lab, anc in [(0, None, None), (0.5, "0.5 m", "middle"), (1, "1 m", "middle")]:
    x = X0 + S*v
    o.append(f'<line x1="{x}" y1="{ya-4}" x2="{x}" y2="{ya+4}" stroke="currentColor"/>')
    if lab: o.append(f'<text x="{x}" y="{ya-8}" font-size="15" fill="currentColor" text-anchor="{anc}">{lab}</text>')
o.append('</svg>')
open('tools/diagram_geometry/out/ch01_d04.svg', 'w').write("\n".join(o))
