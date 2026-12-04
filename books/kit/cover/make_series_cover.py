#!/usr/bin/env python3
"""Covers for the open space book series: print cover wraps and e-book cover panels.

    python3 make_series_cover.py D1 en --pdf ../../../design/docs/pdf/Concurrent_Spacecraft_Design_OER_print.pdf \
        --printer mixam --format hardcover --spine-ref 732:1.67
    python3 make_series_cover.py O3 en --panels            # e-book front and back covers (PNG, trim size)

Every volume's title, authors, strand number, accent, ISBNs and output names come from
books/series.yaml. The art is the series cover family: each volume's motif is redrawn
so that it runs through the hinge to the spine fold and out to the edge of the wrap
(O2 has full-wrap art). The back cover copy comes from the book's own sources.

Wrap geometry (inches; width runs back -> spine -> front):
    trim width  = panel + hinge + spine + hinge + panel   (hinge = 0 for paperback)
    trim height = 9.21
    bleed/wrap  = 0.125 (paperback) or the printer's case wrap (Mixam 0.8, KDP 0.51, Lulu 0.75)
PDF boxes: MediaBox = CropBox = BleedBox = trim + bleed on every side, TrimBox = trim.

Spine width, in order of preference:
    --spine W           the printer's own figure (template, calculator or cart)
    --spine-ref P:W     scale linearly from a printer figure for P pages (an estimate)
    --kdp-paper white|cream   KDP paperback formula (0.002252 / 0.0025 in per page)
A hardcover spine is never computed from a formula: give --spine or --spine-ref.
The page count is read from the interior print PDF (--pdf).
"""
from __future__ import annotations

import argparse
import html
import importlib
import importlib.util
import json
import math
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import numpy as np
from PIL import Image, ImageFont

HERE = Path(__file__).resolve().parent                   # books/kit/cover
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import make_cover as mc                                  # noqa: E402  Book 1 front-cover code (land, orbit constants)
import paths as SP                                       # noqa: E402
import series as SER                                     # noqa: E402

DOCS = SP.DOCS
FONTS = SP.FONTS
PAPER, INK, GREY, GRID, LAND = "#fffce9", "#1a1a1a", "#434343", "#d8cfa8", "#e7dfbf"
NAVY = "#1f4e79"
TICK = "#6b6b6b"
O3_CMAP = ["#dbe7fb", "#8fb8f6", "#3d82ee", "#1f6feb", "#0d3b8f", "#081f4d"]
O3_LINE = "#1f6feb"
DARK = False                 # set by set_dark(); the series default since 30 Nov 2026 (--cream for the old look)


def set_dark() -> None:
    """Switch the motifs and type to the dark series ground (O2's #05060f)."""
    global PAPER, INK, GRID, LAND, NAVY, TICK, O3_CMAP, O3_LINE, DARK
    PAPER, INK, GRID, LAND = "#05060f", "#e9ecf5", "#262b40", "#1a1f33"
    NAVY, TICK = "#8fb4e6", "#9aa3bd"
    O3_CMAP = ["#0e1b3d", "#173f86", "#1f6feb", "#4f93ff", "#9cc3ff", "#e3eeff"]
    O3_LINE = "#4f93ff"
    DARK = True
PANEL, HEIGHT = 6.14, 9.21
DPI = 300

# Original front-cover canvas (make_cover.py): 6.14 x 9.21 trim + 0.125 bleed.
B0 = 0.125
W0, H0 = PANEL + 2 * B0, HEIGHT + 2 * B0

PRINTERS = {
    # (printer, format): bleed or wrap, hinge each side, outer text margin, hinge clearance, spine text inset
    ("mixam", "hardcover"): dict(bleed=0.8, hinge=0.2, outer=0.635, clear=0.4, spine_in=0.0625),
    ("kdp", "hardcover"): dict(bleed=0.51, hinge=0.0, outer=0.635, clear=0.4, spine_in=0.0625),
    ("lulu", "hardcover"): dict(bleed=0.75, hinge=0.0, outer=0.635, clear=0.4, spine_in=0.0625),
    ("generic", "paperback"): dict(bleed=0.125, hinge=0.0, outer=0.125, clear=0.4, spine_in=0.0625),
    ("kdp", "paperback"): dict(bleed=0.125, hinge=0.0, outer=0.125, clear=0.4, spine_in=0.0625),
    ("ebook", "panels"): dict(bleed=0.0, hinge=0.0, outer=0.0, clear=0.0, spine_in=0.0625),
}
SPINE_END = 0.75          # spine text kept this far from the top and bottom trim (design value)
DESIGN_SIDE = 0.42        # front title/author inset of the series layout (make_cover.SAFE - bleed)

THEMES = {
    "paper": dict(paper=PAPER, ink=INK, sub="#555555", grey=GREY, back=INK, footer=GREY),
    "dark": dict(paper="#05060f", ink="#ffffff", sub="#c9d6ff", grey="#c9d6ff", back="#eeeef2", footer="#c9d6ff"),
}


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@dataclass
class Geo:
    spine: float
    bleed: float
    hinge: float

    @property
    def trim_w(self) -> float:
        return 2 * PANEL + 2 * self.hinge + self.spine

    @property
    def spine_x0(self) -> float:
        return PANEL + self.hinge

    @property
    def spine_x1(self) -> float:
        return self.spine_x0 + self.spine

    @property
    def front_x0(self) -> float:
        return self.spine_x1 + self.hinge


