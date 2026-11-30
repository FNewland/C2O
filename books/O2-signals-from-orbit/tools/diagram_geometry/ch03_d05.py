# ch03_d05 re-laid out for 319 pt. Rev 3 change ported: monospace text uses DejaVu Sans Mono (the HTML source said
# JetBrains Mono, which the PDF pipeline rendered as DejaVu Sans Mono in rev 3). Row "channel bits" renamed "bit stream":
# the bits shown are before the convolutional code (they start with the ASM), so they are not yet channel bits.
import sys; sys.path.insert(0, 'tools/diagram_geometry'); from meas import W
F = 15; MONO = 'font-family="DejaVu Sans Mono"'
o = []; AX = 300
def T(x, y, s, anchor="start", size=F, extra=""):
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="currentColor"{a} {extra}>{s}</text>'
def label(y, name, ch):
    o.append(T(8, y, name, extra='font-weight="700"')); o.append(T(8, y + 17, ch))
def rect(x, y, w, h, cls=None, op=None, dash=False, rx=0):
    st = 'fill="none" stroke="currentColor" stroke-dasharray="3 2"' if dash else f'class="{cls}" fill-opacity="{op}"'
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" {st}/>')
arrows = []
# 1 sensor
y = 10; label(y + 18, "sensor", "(Ch 5 noise)")
rect(130, y, 110, 44, "fig-sig", ".15", rx=6); o.append(T(185, y + 19, "battery", "middle")); o.append(T(185, y + 37, "7.42 V", "middle"))
o.append(f'<line x1="240" y1="{y+22}" x2="282" y2="{y+22}" stroke="currentColor" marker-end="url(#c03arr)"/>')
for i, s in enumerate(["12-bit ADC, 0–10 V: round(7.42/10 × 4095)", "= 3038 = 0x0BDE, a 16-bit big-endian word"]):
    o.append(T(292, y + 17 + 18*i, s)); assert 292 + W(s) < 636, s
yb = y + 44
# 2 application
y = 82; arrows.append((yb + 2, y - 2)); label(y + 13, "application", "")
rect(266, y, 68, 30, "fig-sig", ".35"); o.append(T(300, y + 20, "0B DE", "middle", extra=MONO))
rect(334, y, 170, 30, "fig-sig", ".12"); o.append(T(419, y + 20, "other readings …", "middle", extra=MONO))
o.append(T(514, y + 13, "housekeeping")); o.append(T(514, y + 30, "record")); yb = y + 30
# 3 packet
y = 130; arrows.append((yb + 2, y - 2)); label(y + 15, "Space Packet", "(Ch 16)")
rect(146, y, 154, 42, "fig-acc", ".35"); o.append(T(223, y + 17, "header 6 B", "middle")); o.append(T(223, y + 35, "APID, seq, length", "middle"))
rect(300, y, 204, 42, "fig-sig", ".2"); o.append(T(402, y + 17, "packet data field", "middle")); o.append(T(402, y + 35, "(the record)", "middle")); yb = y + 42
# 4 frame
y = 190; arrows.append((yb + 2, y - 2)); label(y + 15, "TM frame", "(Ch 16)")
rect(130, y, 144, 42, "fig-acc", ".5"); o.append(T(202, y + 17, "header 6 B", "middle")); o.append(T(202, y + 35, "SCID, VC, counts", "middle"))
rect(274, y, 254, 42, dash=True); o.append(T(401, y + 17, "data field 217 B: this", "middle")); o.append(T(401, y + 35, "packet and others, end to end", "middle"))
o.append(T(536, y + 26, "223 bytes")); yb = y + 42
# 5 sync + coding
y = 250; arrows.append((yb + 2, y - 2)); label(y + 15, "sync + coding", "(Ch 15, 16)")
rect(130, y, 92, 42, "fig-noise", ".4"); o.append(T(176, y + 17, "ASM", "middle")); o.append(T(176, y + 35, "1ACFFC1D", "middle", size=14.4, extra=MONO))
rect(222, y, 246, 42, dash=True); o.append(T(345, y + 26, "frame (223 B)", "middle"))
rect(468, y, 96, 42, "fig-noise", ".4"); o.append(T(516, y + 17, "RS parity", "middle")); o.append(T(516, y + 35, "32 B", "middle"))
o.append(T(572, y + 26, "259 B")); yb = y + 42
o.append(T(312, yb + 20, "frame and parity are randomised after")); o.append(T(312, yb + 38, "RS encoding; the ASM is not"))
# 6 bit stream
y = 336; arrows.append((yb + 2, y - 2)); label(y + 13, "bit stream", "(Ch 15)")
bits = "0 0 0 1 1 0 1 0 1 1 0 0 1 1 1 1 1 1 1 1 1 1 0 0 …"
rect(130, y, 482, 28, "fig-noise", ".15"); o.append(T(371, y + 19, bits, "middle", extra=MONO)); assert W(bits, mono=True) < 470
yb = y + 28
o.append(T(312, yb + 20, "first 24 bits: the ASM. A rate-½ code")); o.append(T(312, yb + 38, "turns 2072 bits into 4144 channel bits"))
# 7 symbols
y = 424; arrows.append((yb + 2, y - 4)); label(y + 13, "symbols", "(Ch 9, 14)")
o.append(f'<path d="M130 {y} h20 v28 h20 v-28 h40 v28 h20 v-28 h20 v28 h40 v-28 h60 v28 h20 v-28 h40 v28 h20 v-28 h60 v28 h20 v-28 h40 v28" fill="none" class="fig-acc" stroke-width="1.6"/>')
o.append(T(568, y + 6, "+1")); o.append(T(568, y + 31, "−1")); yb = y + 28
# 8 waveform
y = 494; arrows.append((yb + 4, y - 22)); label(y + 4, "waveform", "(Ch 2, 8–12)")
# symbol pattern of row 7: +1 = short period (higher f), -1 = longer period
segs = [1, -1, 1, 1, -1, 1, -1, -1, 1, 1, 1, -1, 1, 1, -1, 1, 1, 1, -1, 1, 1]   # = the symbol row above
pts = []; x = 130.0; up = True; d = f"M130 {y}"
for s in segs:
    per = 20/3 if s > 0 else 10
    n = int(round(20/per*2)); hw = 20/n
    for k in range(n):
        d += f" Q {x + hw/2:.2f} {y - 18 if up else y + 18} {x + hw:.2f} {y}"; x += hw; up = not up
o.append(f'<path class="fig-sig" fill="none" stroke-width="1.6" d="{d}"/>')
o.append(T(130, y + 44, "GMSK at RF: frequency high for +1, low for −1, phase continuous"))
H = y + 52
arr = "".join(f'<line x1="{AX}" y1="{a}" x2="{AX}" y2="{b}"/>' for a, b in arrows)
svg = f'''<svg viewBox="0 0 640 {H}" role="img" aria-label="A battery voltage of 7.42 volts is digitised to the 12-bit count 3038, hexadecimal 0BDE. It is placed in a Space Packet with a 6-byte header. Packets fill the data field of a 223-byte TM transfer frame with a 6-byte header. 32 Reed-Solomon parity bytes are added, the frame and parity are randomised, a 4-byte attached sync marker is put in front, and the bits are convolutionally encoded at rate one half, giving channel symbols. The symbols become plus and minus levels, which are shaped and modulated into a GMSK waveform.">
<defs><marker id="c03arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>
''' + "\n".join(o) + f'\n<g stroke="currentColor" marker-end="url(#c03arr)">{arr}</g>\n</svg>'
open('tools/diagram_geometry/out/ch03_d05.svg', 'w').write(svg); print("H", H, H/640)
