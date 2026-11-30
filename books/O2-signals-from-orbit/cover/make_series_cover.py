#!/usr/bin/env python3
"""Front and back covers for Signals from Orbit in the open space book series layout
(C2O design/docs/assets/cover/make_cover.py: tag line, ExtraBold title, accent rule, subtitle, author bottom right).

    python3 cover/make_series_cover.py [PAGES] [white|cream]      # run from the book root

Motif: a waterfall of a simulated low-Earth-orbit pass, with the Doppler S-curve (the book's own subject).
Accent: cyan #5fd0e0, chosen to differ from Concurrent Spacecraft Design's amber and to read against the
magma waterfall. Writes, at 300 dpi:
  cover/cover_en.png (6.14 x 9.21 in) and cover/cover_en_bleed.png (with 0.125 in bleed)
  cover/cover_wrap_<PAGES>p_<paper>.pdf  (back + spine + front, bleed all round; KDP spine factors)
Back cover carries the EAN-13 barcode of the print ISBN 978-1-0697553-6-0 (cover/make_barcodes.py)."""
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONTS = HERE.parent / "fonts"
DPI = 300
TRIM = (round(6.14 * DPI), round(9.21 * DPI))
BLEED = round(0.125 * DPI)
W, H = TRIM[0] + 2 * BLEED, TRIM[1] + 2 * BLEED
SAFE = BLEED + round(0.42 * DPI)
ACCENT, INK, SUB = "#5fd0e0", "#ffffff", "#c9d6ff"
TEXT = dict(title=["SIGNALS", "FROM ORBIT"],
            subtitle=["A beginner's textbook on RF signal", "processing for satellite ground stations"],
            authors=["Franz Newland"], tag="OPEN TEXTBOOK  ·  CC BY 4.0")
BLURB = [
    "A small satellite a few hundred kilometres up sends a burst of radio with about a watt of power. By the "
    "time it reaches the ground it is weaker than the noise around it, shifted in frequency, and gone again in "
    "ten minutes. This book follows that signal from the transmitter to the decoded frame, and shows you how to "
    "receive it yourself.",
    "Written for motivated beginners, it starts from electromagnetic waves and builds, one stage at a time, to a "
    "working receiver: orbits and Doppler, noise and the link budget, antennas and the ground station, sampling "
    "and I/Q, detection, estimation, timing, demodulation, scrambling and error control, and how to tell whether a "
    "receiver really works.",
    "The book is built on real recordings of real satellites, with seventeen hands-on labs, and most of its "
    "figures are drawn by scripts published with it. Free to read, share and adapt under CC BY 4.0.",
]


def font(weight, px):
    return ImageFont.truetype(str(FONTS / f"Montserrat-{weight}.ttf"), round(px))


def pt(p):
    return p * DPI / 72


def leo_doppler(t, f0=437.25e6, dmin=600e3):
    v = 7.6e3 * 0.88
    return -f0 * (v * v * t / np.sqrt(dmin ** 2 + (v * t) ** 2)) / 3e8


def waterfall(width_px, height_px, f_lo, f_hi, seed=7):
    rng = np.random.default_rng(seed)
    nt, nf = 1400, max(600, int(900 * width_px / W))
    t = np.linspace(-420, 420, nt); f = np.linspace(f_lo, f_hi, nf)
    P = rng.exponential(1.0, (nt, nf)) * (1 + 0.25 * np.sin(f / 2.3e3)[None, :] ** 2)
    fd = leo_doppler(t); snr = 1.5 + 22 * np.exp(-(t / 260) ** 2)
    P += snr[:, None] * np.exp(-0.5 * ((f[None, :] - fd[:, None]) / 380) ** 2)
    P += 0.6 * snr[:, None] * np.exp(-0.5 * ((f[None, :] - fd[:, None] - 4.8e3) / 1400) ** 2) * (rng.random((nt, 1)) > 0.55)
    P += 3.0 * np.exp(-0.5 * ((f[None, :] - 12.5e3) / 120) ** 2)       # a fixed local interferer
    fig = plt.figure(figsize=(width_px / DPI, height_px / DPI), dpi=DPI)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_axis_off()
    ax.imshow(10 * np.log10(P), aspect="auto", cmap="magma", vmin=-2, vmax=15, interpolation="bilinear")
    fig.canvas.draw(); a = np.asarray(fig.canvas.buffer_rgba())[..., :3]; plt.close(fig)
    return Image.fromarray(a).resize((width_px, height_px), Image.LANCZOS)


def veil(img, stops):
    h = img.height; ys = np.linspace(0, 1, h)
    a = np.interp(ys, [s[0] for s in stops], [s[1] for s in stops])
    mask = Image.fromarray(np.repeat(a[:, None], img.width, 1).astype(np.uint8))
    return Image.composite(Image.new("RGB", img.size, (5, 6, 15)), img, mask)


def set_type(img, x0=0, title_top=0.105, title_pt=40):
    """The series title block (top left) and author (bottom right), within a W-wide panel starting at x0."""
    d = ImageDraw.Draw(img); x = x0 + SAFE; y = BLEED + title_top * TRIM[1]
    size = pt(title_pt); f_title = font("ExtraBold", size)
    while max(d.textlength(l, font=f_title) for l in TEXT["title"]) > W - 2 * SAFE:
        size *= 0.97; f_title = font("ExtraBold", size)
    d.text((x, y - pt(15)), TEXT["tag"], font=font("SemiBold", pt(8.5)), fill=ACCENT)
    for line in TEXT["title"]:
        d.text((x, y), line, font=f_title, fill=INK); y += size * 1.04
    y += pt(10); d.line([(x, y), (x + pt(46), y)], fill=ACCENT, width=round(pt(2.2))); y += pt(14)
    for line in TEXT["subtitle"]:
        d.text((x, y), line, font=font("Regular", pt(14)), fill=SUB); y += pt(14) * 1.35
    f_auth = font("Medium", pt(15)); yb = H - SAFE - pt(15) * 1.3
    w = d.textlength(TEXT["authors"][0], font=f_auth)
    d.text((x0 + W - SAFE - w, yb), TEXT["authors"][0], font=f_auth, fill=INK)
    return img