# ------------------------------------------------------------------ front motifs
def _fig(geo: Geo):
    """Figure covering the front art area: spine fold -> outer wrap edge, full wrap height.
    Returns (fig, rect) where rect(x, y, w, h) maps front-trim inches (x from the front
    trim's left edge, y up from the trim's bottom) to figure fractions."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager as fm
    for f in FONTS.glob("Montserrat-*.ttf"):
        fm.fontManager.addfont(str(f))
    plt.rcParams["font.family"] = "Montserrat"
    wf, hf = geo.hinge + PANEL + geo.bleed, HEIGHT + 2 * geo.bleed
    fig = plt.figure(figsize=(wf, hf), dpi=DPI, facecolor=PAPER)

    def rect(x, y, w, h):
        return [(x + geo.hinge) / wf, (y + geo.bleed) / hf, w / wf, h / hf]
    return fig, rect, plt, (wf, hf)


def motif_b1(geo: Geo, path: Path, **_) -> None:
    """Book 1: a day of sun-synchronous ground tracks (make_cover.ground_tracks), with the
    equirectangular band continued (it is periodic in longitude) into the hinge and the wrap."""
    fig, rect, plt, _ = _fig(geo)
    x0, x1 = -geo.hinge, PANEL + geo.bleed
    band_h = W0 * 160 / 360                           # 360 deg across the original 6.39 in canvas
    ax = fig.add_axes(rect(x0, 0.155 * H0 - B0, x1 - x0, band_h))
    lon_of = lambda x: -180 + (x + B0) * 360 / W0     # noqa: E731  front-trim x -> longitude
    ax.set_xlim(lon_of(x0), lon_of(x1))
    ax.set_ylim(-75, 85)
    ax.set_facecolor(PAPER)
    shifts = (-360, 0, 360)
    for ring in mc.land_polys():
        for s in shifts:
            ax.fill(ring[:, 0] + s, ring[:, 1], color=LAND, lw=0, zorder=1)
    for lon in range(-360, 541, 30):
        ax.plot([lon, lon], [-90, 90], color=GRID, lw=0.5, zorder=0)
    for lat in range(-60, 61, 30):
        ax.plot([-540, 540], [lat, lat], color=GRID, lw=0.5, zorder=0)
    blue, orange = NAVY, "#c55a11"
    a = mc.RE + 500.0
    n = math.sqrt(mc.MU / a ** 3)
    inc = math.radians(97.4)
    t = np.linspace(0, 15.2 * 2 * math.pi / n, 12000)
    u = n * t
    lat = np.degrees(np.arcsin(np.sin(inc) * np.sin(u)))
    lon = np.degrees(np.arctan2(np.cos(inc) * np.sin(u), np.cos(u)) - mc.WE * t) - 75.0
    lon = (lon + 180) % 360 - 180
    rev = 2 * math.pi / n

    def draw(lo, la, **kw):
        br = np.where(np.abs(np.diff(lo)) > 180)[0] + 1
        for seg in np.split(np.c_[lo, la], br):
            for s in shifts:
                ax.plot(seg[:, 0] + s, seg[:, 1], solid_capstyle="round", **kw)
    draw(lon, lat, color=blue, lw=1.0, alpha=0.55, zorder=3)
    sel = (t > 9 * rev) & (t < 10 * rev)
    draw(lon[sel], lat[sel], color=orange, lw=2.4, zorder=4)
    el = math.radians(5)
    lam = math.acos(mc.RE / a * math.cos(el)) - el
    for _, la, lo in [("Inuvik", 68.36, -133.72), ("Gatineau", 45.58, -75.81), ("Prince Albert", 53.21, -105.93)]:
        az = np.linspace(0, 2 * math.pi, 361)
        p1, l1 = math.radians(la), math.radians(lo)
        p2 = np.arcsin(np.sin(p1) * math.cos(lam) + np.cos(p1) * math.sin(lam) * np.cos(az))
        l2 = l1 + np.arctan2(np.sin(az) * math.sin(lam) * np.cos(p1), math.cos(lam) - np.sin(p1) * np.sin(p2))
        xs, ys = (np.degrees(l2) + 180) % 360 - 180, np.degrees(p2)
        brk = np.where(np.abs(np.diff(xs)) > 180)[0] + 1
        for seg in np.split(np.c_[xs, ys], brk):
            for s in shifts:
                ax.plot(seg[:, 0] + s, seg[:, 1], color=INK, lw=0.9, ls=(0, (3, 2)), zorder=5)
        for s in shifts:
            ax.plot(lo + s, la, "o", ms=4.5, color=INK, zorder=6)
    ax.axis("off")
    fig.savefig(path, dpi=DPI, facecolor=PAPER)
    plt.close(fig)


def motif_b2(geo: Geo, path: Path, lift: float = 0.0, **_) -> None:
    """Book 2: sky plot of the day's Svalbard passes above the five-station contact timeline
    (make_cover_b2.motif). The timeline grid continues into the hinge and the wrap.
    lift > 0 (inches) raises the timeline by shrinking the motif about the top of the sky plot,
    so the author line can sit higher (hardcover margins) with the same clearance."""
    import matplotlib
    d = json.loads((SP.book("O1") / "assets" / "cover" / "day_passes.json").read_text())
    t0 = datetime.fromisoformat(d["t0"].replace("Z", "+00:00"))
    sky = d["sky_svalbard"]
    hi = max(range(len(sky)), key=lambda i: sky[i]["max"])
    hi_aos = datetime.fromisoformat(sky[hi]["aos"])
    accent, ecl = "#1b7f6b", "#3d4a5c"
    fig, rect, plt, _ = _fig(geo)

    # original layout, in front-trim inches
    R = 0.28 * W0                                     # sky-plot radius
    cx, cy = 0.50 * W0 - B0, 0.405 * H0 - B0          # sky-plot centre
    tl_y, tl_h = 0.097 * H0 - B0, 0.077 * H0          # timeline band
    top = cy + R + 0.30                               # anchor: above the N label
    s = 1.0 - lift / (top - tl_y) if lift > 0 else 1.0
    Y = lambda y: top - s * (top - y)                 # noqa: E731
    R, cy, tl_y, tl_h = R * s, Y(cy), Y(tl_y), tl_h * s

    ax = fig.add_axes(rect(cx - R, cy - R, 2 * R, 2 * R), projection="polar")
    ax.set_facecolor("none")
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_ylim(0, 90)
    ax.grid(False)
    ax.spines["polar"].set_color(INK)
    ax.spines["polar"].set_linewidth(1.1)
    th = np.linspace(0, 2 * math.pi, 361)
    for el in (30, 60):
        ax.plot(th, np.full_like(th, 90 - el), color=GRID, lw=0.8, zorder=1)
    ax.plot(th, np.full_like(th, 85), color=INK, lw=0.7, ls=(0, (3, 2)), zorder=1)
    for az in range(0, 360, 30):
        ax.plot([math.radians(az)] * 2, [0, 90], color=GRID, lw=0.6, zorder=1)
    ax.set_xticks([math.radians(a) for a in (0, 90, 180, 270)])
    ax.set_xticklabels(["N", "E", "S", "W"], fontsize=11, color=TICK, fontweight="semibold")
    ax.tick_params(axis="x", pad=6)
    ax.set_yticks([])
    for i, p in enumerate(sky):
        if i == hi:
            continue
        ax.plot(np.radians([q[0] for q in p["pts"]]), 90 - np.array([q[1] for q in p["pts"]]),
                color=NAVY, lw=1.6, alpha=0.62, zorder=3, solid_capstyle="round")
    p = sky[hi]
    az = np.radians([q[0] for q in p["pts"]])
    r = 90 - np.array([q[1] for q in p["pts"]])
    ax.plot(az, r, color=accent, lw=3.6, zorder=5, solid_capstyle="round")
    k = int(np.argmin(r))
    ax.plot([az[0]], [r[0]], "o", ms=7, color=accent, zorder=6)
    ax.plot([az[k]], [r[k]], "o", ms=9, mfc=PAPER, mec=accent, mew=2.4, zorder=6)
    ax.plot([0], [0], "+", ms=10, mew=1.2, color=INK, zorder=6)

    order = ["Svalbard", "Inuvik", "Iqaluit", "Troll", "O'Higgins"]
    x0, x1 = -geo.hinge, PANEL + geo.bleed
    h_of = lambda x: -0.4 + (x + B0) * 24.8 / W0      # noqa: E731  front-trim x -> hour
    tl = fig.add_axes(rect(x0, tl_y, x1 - x0, tl_h))
    tl.set_facecolor("none")
    tl.set_xlim(h_of(x0), h_of(x1))
    tl.set_ylim(-1.1, len(order) - 0.2)
    tl.axis("off")
    for h in range(0, 25, 3):
        tl.plot([h, h], [-1.0, len(order) - 0.4], color=GRID, lw=0.6, zorder=0)
    for row, name in enumerate(order):
        y = len(order) - 1 - row
        tl.plot([0, 24], [y, y], color=GRID, lw=0.5, zorder=0)
        for w in d["windows"]:
            if w["gs_name"] != name:
                continue
            a = (datetime.fromisoformat(w["aos"]) - t0).total_seconds() / 3600
            b = (datetime.fromisoformat(w["los"]) - t0).total_seconds() / 3600
            is_hi = name == "Svalbard" and datetime.fromisoformat(w["aos"]) == hi_aos
            alpha = 0.35 + 0.65 * min(w["max_elevation_deg"], 60) / 60
            tl.add_patch(matplotlib.patches.Rectangle(
                (a, y - 0.30 * s), max(b - a, 0.05), 0.60 * s, color=accent if is_hi else NAVY,
                alpha=1.0 if is_hi else alpha, lw=0, zorder=4 if is_hi else 3))
    t = np.array(d["t_min"]) / 60
    e = np.array(d["eclipse"], bool)
    edges = np.flatnonzero(np.diff(e.astype(int)))
    starts = list(t[edges[e[edges + 1]] + 1]) if len(edges) else []
    ends = list(t[edges[~e[edges + 1]] + 1]) if len(edges) else []
    if e[0]:
        starts = [0.0] + starts
    if e[-1]:
        ends = ends + [24.0]
    for a, b in zip(starts, ends):
        tl.add_patch(matplotlib.patches.Rectangle((a, -0.95), b - a, 0.45, color=ecl, lw=0, zorder=3))
    fig.savefig(path, dpi=DPI, facecolor=PAPER)
    plt.close(fig)




def motif_o3(geo: Geo, path: Path, band: tuple[float, float] = (1.45, 4.3), **_) -> None:
    """O3: the catalogued population as a density map of altitude (300-2000 km, upwards) against
    inclination (0-180 deg, across), from the book's own Orrery snapshot of 13 Nov 2026
    (figures/scripts/ch02_regimes.json, the data behind Figure 2.x). band = (bottom, top) in inches
    above the front trim's bottom edge."""
    from matplotlib.colors import LinearSegmentedColormap
    d = json.loads((SP.book("O3") / "figures" / "scripts" / "ch02_regimes.json").read_text())
    g = np.array(d["grid"], float)                      # rows: altitude bins, cols: inclination bins
    alt0, alt1 = d["alt_edges"][0], d["alt_edges"][-1]
    fig, rect, plt, _ = _fig(geo)
    x0, x1 = -geo.hinge, PANEL + geo.bleed
    yb, yt = band
    ax = fig.add_axes(rect(x0, yb, x1 - x0, yt - yb))
    inc_of = lambda x: (x + B0) * 180 / W0             # noqa: E731  0-180 deg across the original canvas
    ax.set_xlim(inc_of(x0), inc_of(x1))
    ax.set_ylim(alt0, alt1)
    ax.set_facecolor(PAPER)
    from scipy.ndimage import gaussian_filter, zoom
    cmap = LinearSegmentedColormap.from_list("o3", O3_CMAP)
    z = gaussian_filter(np.log10(1 + g), sigma=(0.9, 0.7))
    z = zoom(z, 4, order=3)                              # smooth contours from the 2 deg x 25 km grid
    ny, nx = z.shape
    xs = np.linspace(0, 180, nx)
    ys = np.linspace(alt0, alt1, ny)
    top = z.max()
    levels = [0.18 * top, 0.30 * top, 0.42 * top, 0.54 * top, 0.66 * top, 0.80 * top, top * 1.01]
    ax.contourf(xs, ys, z, levels=levels, cmap=cmap, zorder=1, antialiased=True)
    ax.contour(xs, ys, z, levels=levels[:-1], colors=[O3_LINE], linewidths=0.35, alpha=0.55, zorder=1.5)
    for inc in range(30, 180, 30):
        ax.plot([inc, inc], [alt0, alt1], color=GRID, lw=0.5, zorder=2)
    for alt in (500, 1000, 1500):
        ax.plot([-20, 200], [alt, alt], color=GRID, lw=0.5, zorder=2)
    ax.axis("off")
    fig.savefig(path, dpi=DPI, facecolor=PAPER)
    plt.close(fig)


