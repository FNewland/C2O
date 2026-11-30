"""Full paperback cover (back + spine + front) for Signals from Orbit, concept A (waterfall).
    python3 cover/make_wrap.py PAGES [white|cream]
Trim 6.14 x 9.21 in, 0.125 in bleed all round. Spine width from KDP's paper factors
(white 0.002252 in/page, cream 0.0025 in/page). The waterfall runs continuously across the whole wrap.
The barcode area (2 x 1.2 in, lower right of the back cover) is left clear."""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, "cover")
import make_covers as mc   # reuses the Doppler model, fonts and palette of the front-cover concept

pages = int(sys.argv[1]); paper = sys.argv[2] if len(sys.argv) > 2 else "white"
DPI = 300; T_W, T_H, BL = 6.14, 9.21, 0.125
spine = pages * (0.0025 if paper == "cream" else 0.002252)
W = int(round((2 * T_W + spine + 2 * BL) * DPI)); H = int(round((T_H + 2 * BL) * DPI))
x_spine0 = int(round((BL + T_W) * DPI)); x_spine1 = int(round((BL + T_W + spine) * DPI))
rng = np.random.default_rng(7)

# continuous waterfall across the wrap: the pass occupies the front cover's right half
nt, nf = 1400, int(1400 * W / H * 0.66)
t = np.linspace(-420, 420, nt)
f = np.linspace(-44e3 - (W - (W - x_spine1)) / (W - x_spine1) * 60e3, 16e3, nf)
P = rng.exponential(1.0, (nt, nf))
fd = mc.leo_doppler(t); elev = np.exp(-(t / 260) ** 2); snr = 1.5 + 22 * elev
P += snr[:, None] * np.exp(-0.5 * ((f[None, :] - fd[:, None]) / 380) ** 2)
P += 0.6 * snr[:, None] * np.exp(-0.5 * ((f[None, :] - fd[:, None] - 4.8e3) / 1400) ** 2) * (rng.random((nt, 1)) > 0.55)
P += 3.0 * np.exp(-0.5 * ((f[None, :] - 12.5e3) / 120) ** 2)
img = 10 * np.log10(P)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI); ax = fig.add_axes([0, 0, 1, 1]); ax.set_axis_off()
ax.imshow(img, aspect="auto", cmap="magma", vmin=-2, vmax=15, interpolation="bilinear")
fig.canvas.draw(); arr = np.asarray(fig.canvas.buffer_rgba())[..., :3]; plt.close(fig)
out = Image.fromarray(arr).resize((W, H), Image.LANCZOS)
# darken the top of the front, the whole back (for text), and the spine
g = np.zeros((H, W)); yy = np.arange(H)[:, None]
g = np.maximum(g, np.clip(235 * (1 - yy / (H / 3)), 0, 235))
g = np.maximum(g, np.clip(170 * (yy - 0.8 * H) / (0.2 * H), 0, 170))
g[:, :x_spine0] = np.maximum(g[:, :x_spine0], 150)
g[:, x_spine0:x_spine1] = np.maximum(g[:, x_spine0:x_spine1], 120)
out = Image.composite(Image.new("RGB", (W, H), (5, 6, 15)), out, Image.fromarray(g.astype(np.uint8)))
d = ImageDraw.Draw(out)

# front cover text (same layout as the front-cover concept)
xf = x_spine1 + int(0.45 * DPI)
ft = mc.font(205, "Bold"); y = int(0.13 * H)
d.multiline_text((xf, y), mc.TITLE, font=ft, fill="white", spacing=10)
bb = d.multiline_textbbox((xf, y), mc.TITLE, font=ft, spacing=10)
d.multiline_text((xf, bb[3] + 60), "A beginner's textbook on\nRF signal processing for\nsatellite ground stations",
                 font=mc.font(74, "Regular"), fill=(225, 230, 240), spacing=14)
fa = mc.font(92, "Regular"); aw = d.textlength(mc.AUTHOR, font=fa)
d.text((W - int((BL + 0.45) * DPI) - aw, int(0.86 * H)), mc.AUTHOR, font=fa, fill="white")

# spine: title and author, reading top to bottom (North American convention)
sp_w = x_spine1 - x_spine0
if spine >= 0.5:
    lab = Image.new("RGBA", (H - int(1.2 * DPI), sp_w), (0, 0, 0, 0)); ds = ImageDraw.Draw(lab)
    L = lab.width - int(0.7 * DPI)
    sz = int(sp_w * 0.34)
    while True:
        fs = mc.font(sz, "Bold"); fsa = mc.font(int(sz * 0.72), "Regular")
        if ds.textlength("SIGNALS FROM ORBIT", font=fs) + ds.textlength("NEWLAND", font=fsa) + 0.6 * DPI <= L: break
        sz -= 4
    ds.text((int(0.35 * DPI), sp_w // 2), "SIGNALS FROM ORBIT", font=fs, fill="white", anchor="lm")
    ds.text((lab.width - int(0.35 * DPI), sp_w // 2), "NEWLAND", font=fsa, fill=(225, 230, 240), anchor="rm")
    lab = lab.rotate(-90, expand=True)
    out.paste(lab, (x_spine0, int(0.6 * DPI)), lab)

# back cover: blurb (from the book's own opening) and contents line
xb = int((BL + 0.6) * DPI); yb = int((BL + 0.9) * DPI); wrap_w = int((T_W - 1.2) * DPI)
blurb = ("A small satellite a few hundred kilometres up sends a burst of radio with about a watt of power. "
         "By the time it reaches the ground it is weaker than the noise around it, shifted in frequency, "
         "and gone again in ten minutes. This book follows that signal from the transmitter to the decoded "
         "frame, and shows you how to receive it yourself.\n\n"
         "Written for motivated beginners, it starts from electromagnetic waves and builds, one stage at a "
         "time, to a working receiver: orbits and Doppler, noise and the link budget, antennas and the ground "
         "station, sampling and I/Q, detection, estimation, timing, demodulation, scrambling and error control, "
         "and how to tell whether a receiver really works. Every chapter is built on real recordings of real "
         "satellites, with seventeen hands-on labs.")
fb = ImageFont.truetype("cover/../fonts/CrimsonText-Regular.ttf", 64)
def wrap(text, font, width):
    out_lines = []
    for para in text.split("\n"):
        if not para: out_lines.append(""); continue
        line = ""
        for w in para.split():
            test = (line + " " + w).strip()
            if d.textlength(test, font=font) <= width: line = test
            else: out_lines.append(line); line = w
        out_lines.append(line)
    return out_lines
for ln in wrap(blurb, fb, wrap_w):
    d.text((xb, yb), ln, font=fb, fill=(238, 238, 242)); yb += 92
d.text((xb, yb + 60), "Franz Newland, University of Ottawa", font=mc.font(52, "Regular"), fill=(210, 215, 228))
# keep the barcode box clear (lower right of back cover, 2 x 1.2 in, 0.25 in from trim)
bx1 = x_spine0 - int(0.25 * DPI); by1 = H - int((BL + 0.25) * DPI)
d.rectangle([bx1 - int(2 * DPI), by1 - int(1.2 * DPI), bx1, by1], fill=(255, 255, 255))
out.save(f"cover/cover_wrap_{pages}p_{paper}.png", dpi=(DPI, DPI))
out.convert("RGB").save(f"cover/cover_wrap_{pages}p_{paper}.pdf", resolution=DPI)
print(f"wrap {W}x{H}px = {W/DPI:.3f} x {H/DPI:.3f} in; spine {spine:.3f} in")
