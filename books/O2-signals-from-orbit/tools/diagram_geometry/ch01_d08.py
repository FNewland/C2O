import math
X0, K = 20, 233.0       # x = X0 + K*(log10 f - 8)
X = lambda f: X0 + K*(math.log10(f) - 8)
o = ['<svg viewBox="0 0 640 238" role="img" aria-label="A logarithmic frequency axis from 100 megahertz to 40 gigahertz showing the VHF, UHF and SHF ranges, the letter bands L, S, C, X, Ku, K and Ka, and markers for amateur-satellite allocations at 145.8 to 146 megahertz, 435 to 438 megahertz, 2.4 gigahertz and 10.45 gigahertz, plus the three recorded satellites.">']
YA = 136
o.append(f'<line x1="{X0}" y1="{YA}" x2="{X(40e9):.1f}" y2="{YA}" stroke="currentColor"/>')
for f, lab, major in [(1e8, "100 MHz", 1), (3e8, "300 MHz", 0), (1e9, "1 GHz", 1), (3e9, "3 GHz", 0), (1e10, "10 GHz", 1), (3e10, "30 GHz", 0)]:
    x = X(f); d = 4 if major else 2
    o.append(f'<line x1="{x:.1f}" y1="{YA-d}" x2="{x:.1f}" y2="{YA+d}" stroke="currentColor"/>')
    if f == 1e8: o.append(f'<text x="4" y="{YA+19}" font-size="15" fill="currentColor">{lab}</text>')
    else: o.append(f'<text x="{x:.1f}" y="{YA+19}" font-size="15" fill="currentColor" text-anchor="middle">{lab}</text>')
for f0, f1, lab in [(1e8, 3e8, "VHF"), (3e8, 3e9, "UHF 0.3–3 GHz"), (3e9, 3e10, "SHF 3–30 GHz")]:
    o.append(f'<rect x="{X(f0):.1f}" y="102" width="{X(f1)-X(f0):.1f}" height="24" class="fig-soft" stroke="currentColor" stroke-width=".6"/>')
    o.append(f'<text x="{(X(f0)+X(f1))/2:.1f}" y="119" font-size="15" fill="currentColor" text-anchor="middle">{lab}</text>')
YL = 166
for f0, f1, lab in [(1e9, 2e9, "L"), (2e9, 4e9, "S"), (4e9, 8e9, "C"), (8e9, 12e9, "X"), (12e9, 18e9, "Ku"), (18e9, 27e9, "K"), (27e9, 40e9, "Ka")]:
    o.append(f'<rect x="{X(f0):.1f}" y="{YL}" width="{X(f1)-X(f0):.1f}" height="21" fill="none" stroke="currentColor" stroke-width=".6"/>')
    o.append(f'<text x="{(X(f0)+X(f1))/2:.1f}" y="{YL+16}" font-size="15" fill="currentColor" text-anchor="middle">{lab}</text>')
o.append(f'<text x="{X(1e9)-6:.1f}" y="{YL+16}" font-size="15" fill="currentColor" text-anchor="end">IEEE letter bands →</text>')
for f0, f1, l1, l2 in [(145.8e6, 146e6, "145.8–146", "MHz"), (435e6, 438e6, "435–438", "MHz"), (2.40e9, 2.45e9, "2.40–2.45", "GHz"), (10.45e9, 10.5e9, "10.45–10.5", "GHz")]:
    xc = (X(f0)+X(f1))/2
    o.append(f'<rect x="{xc-1.5:.1f}" y="64" width="3" height="38" class="fig-acc"/>')
    o.append(f'<text x="{xc:.1f}" y="42" font-size="15" class="fig-acc" stroke="none" text-anchor="middle">{l1}</text>')
    o.append(f'<text x="{xc:.1f}" y="59" font-size="15" class="fig-acc" stroke="none" text-anchor="middle">{l2}</text>')
o.append('<text x="4" y="17" font-size="15" class="fig-acc" stroke="none">teal bars: amateur-satellite allocations</text>')
xf, xt, xc = X(145.935e6), X(401.025e6), X(437.25e6)
o.append(f'<g class="fig-sig" stroke="none"><circle cx="{xf:.1f}" cy="204" r="4"/><circle cx="{xt:.1f}" cy="204" r="4"/><circle cx="{xc:.1f}" cy="222" r="4"/></g>')
o.append(f'<text x="{xf:.1f}" y="227" font-size="15" fill="currentColor" text-anchor="middle">FUNcube-1</text>')
o.append(f'<text x="{xt+9:.1f}" y="209" font-size="15" fill="currentColor">T-MicroSat-2 (401.025 MHz)</text>')
o.append(f'<text x="{xc+9:.1f}" y="227" font-size="15" fill="currentColor">CANVAS (437.25 MHz)</text>')
o.append('<text x="626" y="209" font-size="15" fill="currentColor" text-anchor="end">S: TT&amp;C ≈ 2.2 GHz</text>')
o.append('<text x="626" y="227" font-size="15" fill="currentColor" text-anchor="end">X: data ≈ 8.2 GHz</text>')
o.append('</svg>')
open('tools/diagram_geometry/out/ch01_d08.svg', 'w').write("\n".join(o))