def art_o2(geo: Geo, path: Path, **_) -> None:
    """O2: the Signals from Orbit waterfall (a simulated LEO pass with its Doppler S-curve) across the
    whole wrap, as in the book's own cover script, with the back cover and spine darkened for type."""
    o2 = _load("o2cover", SP.book("O2") / "cover" / "make_series_cover.py")
    b = geo.bleed
    wpx, hpx = round((geo.trim_w + 2 * b) * DPI), round((HEIGHT + 2 * b) * DPI)
    per_in = 60e3 / W0                                   # Hz per inch: the front canvas spans -44..+16 kHz
    f_at = lambda x: -44e3 + (x - (geo.front_x0 - B0)) * per_in   # noqa: E731  trim x -> Hz
    img = o2.waterfall(wpx, hpx, f_at(-b), f_at(geo.trim_w + b))
    rows = (np.arange(hpx) / DPI - b + B0) / H0          # each row as a fraction of the original canvas
    a = np.interp(np.clip(rows, 0, 1), [0, .36, .52, .8, .92, 1], [238, 200, 30, 0, 150, 205])
    alpha = np.repeat(a[:, None], wpx, 1)
    xs = round((geo.spine_x1 + b) * DPI)
    alpha[:, :xs] = np.maximum(alpha[:, :xs], 165)
    mask = Image.fromarray(alpha.astype(np.uint8))
    out = Image.composite(Image.new("RGB", img.size, (5, 6, 15)), img, mask)
    out.save(path, dpi=(DPI, DPI))


