import sys; sys.path.insert(0, 'tools/diagram_geometry'); from meas import W
F = 15
cols = [(8, 112), (136, 250), (402, 230)]
rowsH = [52, 52, 70, 70]; Y0 = 32; G = 4
ys = []; y = Y0
for h in rowsH: ys.append(y); y += h + G
styles = ['fill="none" stroke="currentColor"', 'class="fig-acc" fill-opacity=".18"', 'class="fig-acc" fill-opacity=".32"', 'class="fig-sig" fill-opacity=".15"']
ccsds = [["Space Packet (133.0-B)", "APID, sequence count; IP, BP"], ["TM / TC / AOS frames", "(132.0-B, 232.0-B, 732.0-B)"],
         ["sync and channel coding", "ASM, randomiser, FEC", "(131.0-B)"], ["RF and modulation", "PCM/PM, BPSK, OQPSK, GMSK", "(401.0-B)"]]
ama = [["mission telemetry", "in the information field"], ["AX.25 frame", "address, control, PID, FCS"],
       ["HDLC flags, bit stuffing,", "NRZI, G3RUH scrambler"], ["AFSK 1200 on FM,", "or 9600 Bd FSK/GMSK"]]
o = []
for (x, w), t in zip(cols, ["OSI", "CCSDS (agencies)", "amateur (AX.25)"]):
    o.append(f'<text x="{x+w/2}" y="20" font-size="{F}" font-weight="700" fill="currentColor" text-anchor="middle">{t}</text>')
def cell(x, w, y, h, lines, st):
    s = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" {st}/>']
    y0 = y + h/2 - 9*(len(lines)-1) + 5
    for i, l in enumerate(lines):
        assert W(l) < w - 10, (l, W(l), w)
        s.append(f'<text x="{x+w/2}" y="{y0+18*i}" font-size="{F}" fill="currentColor" text-anchor="middle">{l}</text>')
    return s
x, w = cols[0]
o += cell(x, w, ys[0], rowsH[0], ["3+ network", "and up"], styles[0])
o += cell(x, w, ys[1], rowsH[1] + G + rowsH[2], ["2 data link"], styles[1])
o += cell(x, w, ys[3], rowsH[3], ["1 physical"], styles[3])
for (x, w), data in zip(cols[1:], [ccsds, ama]):
    for k in range(4): o += cell(x, w, ys[k], rowsH[k], data[k], styles[k])
yb1 = ys[1] - G/2; yb3 = ys[3] - G/2
o.append('<g stroke="currentColor" stroke-dasharray="3 3" stroke-width=".7">' + "".join(
    f'<line x1="{a}" y1="{yy}" x2="{b}" y2="{yy}"/>' for yy in (yb1, yb3) for a, b in [(cols[0][0]+cols[0][1], cols[1][0]), (cols[1][0]+cols[1][1], cols[2][0])]) + '</g>')
H = y + 26
o.append(f'<text x="632" y="{y+19}" font-size="{F}" fill="currentColor" text-anchor="end">KISS: how frames cross the radio–computer cable</text>')
svg = f'<svg viewBox="0 0 640 {H}" role="img" aria-label="Three stacks side by side. OSI layers 1 to 3 and above; the CCSDS stack with physical, synchronisation and channel coding, TM/TC/AOS data link, and Space Packet; and the amateur stack with physical FSK or AFSK, G3RUH scrambler and NRZI, HDLC flags and bit stuffing, AX.25 frames, and KISS between radio and computer.">' + "\n".join(o) + '</svg>'
open('tools/diagram_geometry/out/ch03_d03.svg', 'w').write(svg); print("H", H)
