import sys; sys.path.insert(0, 'tools/diagram_geometry'); from meas import W, wrap
F = 15; TX = 196; TW = 636 - TX
items = [("Telemetry", " (down): status and payload data; CCSDS TM or AX.25."),
         ("Telecommand", " (up): instructions; CCSDS TC; restricted."),
         ("Tracking", ": range and Doppler, for orbit determination."),
         (None, "A receive-only station (this book, SatNOGS) takes part only in the telemetry downlink.")]
o = []; y = 26
for b, rest in items:
    if b:
        full = b + rest; L = wrap(full, TW - 34)
        first = L[0]; assert first.startswith(b)
        o.append(f'<text x="{TX}" y="{y}" font-size="{F}" fill="currentColor"><tspan font-weight="700">{b}</tspan>{first[len(b):]}</text>')
        for l in L[1:]: y += 18; o.append(f'<text x="{TX}" y="{y}" font-size="{F}" fill="currentColor">{l}</text>')
    else:
        y += 8
        for l in wrap(rest, TW): o.append(f'<text x="{TX}" y="{y}" font-size="{F}" fill="currentColor">{l}</text>'); y += 18
        y -= 18
    y += 26
H = y - 6
svg = f'''<svg viewBox="0 0 640 {max(H, 170)}" role="img" aria-label="A spacecraft and a ground station linked by two arrows: telemetry down and telecommand up; tracking measures range and Doppler. Receive-only stations such as SatNOGS take part only in the telemetry downlink.">
<defs><marker id="c03arr3" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>
<rect x="20" y="14" width="140" height="42" rx="6" class="fig-sig" fill-opacity=".15"/>
<text x="90" y="40" font-size="{F}" fill="currentColor" text-anchor="middle">spacecraft</text>
<rect x="20" y="118" width="140" height="42" rx="6" class="fig-acc" fill-opacity=".15"/>
<text x="90" y="144" font-size="{F}" fill="currentColor" text-anchor="middle">ground station</text>
<line x1="72" y1="58" x2="72" y2="114" stroke="currentColor" marker-end="url(#c03arr3)"/>
<line x1="108" y1="116" x2="108" y2="60" stroke="currentColor" marker-end="url(#c03arr3)"/>
<text x="66" y="92" font-size="{F}" fill="currentColor" text-anchor="end">TM</text>
<text x="114" y="92" font-size="{F}" fill="currentColor">TC</text>
''' + "\n".join(o) + "</svg>"
open('tools/diagram_geometry/out/ch03_d07.svg', 'w').write(svg); print(H)