O2_FRONT = None   # loaded lazily from the book's cover script

O3_TEXT = dict(tag="OPEN TEXTBOOK  ·  CC BY 4.0", title=["SPACE", "SITUATIONAL", "AWARENESS", "ANALYSIS"],
               subtitle=["Health and risk of the orbital", "environment, critical space",
                         "infrastructure and space assets", "from public data"],
               authors=["Franz Newland", "Gurpreet Singh"])
O3_BACK = [
    "Orrery’s snapshot of 13 November 2026 counts 36,599 catalogued objects in orbit: 20,479 payloads, "
    "working and dead, 12,454 pieces of debris and 2,402 rocket bodies. Whether that population is becoming "
    "safer or riskier, and for whom, can be measured from public data.",
    "Written for graduate engineers, <em>Space Situational Awareness Analysis</em> derives each method and then "
    "runs it on real catalogue data with Orrery, an open analysis tool: orbit determination and its uncertainty, "
    "the population and its shells, collision probability and avoidance, fragmentations, drag and re-entry, "
    "critical space infrastructure and space assets, indicators, change detection and forecasting.",
    "Every chapter also states what the data and the models cannot show, which way each gap biases the result "
    "and how large it is. Free to read, share and adapt under CC BY 4.0.",
]


def spec_for(vid: str, lang: str) -> dict:
    """Theme, motif, front type and back copy of a volume."""
    sp = _spec_for(vid, lang)
    if DARK:
        sp["theme"] = "dark"
    return sp


