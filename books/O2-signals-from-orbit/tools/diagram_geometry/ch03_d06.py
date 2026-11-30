import sys; sys.path.insert(0, 'tools/diagram_geometry'); from meas import W, wrap
F = 15
LX, LW = 8, 102; SX, SW = 118, 378; AX = 508; CX = 520
steps = [("packets, telemetry values, meaning", ["Ch 16 (light),", "labs"], 0),
         ("find the sync word or flags; decode FEC; check the CRC; read the frame header", ["Ch 16"], 1),
         ("descramble, undo NRZI or differential coding, resolve the phase ambiguity", ["Ch 15"], 1),
         ("matched filter, decide bits (hard or soft)", ["Ch 14"], 2),
         ("which modulation is this?", ["Ch 13"], 2),
         ("symbol rate, symbol timing, carrier phase", ["Ch 12"], 2),
         ("carrier frequency and Doppler", ["Ch 11", "(Ch 4 predicts)"], 2),
         ("is anything there? detection", ["Ch 10"], 2),
         ("antenna, LNA, SDR: sampling, I/Q, FFT", ["Ch 7, 8"], 2),
         ("the wave, the orbit, the noise, the link", ["Ch 1, 4, 5, 6"], 2)]
sty = ['fill="none" stroke="currentColor"', 'class="fig-acc" fill-opacity=".18"', 'class="fig-sig" fill-opacity=".14"']
o = [f'<g font-size="{F}" fill="currentColor" font-weight="700" text-anchor="middle"><text x="{LX+LW/2}" y="18">layer</text><text x="{SX+SW/2}" y="18">receive step</text><text x="{CX+56}" y="18">chapter</text></g>']
y = 28; G = 5; band = {0: [], 1: [], 2: []}
for txt, ch, lay in steps:
    L = wrap(txt, SW - 24); n = max(len(L), len(ch)); h = 18*n + 14
    o.append(f'<rect x="{SX}" y="{y}" width="{SW}" height="{h}" rx="4" {sty[lay]}/>')
    yL = y + h/2 - 9*(len(L)-1) + 5; yC = y + h/2 - 9*(len(ch)-1) + 5
    for i, l in enumerate(L): o.append(f'<text x="{SX+12}" y="{yL+18*i}" font-size="{F}" fill="currentColor">{l}</text>')
    for i, l in enumerate(ch): o.append(f'<text x="{CX}" y="{yC+18*i}" font-size="{F}" fill="currentColor">{l}</text>'); assert CX + W(l) < 636, l
    band[lay].append((y, y + h)); y += h + G
ybot = y - G
labels = {0: ["network,", "app"], 1: ["data link", "and sync +", "coding", "sublayer"], 2: ["physical"]}
for lay in (0, 1, 2):
    a, b = band[lay][0][0], band[lay][-1][1]
    o.append(f'<rect x="{LX}" y="{a}" width="{LW}" height="{b-a}" rx="4" {sty[lay]}/>')
    L = labels[lay]; y0 = (a + b)/2 - 9*(len(L) - 1) + 5
    for i, l in enumerate(L): o.append(f'<text x="{LX+LW/2}" y="{y0+18*i}" font-size="{F}" fill="currentColor" text-anchor="middle">{l}</text>'); assert W(l) < LW - 10
o.append(f'<line x1="{AX}" y1="{ybot}" x2="{AX}" y2="30" stroke="currentColor" stroke-width="1.4" marker-end="url(#c03arr2)"/>')
foot = ["across the whole stack: Ch 2 and 9 (which modulation and why),", "Ch 17 (measuring the chain). Each step needs the one below it."]
for i, l in enumerate(foot): o.append(f'<text x="320" y="{ybot+22+18*i}" font-size="{F}" fill="currentColor" text-anchor="middle">{l}</text>')
H = ybot + 22 + 18*1 + 8
svg = f'''<svg viewBox="0 0 640 {H}" role="img" aria-label="The receive chain as a stack read from the bottom up, with the chapter that covers each step: the wave and link, chapters 1, 4, 5 and 6; antenna to samples, chapters 7 and 8; detection, chapter 10; carrier and Doppler, chapter 11; symbol rate, timing and phase, chapter 12; modulation identification, chapter 13; demodulation and bits, chapter 14; scrambling and line codes, chapter 15; sync word, decoding, frames and CRC, chapter 16; packets and telemetry at the top. Chapter 17 measures the whole chain, chapter 9 chooses the modulation and chapter 3 is this map.">
<defs><marker id="c03arr2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>
''' + "\n".join(o) + "</svg>"
open('tools/diagram_geometry/out/ch03_d06.svg', 'w').write(svg); print("H", H, H/640)
