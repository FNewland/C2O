"""Figure 16.3: CRC by long division over GF(2), the book's own worked example.
Writes svgsrc/ch16_d02.svg (run from the book root), then: python3 tools/svg2pdf.py svgsrc/ch16_d02.svg svg/ch16_d02.pdf"""
import sys
MSG = sys.argv[1] if len(sys.argv) > 1 else "10111001010011"
G = "1011"; r = len(G) - 1
X0, DX, Y0, DY = 100.0, 12.4, 26.0, 15.2

def steps(msg):
    w = [int(c) for c in msg + "0" * r]
    out = []
    for i in range(len(msg)):
        if w[i]:
            for j, g in enumerate(G):
                w[i + j] ^= int(g)
            out.append((i, w[:]))
    return out, "".join(map(str, w[-r:]))

st, rem = steps(MSG)
n = len(MSG) + r
o = []
x = lambda k: X0 + DX * k
y = Y0
o += [f'<text x="{x(k):.1f}" y="{y:.1f}" fill="currentColor">{c}</text>' for k, c in enumerate(MSG + "0" * r)]
for i, w in st:
    y += DY
    o += [f'<text x="{x(i + j):.1f}" y="{y:.1f}" class="fig-sig" style="stroke:none">{g}</text>' for j, g in enumerate(G)]
    o.append(f'<line x1="{x(i) - 5:.1f}" y1="{y + 3.5:.1f}" x2="{x(i + r) + 5:.1f}" y2="{y + 3.5:.1f}" stroke="currentColor" stroke-opacity=".5"/>')
    y += DY
    last = (i, w) == st[-1]
    lead = next((k for k in range(n) if w[k]), n)
    for k in range(n):
        if (not last and k < lead) or (last and k < n - r):
            o.append(f'<text x="{x(k):.1f}" y="{y:.1f}" fill="currentColor" fill-opacity=".3">{w[k]}</text>')
        elif last:
            o.append(f'<text x="{x(k):.1f}" y="{y:.1f}" class="fig-acc" style="stroke:none" font-weight="700">{w[k]}</text>')
        else:
            o.append(f'<text x="{x(k):.1f}" y="{y:.1f}" fill="currentColor">{w[k]}</text>')
H = y + 10
# check: the codeword divides exactly
w = [int(c) for c in MSG + rem]
for i in range(len(MSG)):
    if w[i]:
        for j, g in enumerate(G): w[i + j] ^= int(g)
assert w[-r:] == [0] * r
side = ["Rule: wherever the", "leading bit is 1, XOR", "the generator under", "it. Repeat until only",
        f"r = {r} bits remain.", None, f"The remainder {rem} is", "the CRC. Send", MSG, f"followed by {rem}.", None,
        f"Dividing the {len(MSG) + r} bits", "sent by 1011 leaves", "000: the receiver’s", "check passes."]
t, yy = [], 56
for s in side:
    if s is None: yy += 18; continue
    t.append(f'<text x="318" y="{yy}">{s}</text>'); yy += 15
svg = (f'<svg viewBox="0 0 440 {H:.0f}" role="img" aria-label="Long division of {MSG} followed by three zeros by 1011 using XOR; the remainder is {rem}">\n'
       '<g font-size="11" text-anchor="middle">\n' + "\n".join(o) + "\n</g>\n"
       f'<g font-size="11" fill="currentColor"><text x="2.0" y="26" text-anchor="start">message · x<tspan dy="-4.6" font-size="9.9">3</tspan></text>'
       f'<text x="2" y="41.2" class="fig-sig" style="stroke:none">⊕ G = 1011</text><text x="2" y="{y:.1f}">remainder R</text>\n'
       + "\n".join(t) + "\n</g></svg>\n")
open("svgsrc/ch16_d02.svg", "w").write(svg)
print(MSG, "steps", len(st), "remainder", rem, "height", round(H))