def _spec_for(vid: str, lang: str) -> dict:
    if vid == "D1":
        b = _load("build_oer_cov", SP.book("D1") / "build_oer.py")
        return dict(theme="paper", motif=motif_b1, front=dict(mc.TEXT[lang]), back=b.BACK[lang])
    if vid == "O1":
        b = _load("build_ops_cov", SP.book("O1") / "build_ops.py")
        t = _load("make_cover_b2_cov", SP.book("O1") / "assets" / "cover" / "make_cover_b2.py").TEXT[lang]
        return dict(theme="paper", motif=motif_b2, front=dict(t), back=b.BACK[lang], lift=True)
    if vid == "O2":
        o2 = _load("o2cover_t", SP.book("O2") / "cover" / "make_series_cover.py")
        return dict(theme="dark", full_art=art_o2, front=dict(o2.TEXT), back=[html.escape(p) for p in o2.BLURB])
    if vid == "O3":
        return dict(theme="paper", motif=motif_o3, front=dict(O3_TEXT), back=O3_BACK)
    if SER.volume(vid).get("status") == "draft":
        import draft_motifs                                # the 17 volumes drafted in Dec 2026
        return draft_motifs.spec(vid, lang, sys.modules[__name__])
    raise SystemExit(f"no cover spec for {vid}: add one to spec_for()")


# ------------------------------------------------------------------ type helpers
def text_w(weight: str, pt_size: float, s: str, tracking_pt: float = 0.0) -> float:
    """Advance width in inches of s in Montserrat-<weight> at pt_size."""
    f = ImageFont.truetype(str(FONTS / f"Montserrat-{weight}.ttf"), 1000)
    return (f.getlength(s) * pt_size / 1000 + tracking_pt * max(len(s) - 1, 0)) / 72


def split_two(words: list[str]) -> tuple[str, str]:
    best = None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        m = max(text_w("ExtraBold", 10, a, 0.6), text_w("ExtraBold", 10, b, 0.6))
        if best is None or m < best[0]:
            best = (m, a, b)
    return best[1], best[2]




# ------------------------------------------------------------------ page
def css(geo: Geo, th: dict) -> str:
    faces = "".join(
        f"@font-face {{ font-family: 'Montserrat'; src: url({(FONTS / f'Montserrat-{n}.ttf').as_uri()}); font-weight: {w}; }}\n"
        for n, w in [("Regular", 400), ("Medium", 500), ("SemiBold", 600), ("Bold", 700), ("ExtraBold", 800)])
    faces += "".join(
        f"@font-face {{ font-family: 'Crimson Text'; src: url({(FONTS / f'CrimsonText-{n}.ttf').as_uri()}); "
        f"font-weight: {w}; font-style: {st}; }}\n"
        for n, w, st in [("Regular", 400, "normal"), ("Italic", 400, "italic"), ("SemiBold", 600, "normal")])
    return faces + f"""
@page {{ size: {geo.trim_w:.4f}in {HEIGHT}in; margin: 0; bleed: {geo.bleed}in; background: {th['paper']}; }}
html, body {{ margin: 0; padding: 0; }}
.abs {{ position: absolute; margin: 0; white-space: nowrap; }}
.m {{ font-family: 'Montserrat'; line-height: normal; }}
.back p.copy {{ font-family: 'Crimson Text'; font-size: 10.4pt; line-height: 1.6; margin: 0 0 9pt 0;
               white-space: normal; color: {th['back']}; }}
.back em {{ font-style: italic; }}
"""


