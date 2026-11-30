# generates svg/index_d01.svg (re-laid out for 319 pt print width)
rows = [("PART I · WAVES, SIGNALS AND THE LINK", "fig-sig", ".18", ["wave","modulation","stack","orbit","noise","link"]),
        ("PART II · THE GROUND STATION", "fig-noise", ".2", ["antenna","samples","choice"]),
        ("PART III · THE RECEIVER, STAGE BY STAGE", "fig-acc", ".18", ["detect","estimate","sync","identify","demodulate"]),
        ("PART IV · FROM BITS TO DATA", "fig-acc", ".4", ["descramble","decode","measure"])]
P = 112; X0 = 60; DX = 104; R = 18; FS = 15
o = ['<svg viewBox="0 0 640 452" role="img" aria-label="The signal\'s journey through the book in seventeen steps. Part I: 1 wave, 2 modulation, 3 stack, 4 orbit, 5 noise, 6 link. Part II: 7 antenna, 8 samples, 9 choice. Part III: 10 detect, 11 estimate, 12 sync, 13 identify, 14 demodulate. Part IV: 15 descramble, 16 decode, 17 measure.">',
     '<defs><marker id="ixarr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>']
n = 1
for k, (title, cls, op, labels) in enumerate(rows):
    yh = 24 + P*k; yc = yh + 38; yl = yc + R + 20; yr = yl + 13
    lines = []
    for i in range(len(labels) - 1):
        lines.append(f"M{X0+DX*i+R} {yc} H{X0+DX*(i+1)-R}")
    last = X0 + DX*(len(labels)-1)
    if k < 3:
        lines.append(f"M{last+R} {yc} H624 V{yr} H24 V{yc+P} H{X0-R}")
    o.append(f'<path d="{" ".join(lines)}" fill="none" stroke="currentColor" stroke-opacity=".55"/>')
    if k == 3:
        o.append(f'<line x1="{last+R}" y1="{yc}" x2="{last+R+46}" y2="{yc}" stroke="currentColor" marker-end="url(#ixarr)"/>')
        o.append(f'<text x="{last+R+52}" y="{yc+5}" font-size="{FS}" fill="currentColor">checked frames</text>')
    o.append(f'<text x="40" y="{yh}" font-size="{FS}" font-weight="700" letter-spacing="0.6" fill="currentColor">{title}</text>')
    for i, lab in enumerate(labels):
        x = X0 + DX*i
        o.append(f'<circle cx="{x}" cy="{yc}" r="{R}" class="{cls}" fill-opacity="{op}" stroke-width="1.5"/>')
        o.append(f'<text x="{x}" y="{yc+5.5}" font-size="{FS}" font-weight="700" fill="currentColor" text-anchor="middle">{n}</text>')
        o.append(f'<text x="{x}" y="{yl}" font-size="{FS}" fill="currentColor" text-anchor="middle">{lab}</text>')
        n += 1
o.append('</svg>')
open('tools/diagram_geometry/out/index_d01.svg', 'w').write("\n".join(o))
