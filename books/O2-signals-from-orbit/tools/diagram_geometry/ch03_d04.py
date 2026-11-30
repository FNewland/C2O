import sys; sys.path.insert(0, 'tools/diagram_geometry'); from meas import W
F = 15
fields = [(48, "fig-noise", ".3", ["flag", "7E"]), (106, "fig-acc", ".25", ["destination", "7 bytes"]), (84, "fig-acc", ".25", ["source", "7 bytes"]),
          (46, "fig-acc", ".45", ["ctl", "1"]), (52, "fig-acc", ".45", ["PID", "1"]), (130, "fig-sig", ".18", ["information", "0–256 bytes", "(telemetry)"]),
          (80, "fig-sig", ".4", ["FCS", "2 (CRC)"]), (48, "fig-noise", ".3", ["flag", "7E"])]
o = [f'<text x="8" y="18" font-size="{F}" fill="currentColor">on the air (HDLC, after bit stuffing is removed):</text>']
x = 8
for w, c, op, L in fields:
    assert max(W(a) for a in L) < w - 12, L
    o.append(f'<rect x="{x}" y="28" width="{w}" height="62" class="{c}" fill-opacity="{op}"/>')
    y0 = 59 - 9*(len(L)-1) + 5
    for i, a in enumerate(L): o.append(f'<text x="{x+w/2}" y="{y0+18*i}" font-size="{F}" fill="currentColor" text-anchor="middle">{a}</text>')
    x += w
print("row1 end", x)
o.append(f'<text x="8" y="120" font-size="{F}" fill="currentColor">on the cable to a computer (KISS):</text>')
y = 130
o.append(f'<rect x="8" y="{y}" width="44" height="44" class="fig-noise" fill-opacity=".3"/><text x="30" y="{y+27}" font-size="{F}" fill="currentColor" text-anchor="middle">C0</text>')
o.append(f'<rect x="52" y="{y}" width="44" height="44" fill="none" stroke="currentColor"/><text x="74" y="{y+27}" font-size="{F}" fill="currentColor" text-anchor="middle">00</text>')
o.append(f'<rect x="96" y="{y}" width="420" height="44" fill="none" stroke="currentColor" stroke-dasharray="3 2"/>')
o.append(f'<text x="306" y="{y+19}" font-size="{F}" fill="currentColor" text-anchor="middle">address · control · PID · information</text><text x="306" y="{y+37}" font-size="{F}" fill="currentColor" text-anchor="middle">(C0 and DB escaped)</text>')
o.append(f'<rect x="516" y="{y}" width="44" height="44" class="fig-noise" fill-opacity=".3"/><text x="538" y="{y+27}" font-size="{F}" fill="currentColor" text-anchor="middle">C0</text>')
svg = '<svg viewBox="0 0 640 182" role="img" aria-label="AX.25 frame layout: flag 1 byte, destination 7 bytes, source 7 bytes, control 1, PID 1, information up to 256 bytes, FCS 2 bytes, flag 1. Below it, the same frame wrapped in KISS: C0, 00, the frame bytes without flags or FCS, C0.">' + "\n".join(o) + '</svg>'
open('tools/diagram_geometry/out/ch03_d04.svg', 'w').write(svg)