def build(vid: str, lang: str, geo: Geo, prof: dict, out: Path, fmt: str, keep_html: bool = False) -> dict:
    """Write one cover PDF. fmt is 'print' (wrap, print ISBN) or 'ebook' (panels, e-book ISBN)."""
    v = SER.volume(vid)
    sp = spec_for(vid, lang)
    th = THEMES[sp["theme"]]
    accent = v["accent"]
    mark = v.get("mark", accent)
    title_full = SER.t(v["title"], lang)
    isbn = SER.isbn(vid, lang, fmt)
    front = sp["front"]
    side = DESIGN_SIDE                                    # series inset (hinge side and top)
    edge = max(DESIGN_SIDE, prof["outer"])                # fore-edge and bottom inset

    parts: list[str] = []
    A = lambda x, y, inner, cls="", style="": parts.append(  # noqa: E731
        f'<div class="abs {cls}" style="left:{x:.4f}in; top:{y:.4f}in; {style}">{inner}</div>')

    # ---- front type layout first (the O3 motif fits between the title block and the authors)
    fx = geo.front_x0 + side
    y = 0.105 * HEIGHT
    size = 40.0
    avail = PANEL - side - edge
    while max(text_w("ExtraBold", size, l) for l in front["title"]) > avail:
        size *= 0.97
    ftype = [(fx, y - 15 / 72, html.escape(front["tag"]), f"font-weight:600; font-size:8.5pt; color:{accent};")]
    for line in front["title"]:
        ftype.append((fx, y, html.escape(line), f"font-weight:800; font-size:{size:.2f}pt; color:{th['ink']};"))
        y += size * 1.04 / 72
    y += 10 / 72
    rule_y = y
    y += 14 / 72
    for line in front["subtitle"]:
        ftype.append((fx, y, html.escape(line), f"font-weight:400; font-size:14pt; color:{th['sub']};"))
        y += 14 * 1.35 / 72
    text_bottom = y                                       # from the top trim
    n = len(front["authors"])
    yb = HEIGHT - edge - 15 * 1.3 * n / 72
    author_top = yb
    for line in front["authors"]:
        w = text_w("Medium", 15, line)
        ftype.append((geo.front_x0 + PANEL - edge - w, yb, html.escape(line),
                      f"font-weight:500; font-size:15pt; color:{th['ink']};"))
        yb += 15 * 1.3 / 72

    # ---- art
    art = out.with_suffix(".art.png")
    wf, hf = geo.hinge + PANEL + geo.bleed, HEIGHT + 2 * geo.bleed
    if sp.get("full_art"):
        sp["full_art"](geo, art)
        parts.append(f'<img class="abs" src="{art.as_uri()}" style="left:{-geo.bleed:.4f}in; top:{-geo.bleed:.4f}in; '
                     f'width:{geo.trim_w + 2 * geo.bleed:.4f}in; height:{hf:.4f}in;">')
    else:
        lift = max(0.0, edge - DESIGN_SIDE) if sp.get("lift") else 0.0
        band = (HEIGHT - author_top + 0.30, HEIGHT - text_bottom - 0.25)
        sp["motif"](geo, art, lift=lift, band=band)
        parts.append(f'<img class="abs" src="{art.as_uri()}" style="left:{geo.spine_x1:.4f}in; top:{-geo.bleed:.4f}in; '
                     f'width:{wf:.4f}in; height:{hf:.4f}in;">')

    for x_, y_, inner, style in ftype:
        A(x_, y_, inner, "m", style)
    parts.append(f'<div class="abs" style="left:{fx:.4f}in; top:{rule_y - 1.1 / 72:.4f}in; width:46pt; height:2.2pt; '
                 f'background:{accent};"></div>')

    # ---- spine (skipped for e-book panels)
    spine_info = None
    if fmt == "print":
        sw = geo.spine
        blk_h, blk_w = 0.60, sw - 2 * 0.15
        parts.append(f'<div class="abs" style="left:{geo.spine_x0 + 0.15:.4f}in; top:{SPINE_END:.4f}in; width:{blk_w:.4f}in; '
                     f'height:{blk_h}in; background:{mark};"></div>')
        num = vid
        A(geo.spine_x0 + sw / 2 - text_w("ExtraBold", 20, num) / 2, SPINE_END + blk_h / 2 - 20 * 1.219 / 72 / 2,
          num, "m", "font-weight:800; font-size:20pt; color:#ffffff;")
        authors = v["authors"]
        author = authors[0].upper() if len(authors) == 1 else "  ·  ".join(a.split()[-1].upper() for a in authors)
        a_pt, a_tr = 10.5, 0.8
        a_len = text_w("Medium", a_pt, author, a_tr)
        t_start = SPINE_END + blk_h + 0.35
        t_end_max = HEIGHT - SPINE_END - a_len - 0.6      # >= 0.6 in visible gap before the author
        l1, l2 = split_two(title_full.upper().split())
        t_pt = 17.0
        while max(text_w("ExtraBold", t_pt, l1, 0.6), text_w("ExtraBold", t_pt, l2, 0.6)) > t_end_max - t_start:
            t_pt -= 0.25
        t_len = max(text_w("ExtraBold", t_pt, l1, 0.6), text_w("ExtraBold", t_pt, l2, 0.6))
        lh = t_pt * 1.16 / 72

        def rot(top_in: float, length: float, inner: str, across: float):
            x_right = geo.spine_x0 + sw / 2 + across / 2
            parts.append(f'<div class="abs m" style="left:{x_right:.4f}in; top:{top_in:.4f}in; width:{length:.4f}in; '
                         f'height:{across:.4f}in; transform-origin: 0 0; transform: rotate(90deg);">{inner}</div>')
        rot(t_start, t_len + 0.05,
            f'<div style="line-height:{lh:.4f}in; font-weight:800; font-size:{t_pt:.2f}pt; letter-spacing:0.6pt; '
            f'color:{th["ink"]};">{html.escape(l1)}<br>{html.escape(l2)}</div>', 2 * lh)
        a_top = HEIGHT - SPINE_END - a_len
        rot(a_top, a_len + 0.05,
            f'<div style="line-height:{14 / 72:.4f}in; font-weight:500; font-size:{a_pt}pt; letter-spacing:{a_tr}pt; '
            f'color:{th["grey"]};">{html.escape(author)}</div>', 14 / 72)
        spine_info = dict(title=(l1, l2, t_pt), author=author)

    # ---- back cover: the book's own back-cover copy
    tag = "MANUEL LIBRE · CC BY 4.0" if lang == "fr" else "OPEN TEXTBOOK · CC BY 4.0"
    bx0, bx1 = 0.86, PANEL - 0.86
    body = "".join(f'<p class="copy">{t}</p>' for t in sp["back"])
    parts.append(f'<div class="abs back" style="left:{bx0}in; top:0.95in; width:{bx1 - bx0:.4f}in; white-space:normal;">'
                 f'<p class="m" style="font-weight:600; font-size:7.5pt; letter-spacing:0.8pt; color:{accent}; margin:0 0 6pt 0;">{tag}</p>'
                 f'<p class="m" style="font-weight:700; font-size:15pt; margin:0 0 14pt 0; color:{th["ink"]}; white-space:normal;">'
                 f'{html.escape(title_full)}</p>{body}</div>')
    foot_y = HEIGHT - 0.7
    series_line = f'{SER.t(SER.register()["series_name"], lang)} · {vid}'
    pub = SER.t(SER.register()["publisher"], lang)
    date = SER.t(v["date"], lang)
    A(bx0, foot_y - 0.05 - 3 * 8.5 * 1.5 / 72,
      f'<div style="font-size:8.5pt; line-height:1.5; color:{th["footer"]};">{html.escape(pub)}<br>'
      f'{html.escape(date)}<br>{html.escape(series_line)}</div>', "m")
    bc_w, bc_h = 37.29 / 25.4, 28.60 / 25.4              # EAN-13 at 100 % (make_barcodes.py)
    bc_x, bc_y = bx1 - bc_w, foot_y - bc_h
    if isbn:
        svg = HERE / f"isbn_{isbn.replace('-', '')}.svg"
        if not svg.is_file():
            import make_barcodes
            svg.write_text(make_barcodes.svg(isbn), encoding="utf-8")
        parts.append(f'<img class="abs" src="{svg.as_uri()}" style="left:{bc_x:.4f}in; top:{bc_y:.4f}in; '
                     f'width:{bc_w:.4f}in; height:{bc_h:.4f}in;">')
    else:
        label = "ISBN à attribuer<br>code-barres à ajouter" if lang == "fr" else "ISBN to be assigned<br>barcode to be added"
        parts.append(f'<div class="abs m" style="left:{bc_x:.4f}in; top:{bc_y:.4f}in; width:{bc_w:.4f}in; height:{bc_h:.4f}in; '
                     f'box-sizing:border-box; background:#ffffff; border:0.6pt dashed #8a8a8a; text-align:center; '
                     f'font-size:7pt; line-height:1.4; color:#6b6b6b; padding-top:{bc_h / 2 - 0.12:.3f}in; white-space:normal;">'
                     f'{label}</div>')

    doc = (f'<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><title>{html.escape(title_full)} cover</title>'
           f'<style>{css(geo, th)}</style></head><body>{"".join(parts)}</body></html>')
    if keep_html:
        out.with_suffix(".html").write_text(doc, encoding="utf-8")
    from weasyprint import HTML
    HTML(string=doc, base_url=str(HERE) + "/").write_pdf(out)
    set_boxes(out, geo)
    import fix_fonts                                     # clear the overlap flags Acrobat rejects
    fix_fonts.fix_pdfs([str(out)])
    art.unlink()
    return dict(isbn=isbn, title_pt=size, spine_type=spine_info, barcode=(bc_x, bc_y, bc_w, bc_h))