def front():
    img = waterfall(W, H, -44e3, 16e3)
    img = veil(img, [(0.0, 238), (0.36, 200), (0.52, 30), (0.80, 0), (0.92, 150), (1.0, 205)])
    return set_type(img)


def wrap(pages, paper):
    spine_in = pages * (0.0025 if paper == "cream" else 0.002252)
    sp = round(spine_in * DPI); WW = 2 * TRIM[0] + sp + 2 * BLEED
    x_sp0 = BLEED + TRIM[0]; x_sp1 = x_sp0 + sp
    out = waterfall(WW, H, -44e3 - 60e3 * (WW - W) / W, 16e3)
    a = np.zeros((H, WW)); yy = np.arange(H)[:, None]
    a = np.maximum(a, np.interp(np.linspace(0, 1, H), [0, .36, .52, .8, .92, 1], [238, 200, 30, 0, 150, 205])[:, None])
    a[:, :x_sp1] = np.maximum(a[:, :x_sp1], 165)
    out = Image.composite(Image.new("RGB", out.size, (5, 6, 15)), out, Image.fromarray(a.astype(np.uint8)))
    set_type(out, x0=x_sp1 - BLEED)
    d = ImageDraw.Draw(out)
    # spine: title and author, top to bottom
    lab = Image.new("RGBA", (H - round(1.2 * DPI), sp), (0, 0, 0, 0)); ds = ImageDraw.Draw(lab)
    sz = int(sp * 0.36)
    while True:
        ft, fa = font("ExtraBold", sz), font("Medium", sz * 0.72)
        if ds.textlength("SIGNALS FROM ORBIT", font=ft) + ds.textlength("NEWLAND", font=fa) + 0.7 * DPI <= lab.width: break
        sz -= 4
    ds.text((round(0.35 * DPI), sp // 2), "SIGNALS FROM ORBIT", font=ft, fill=INK, anchor="lm")
    ds.text((lab.width - round(0.35 * DPI), sp // 2), "NEWLAND", font=fa, fill=SUB, anchor="rm")
    lab = lab.rotate(-90, expand=True); out.paste(lab, (x_sp0, round(0.6 * DPI)), lab)
    # back cover (series .backcover): tag, title, blurb, footer; barcode box left clear
    xb = SAFE; yb = BLEED + round(0.9 * DPI); wmax = TRIM[0] - 2 * (SAFE - BLEED)
    d.text((xb, yb), "OPEN TEXTBOOK  ·  OPEN SPACE BOOK SERIES", font=font("SemiBold", pt(7.5)), fill=ACCENT)
    yb += pt(16); d.text((xb, yb), "Signals from Orbit", font=font("Bold", pt(15)), fill=INK); yb += pt(30)
    fb = ImageFont.truetype(str(FONTS / "CrimsonText-Regular.ttf"), round(pt(10.4)))
    for para in BLURB:
        line = ""
        for wd in para.split():
            test = (line + " " + wd).strip()
            if d.textlength(test, font=fb) <= wmax: line = test
            else: d.text((xb, yb), line, font=fb, fill=(238, 238, 242)); yb += pt(10.4) * 1.6; line = wd
        d.text((xb, yb), line, font=fb, fill=(238, 238, 242)); yb += pt(10.4) * 1.6 + pt(9)
    ff = font("Regular", pt(8.5)); yf = H - SAFE - pt(8.5) * 1.5 * 2
    d.text((xb, yf), "Franz Newland  ·  Published by Franz Newland", font=ff, fill=SUB)
    d.text((xb, yf + pt(8.5) * 1.5), "CC BY 4.0  ·  Edition 2, revision 4", font=ff, fill=SUB)
    bx1 = x_sp0 - round(0.25 * DPI); by1 = H - BLEED - round(0.25 * DPI)
    d.rectangle([bx1 - round(2.0 * DPI), by1 - round(1.2 * DPI), bx1, by1], fill=(255, 255, 255))
    # EAN-13 barcode of the print ISBN, centred in the white box
    import io, cairosvg
    sys.path.insert(0, str(HERE)); from make_barcodes import svg as ean_svg
    bw = round(1.48 * DPI)                      # 37.6 mm wide: standard 0.33 mm module, 113 modules
    png = cairosvg.svg2png(bytestring=ean_svg(PRINT_ISBN).encode(), output_width=bw)
    bc = Image.open(io.BytesIO(png)).convert("RGB")
    out.paste(bc, (bx1 - round(1.0 * DPI) - bc.width // 2, by1 - round(0.6 * DPI) - bc.height // 2))
    name = HERE / f"cover_wrap_{pages}p_{paper}"
    out.save(f"{name}.png", dpi=(DPI, DPI)); out.convert("RGB").save(f"{name}.pdf", resolution=DPI)
    print(f"wrap {WW/DPI:.3f} x {H/DPI:.3f} in, spine {spine_in:.3f} in")


PRINT_ISBN = "978-1-0697553-6-0"

if __name__ == "__main__":
    f = front()
    f.save(HERE / "cover_en_bleed.png", dpi=(DPI, DPI))
    f.crop((BLEED, BLEED, BLEED + TRIM[0], BLEED + TRIM[1])).save(HERE / "cover_en.png", dpi=(DPI, DPI))
    if len(sys.argv) > 1:
        wrap(int(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "white")
