#!/usr/bin/env python3
"""Front-cover options for *Concurrent Spacecraft Design* (EN and FR).

    python3 make_cover.py                # all options, both languages
    python3 make_cover.py photo_wall fr  # one option, one language

Every option is rendered at 300 dpi WITH 0.125 in bleed (1917 x 2838 px) as
cover_<option>_<lang>_bleed.png, and trimmed to 6.14 x 9.21 in (1842 x 2763 px)
as cover_<option>_<lang>.png.  Copy the chosen one to cover_<lang>.png and
build_oer.py puts it on page 1.

Options
  photo_wall    photo: operations room, wall display and consoles (front view)
  photo_rows    photo: console rows receding toward the wall display
  ground_tracks generated: a day of sun-synchronous ground tracks and the
                station visibility circles, on cream stock (matches the interior)
  globe         generated: Earth seen over Canada with polar orbit planes

Photos: the author's photographs of the operations room (src/), cropped to
portrait, with the room's signage retouched out (neutral-brand rule).
Coastlines: Natural Earth 1:50m land (public domain), src/ne_50m_land.geojson.
Fonts: bundled Montserrat (SIL OFL) in design/docs/assets/fonts.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
SRC = HERE / "src"
FONTS = HERE.parents[2] / "design" / "docs" / "assets" / "fonts"   # shared series fonts
DPI = 300
TRIM = (round(6.14 * DPI), round(9.21 * DPI))          # 1842 x 2763
BLEED = round(0.125 * DPI)                             # 38 px
W, H = TRIM[0] + 2 * BLEED, TRIM[1] + 2 * BLEED        # 1917 x 2838
SAFE = BLEED + round(0.42 * DPI)                       # text inset from the bleed edge

TEXT = {
    "en": dict(title=["CONCURRENT", "SPACECRAFT", "DESIGN"],
               subtitle=["An Open Textbook on Mission Design", "and Concurrent Engineering"],
               authors=["Franz Newland"],
               tag="OPEN TEXTBOOK  ·  CC BY 4.0"),
    "fr": dict(title=["CONCEPTION", "CONCOURANTE", "D’ENGINS", "SPATIAUX"],
               subtitle=["Un manuel ouvert sur la conception de missions", "et l’ingénierie concourante"],
               authors=["Franz Newland"],
               tag="MANUEL LIBRE  ·  CC BY 4.0"),
}


def font(weight: str, px: float) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / f"Montserrat-{weight}.ttf"), round(px))


def pt(p: float) -> float:          # points -> pixels at 300 dpi
    return p * DPI / 72


# --------------------------------------------------------------------------- type
def set_type(img: Image.Image, lang: str, *, ink: str, sub: str, accent: str,
             title_top: float = 0.105, title_pt: float = 40) -> Image.Image:
    """Title block top-left, authors bottom-right — the layout of the reference cover."""
    t = TEXT[lang]
    d = ImageDraw.Draw(img)
    x = SAFE
    y = BLEED + title_top * TRIM[1]
    size = pt(title_pt)
    f_title = font("ExtraBold", size)
    # shrink the title if the longest line would run past the safe area
    while max(d.textlength(l, font=f_title) for l in t["title"]) > W - 2 * SAFE:
        size *= 0.97
        f_title = font("ExtraBold", size)
    d.text((x, y - pt(15)), t["tag"], font=font("SemiBold", pt(8.5)), fill=accent)
    for line in t["title"]:
        d.text((x, y), line, font=f_title, fill=ink)
        y += size * 1.04
    y += pt(10)
    d.line([(x, y), (x + pt(46), y)], fill=accent, width=round(pt(2.2)))
    y += pt(14)
    f_sub = font("Regular", pt(14))
    for line in t["subtitle"]:
        d.text((x, y), line, font=f_sub, fill=sub)
        y += pt(14) * 1.35
    f_auth = font("Medium", pt(15))
    yb = H - SAFE - pt(15) * 1.3 * len(t["authors"])
    for line in t["authors"]:
        w = d.textlength(line, font=f_auth)
        d.text((W - SAFE - w, yb), line, font=f_auth, fill=ink)
        yb += pt(15) * 1.3
    return img


def gradient(size, stops):
    """Vertical RGBA gradient; stops = [(frac, (r,g,b,a)), …]."""
    w, h = size
    ys = np.linspace(0, 1, h)
    out = np.zeros((h, w, 4), np.float32)
    for c in range(4):
        col = np.interp(ys, [s[0] for s in stops], [s[1][c] for s in stops])
        out[:, :, c] = col[:, None]
    return Image.fromarray(out.astype(np.uint8), "RGBA")


# --------------------------------------------------------------------------- photos
def photo(name: str, lang: str, deep: float = 0.0) -> Image.Image:
    src = Image.open(SRC / f"{name}.jpg").convert("RGB")
    # fill the bleed canvas (cover-fit), gentle sharpening after the upscale
    s = max(W / src.width, H / src.height)
    src = src.resize((math.ceil(src.width * s), math.ceil(src.height * s)), Image.LANCZOS)
    left, top = (src.width - W) // 2, (src.height - H) // 2
    img = src.crop((left, top, left + W, top + H)).filter(ImageFilter.UnsharpMask(2, 60, 2))
    img = ImageEnhance.Color(img).enhance(0.92)
    img = ImageEnhance.Contrast(img).enhance(1.06)
    # deep-navy veil: strong under the title, clear over the room, light under the authors
    navy = (8, 14, 46)
    deep += 0.065 * (len(TEXT[lang]["title"]) - 3)      # four-line French title: extend the veil
    veil = gradient((W, H), [(0.00, (*navy, 236)), (0.33 + deep, (*navy, 215)), (0.50 + deep, (*navy, 40)),
                              (0.80, (*navy, 0)), (0.92, (*navy, 150)), (1.00, (*navy, 215))])
    img = Image.alpha_composite(img.convert("RGBA"), veil).convert("RGB")
    return set_type(img, lang, ink="#ffffff", sub="#c9d6ff", accent="#f2a33a")


# --------------------------------------------------------------------------- ground tracks
MU, RE, WE = 398600.4418, 6378.137, 7.2921159e-5


def land_polys():
    gj = json.loads((SRC / "ne_50m_land.geojson").read_text())
    for feat in gj["features"]:
        g = feat["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            yield np.asarray(poly[0])


def ground_tracks(lang: str) -> Image.Image:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager as fm
    for f in FONTS.glob("Montserrat-*.ttf"):
        fm.fontManager.addfont(str(f))

    paper, ink, blue, orange, land = "#fffce9", "#1a1a1a", "#1f4e79", "#c55a11", "#e7dfbf"
    fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor=paper)
    # map panel: lower 56 % of the page, full bleed left-right
    # equal-aspect equirectangular band (360 deg x 160 deg), full bleed left-right, above the authors
    band_h = (W * 160 / 360) / H
    ax = fig.add_axes([0, 0.155, 1, band_h])
    ax.set_facecolor(paper)
    for ring in land_polys():
        ax.fill(ring[:, 0], ring[:, 1], color=land, lw=0, zorder=1)
    for lon in range(-180, 181, 30):
        ax.plot([lon, lon], [-90, 90], color="#d8cfa8", lw=0.5, zorder=0)
    for lat in range(-60, 61, 30):
        ax.plot([-180, 180], [lat, lat], color="#d8cfa8", lw=0.5, zorder=0)

    # EOSat-3U-like orbit: 500 km circular, sun-synchronous (i = 97.4 deg), 15 revolutions
    a = RE + 500.0
    n = math.sqrt(MU / a ** 3)
    inc = math.radians(97.4)
    t = np.linspace(0, 15.2 * 2 * math.pi / n, 12000)
    u = n * t
    lat = np.degrees(np.arcsin(np.sin(inc) * np.sin(u)))
    lon = np.degrees(np.arctan2(np.cos(inc) * np.sin(u), np.cos(u)) - WE * t) - 75.0
    lon = (lon + 180) % 360 - 180
    br = np.where(np.abs(np.diff(lon)) > 180)[0] + 1
    segs = np.split(np.c_[lon, lat], br)
    rev_len = 2 * math.pi / n
    for seg_i, seg in enumerate(segs):
        ax.plot(seg[:, 0], seg[:, 1], color=blue, lw=1.0, alpha=0.55, zorder=3, solid_capstyle="round")
    # one highlighted revolution over Canada
    sel = (t > 9 * rev_len) & (t < 10 * rev_len)
    l2, b2 = lon[sel], lat[sel]
    br2 = np.where(np.abs(np.diff(l2)) > 180)[0] + 1
    for seg in np.split(np.c_[l2, b2], br2):
        ax.plot(seg[:, 0], seg[:, 1], color=orange, lw=2.4, zorder=4, solid_capstyle="round")

    # ground stations with 5-deg-elevation visibility circles (500 km altitude)
    el = math.radians(5)
    lam = math.acos(RE / a * math.cos(el)) - el          # Earth central angle
    for name, la, lo in [("Inuvik", 68.36, -133.72), ("Gatineau", 45.58, -75.81),
                         ("Prince Albert", 53.21, -105.93)]:
        az = np.linspace(0, 2 * math.pi, 361)
        p1, l1 = math.radians(la), math.radians(lo)
        p2 = np.arcsin(np.sin(p1) * math.cos(lam) + np.cos(p1) * math.sin(lam) * np.cos(az))
        l2c = l1 + np.arctan2(np.sin(az) * math.sin(lam) * np.cos(p1), math.cos(lam) - np.sin(p1) * np.sin(p2))
        xs, ys = (np.degrees(l2c) + 180) % 360 - 180, np.degrees(p2)
        brk = np.where(np.abs(np.diff(xs)) > 180)[0] + 1
        for seg in np.split(np.c_[xs, ys], brk):
            ax.plot(seg[:, 0], seg[:, 1], color=ink, lw=0.9, ls=(0, (3, 2)), zorder=5)
        ax.plot(lo, la, "o", ms=4.5, color=ink, zorder=6)
    ax.set_xlim(-180, 180)
    ax.set_ylim(-75, 85)
    ax.set_aspect('auto')
    ax.axis("off")
    fig.savefig(HERE / "_gt.png", dpi=DPI, facecolor=paper)
    plt.close(fig)
    img = Image.open(HERE / "_gt.png").convert("RGB").resize((W, H), Image.LANCZOS)
    (HERE / "_gt.png").unlink()
    return set_type(img, lang, ink=ink, sub="#555555", accent=orange)


# --------------------------------------------------------------------------- globe
def land_mask(res: float = 0.1) -> np.ndarray:
    """Equirectangular land mask (True = land) from the Natural Earth polygons.
    Rings are unwrapped in longitude and drawn on a 3 x 360 deg canvas, then folded,
    so rings that cross the antimeridian (Chukotka, Fiji) do not flood a whole band."""
    nx, ny = int(360 / res), int(180 / res)
    m = Image.new("L", (3 * nx, ny), 0)
    dm = ImageDraw.Draw(m)
    for ring in land_polys():
        lo = np.degrees(np.unwrap(np.radians(ring[:, 0])))
        la = ring[:, 1]
        if lo.max() - lo.min() > 350:          # Antarctica: close the ring along the pole
            lo = np.r_[lo, lo[-1], lo[0]]; la = np.r_[la, -90, -90]
        dm.polygon([((x + 540) / res, (90 - y) / res) for x, y in zip(lo, la)], fill=255)
    a = np.asarray(m) > 127
    return a[:, :nx] | a[:, nx:2 * nx] | a[:, 2 * nx:]


def globe(lang: str) -> Image.Image:
    """Orthographic Earth over Canada (raster projection) with three polar orbit planes."""
    navy = (9, 18, 52)
    img = Image.new("RGB", (W, H), navy)
    d = ImageDraw.Draw(img, "RGBA")
    rng = np.random.default_rng(7)
    for _ in range(420):                                   # faint star field, deterministic
        x, y = rng.uniform(0, W), rng.uniform(0, H * 0.55)
        r = rng.choice([0.8, 1.1, 1.6], p=[0.6, 0.3, 0.1])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, int(rng.uniform(60, 170))))
    cx, cy, R = W * 0.62, H * 0.98, W * 0.80               # globe rises from the bottom right
    lat0, lon0 = math.radians(56), math.radians(-95)

    # atmosphere glow
    for k in range(60, 0, -1):
        rr = R * (1 + k * 0.0018)
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(90, 150, 255, 4))
    # per-pixel inverse orthographic projection
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float64)
    X, Y = (xs - cx) / R, -(ys - cy) / R
    rho2 = X ** 2 + Y ** 2
    disc = rho2 <= 1.0
    Z = np.sqrt(np.clip(1 - rho2, 0, 1))
    lat = np.arcsin(np.clip(Y * math.cos(lat0) + Z * math.sin(lat0), -1, 1))
    lon = lon0 + np.arctan2(X, Z * math.cos(lat0) - Y * math.sin(lat0))
    mask = land_mask()
    res = 0.1
    iy = np.clip(((90 - np.degrees(lat)) / res).astype(int), 0, mask.shape[0] - 1)
    ix = (((np.degrees(lon) + 180) % 360) / res).astype(int) % mask.shape[1]
    is_land = mask[iy, ix] & disc
    shade = 0.55 + 0.45 * Z                                # soft limb darkening
    arr = np.asarray(img).astype(np.float64)
    ocean = np.array([20, 48, 104]); landc = np.array([210, 200, 164])
    for c in range(3):
        ch = arr[:, :, c]
        ch[disc] = (ocean[c] * shade)[disc]
        ch[is_land] = (landc[c] * (0.7 + 0.3 * Z))[is_land]
    # graticule every 15 deg
    g = disc & ((np.abs(((np.degrees(lat) + 7.5) % 15) - 7.5) < 0.12) |
                (np.abs(((np.degrees(lon) + 7.5) % 15) - 7.5) < 0.12 / np.maximum(np.cos(lat), 0.15)))
    for c, v in enumerate((150, 185, 240)):
        arr[:, :, c][g] = arr[:, :, c][g] * 0.75 + v * 0.25
    img = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")

    def proj(la, lo, r):
        x = r * np.cos(la) * np.sin(lo - lon0)
        y = r * (math.cos(lat0) * np.sin(la) - math.sin(lat0) * np.cos(la) * np.cos(lo - lon0))
        z = r * (math.sin(lat0) * np.sin(la) + math.cos(lat0) * np.cos(la) * np.cos(lo - lon0))
        return cx + R * x, cy - R * y, z

    r_orb = (RE + 500) / RE
    for k, (raan, col, wdt) in enumerate([(-160, (242, 163, 58, 255), 6), (-125, (120, 205, 255, 190), 3),
                                          (-90, (120, 205, 255, 120), 3)]):
        u = np.linspace(0, 2 * math.pi, 1500)
        inc, Om = math.radians(97.4), math.radians(raan)
        xe = np.cos(Om) * np.cos(u) - np.sin(Om) * np.sin(u) * math.cos(inc)
        ye = np.sin(Om) * np.cos(u) + np.cos(Om) * np.sin(u) * math.cos(inc)
        ze = np.sin(u) * math.sin(inc)
        x, y, z = proj(np.arcsin(ze), np.arctan2(ye, xe), r_orb)
        behind = (z < 0) & (((x - cx) ** 2 + (y - cy) ** 2) < R ** 2)
        _polyline(d, x, y, ~behind, col, wdt)
        if k == 0:                                         # the spacecraft, on the visible arc
            vis = np.where(~behind & (y > H * 0.52) & (y < H * 0.80) & (x > 0) & (x < W))[0]
            if len(vis):
                i = vis[len(vis) // 2]
                d.ellipse([x[i] - 13, y[i] - 13, x[i] + 13, y[i] + 13], fill=(255, 255, 255, 255))
                d.ellipse([x[i] - 30, y[i] - 30, x[i] + 30, y[i] + 30], outline=(242, 163, 58, 255), width=4)
    # keep the title block clean: deepen the sky behind the type
    e = 0.065 * (len(TEXT[lang]["title"]) - 3)
    veil = gradient((W, H), [(0.0, (*navy, 200)), (0.36 + e, (*navy, 150)), (0.50 + e, (*navy, 0)), (0.82, (*navy, 0)),
                              (0.93, (*navy, 170)), (1.0, (*navy, 210))])
    img = Image.alpha_composite(img.convert("RGBA"), veil).convert("RGB")
    return set_type(img, lang, ink="#ffffff", sub="#c9d6ff", accent="#f2a33a")


def _polyline(d, x, y, vis, col, width):
    start = None
    for i in range(len(x) + 1):
        if i < len(x) and vis[i]:
            start = i if start is None else start
        elif start is not None:
            if i - start > 1:
                d.line(list(zip(x[start:i], y[start:i])), fill=col, width=width, joint="curve")
            start = None


OPTIONS = {"photo_wall": lambda l: photo("room_wall", l), "photo_rows": lambda l: photo("room_rows", l, deep=0.05),
           "ground_tracks": ground_tracks, "globe": globe}


def main(argv):
    names = [a for a in argv if a in OPTIONS] or list(OPTIONS)
    langs = [a for a in argv if a in TEXT] or ["en", "fr"]
    for name in names:
        for lang in langs:
            img = OPTIONS[name](lang)
            img.save(HERE / f"cover_{name}_{lang}_bleed.png", dpi=(DPI, DPI))
            img.crop((BLEED, BLEED, BLEED + TRIM[0], BLEED + TRIM[1])).save(
                HERE / f"cover_{name}_{lang}.png", dpi=(DPI, DPI))
            print("OK", name, lang)


if __name__ == "__main__":
    main(sys.argv[1:])