def panels(vid: str, lang: str, outdir: Path) -> tuple[Path, Path]:
    """E-book front and back covers (trim size, no bleed) cut from a paperback-style wrap with the
    e-book ISBN on the back. Returns (front.png, back.png)."""
    import fitz
    outdir.mkdir(parents=True, exist_ok=True)
    geo = Geo(spine=0.5, bleed=0.0, hinge=0.0)
    tmp = outdir / f"_panels_{vid}_{lang}.pdf"
    build(vid, lang, geo, PRINTERS[("ebook", "panels")], tmp, "ebook")
    pg = fitz.open(tmp)[0]
    zoom = DPI / 72
    outs = []
    for name, x0 in (("front", geo.front_x0), ("back", 0.0)):
        clip = fitz.Rect(x0 * 72, 0, (x0 + PANEL) * 72, HEIGHT * 72)
        pix = pg.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=clip, alpha=False)
        p = outdir / f"series_{name}_{lang}.png"
        pix.save(p)
        Image.open(p).save(p, dpi=(DPI, DPI))
        outs.append(p)
    tmp.unlink()
    return outs[0], outs[1]


def set_boxes(pdf: Path, geo: Geo) -> None:
    """MediaBox = CropBox = BleedBox = trim + bleed; TrimBox = trim; origin at the bleed corner."""
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import RectangleObject
    r = PdfReader(str(pdf))
    w = PdfWriter()
    b = geo.bleed * 72
    full = RectangleObject([0, 0, (geo.trim_w + 2 * geo.bleed) * 72, (HEIGHT + 2 * geo.bleed) * 72])
    trim = RectangleObject([b, b, b + geo.trim_w * 72, b + HEIGHT * 72])
    for p in r.pages:
        mb = p.mediabox
        if abs(float(mb.width) - float(full.width)) > 0.01 or abs(float(mb.height) - float(full.height)) > 0.01:
            raise SystemExit(f"unexpected page size {mb} (want {full})")
        dx, dy = float(mb.left), float(mb.bottom)
        if abs(dx) > 1e-6 or abs(dy) > 1e-6:             # WeasyPrint puts the origin at the trim corner
            from pypdf import Transformation
            p.add_transformation(Transformation().translate(-dx, -dy))
        p.mediabox = full
        p.cropbox = full
        p.bleedbox = full
        p.trimbox = trim
        if "/ArtBox" in p:
            del p["/ArtBox"]
        w.add_page(p)
    w.add_metadata(r.metadata or {})
    with open(pdf, "wb") as f:
        w.write(f)


