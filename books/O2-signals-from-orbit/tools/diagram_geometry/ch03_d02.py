import sys; sys.path.insert(0, 'tools/diagram_geometry'); from meas import W
F = 15; X = (18, 146, 372)
rows = [("7 application", ["what the data mean"], ["housekeeping telemetry, images"], None),
        ("6 presentation", ["encoding of values"], ["scaling, units, byte order"], None),
        ("5 session", ["dialogues"], ["(rarely used in space)"], None),
        ("4 transport", ["end-to-end delivery"], ["file transfer (CFDP); TCP/UDP if IP"], None),
        ("3 network", ["routing, addressing", "of packets"], ["Space Packet APID; IP, BP"], None),
        ("2 data link", ["frames: delimit,", "address, check"], ["CCSDS TM/TC/AOS frames; AX.25"], ("fig-acc", ".22")),
        ("1 physical", ["bits to waveform and back"], ["GMSK, BPSK; antennas; the link"], ("fig-sig", ".15"))]
o = []; y = 30
o.append(f'<g font-size="{F}" fill="currentColor" font-weight="700"><text x="{X[0]}" y="20">layer</text><text x="{X[1]}" y="20">job</text><text x="{X[2]}" y="20">on a satellite downlink</text></g>')
for lay, job, ex, fill in rows:
    n = max(len(job), len(ex)); h = 18*n + 16
    st = f'class="{fill[0]}" fill-opacity="{fill[1]}"' if fill else 'fill="none" stroke="currentColor" stroke-width=".7"'
    o.append(f'<rect x="8" y="{y}" width="624" height="{h}" rx="3" {st}/>')
    yt = y + 8 + 14
    o.append(f'<text x="{X[0]}" y="{yt}" font-size="{F}" fill="currentColor">{lay}</text>')
    for i, l in enumerate(job): o.append(f'<text x="{X[1]}" y="{yt+18*i}" font-size="{F}" fill="currentColor">{l}</text>'); assert X[1] + W(l) < X[2] - 8, l
    for i, l in enumerate(ex): o.append(f'<text x="{X[2]}" y="{yt+18*i}" font-size="{F}" fill="currentColor">{l}</text>'); assert X[2] + W(l) < 628, l
    y += h + 3
o.append(f'<text x="320" y="{y+18}" font-size="{F}" fill="currentColor" text-anchor="middle">this book lives mostly in layers 1 and 2 (shaded)</text>')
o.append(f'<text x="320" y="{y+36}" font-size="{F}" fill="currentColor" text-anchor="middle">and the boundary between them</text>')
H = y + 44
svg = f'<svg viewBox="0 0 640 {H}" role="img" aria-label="The seven OSI layers from application at the top to physical at the bottom, each with a short description and an example from a satellite downlink. The lower two layers are highlighted as the subject of this book.">' + "\n".join(o) + '</svg>'
open('tools/diagram_geometry/out/ch03_d02.svg', 'w').write(svg); print("H", H)