def page_count(pdf: Path) -> int:
    from pypdf import PdfReader
    return len(PdfReader(str(pdf)).pages)




def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("book", help="series number, e.g. D1, O1, O2, O3")
    ap.add_argument("lang", choices=["en", "fr"])
    ap.add_argument("--panels", action="store_true", help="e-book front and back cover PNGs instead of a wrap")
    ap.add_argument("--printer", default="mixam")
    ap.add_argument("--format", default="hardcover", choices=["hardcover", "paperback"])
    ap.add_argument("--pdf", type=Path, help="final interior print PDF (page count is read from it)")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--spine", type=float, help="spine width in inches from the printer")
    g.add_argument("--spine-ref", help="P:W  printer spine W (in) for P pages; scaled linearly (estimate)")
    g.add_argument("--kdp-paper", choices=["white", "cream"], help="KDP paperback spine formula")
    ap.add_argument("--outdir", type=Path, default=None)
    ap.add_argument("--keep-html", action="store_true")
    ap.add_argument("--cream", action="store_true", help="the earlier cream ground instead of the series' dark ground")
    a = ap.parse_args(argv)
    if not a.cream:
        set_dark()
    v = SER.volume(a.book)
    if a.panels:
        outdir = a.outdir or (SP.book(a.book) / "cover")
        f, b = panels(a.book, a.lang, outdir)
        print(json.dumps(dict(front=str(f), back=str(b))))
        return
    if not a.pdf:
        raise SystemExit("--pdf (the interior print PDF) is needed for a wrap")
    prof = PRINTERS.get((a.printer, a.format))
    if prof is None:
        raise SystemExit(f"no profile for {a.printer} {a.format}; add one to PRINTERS from the printer's template")
    pages = page_count(a.pdf)
    if a.spine is not None:
        spine, how = a.spine, "printer figure"
    elif a.spine_ref:
        p_ref, w_ref = a.spine_ref.split(":")
        spine = round(float(w_ref) * pages / int(p_ref), 2)
        how = f"estimate: {w_ref} in at {p_ref} pp, scaled linearly"
    elif a.kdp_paper and a.format == "paperback":
        spine = pages * (0.002252 if a.kdp_paper == "white" else 0.0025)
        how = f"KDP paperback formula, {a.kdp_paper}"
    else:
        raise SystemExit("give --spine or --spine-ref (never guess a hardcover spine)")
    geo = Geo(spine=spine, bleed=prof["bleed"], hinge=prof["hinge"])
    fmtname = f"{a.format}_{geo.trim_w:.2f}x{HEIGHT}" + (f"_wrap{geo.bleed:g}" if a.format == "hardcover" else "")
    out = (a.outdir or SP.PDF) / f"{v['pdf'][a.lang]}_cover_{a.printer}_{fmtname}.pdf"
    info = build(a.book, a.lang, geo, prof, out, "print", a.keep_html)
    print(json.dumps(dict(out=str(out), pages=pages, spine=spine, spine_source=how, trim_w=round(geo.trim_w, 4),
                          trim_h=HEIGHT, bleed=geo.bleed, hinge=geo.hinge, **info), default=str))


if __name__ == "__main__":
    main()
