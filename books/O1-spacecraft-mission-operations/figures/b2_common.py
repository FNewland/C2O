"""Shared helpers for the Book 2 (*Spacecraft Mission Operations*) figures.

Every figure script in this directory does

    from b2_common import *          # style, canvas, boxes, arrows, save, data
    fig, ax = canvas(height_in)
    ...
    save(fig, NAME)

House style is Book 1's, unchanged: `oer_style.apply_style()` (Montserrat with a
DejaVu Sans fallback for Greek and symbols, the Okabe-Ito palette) and the
`oer_diagram` drawing convention: every canvas is W = 5.3 in wide, which the book
prints at the 4.42 in text width (scale 0.834). Body text is 8.5 pt (prints at
7.1 pt); the smallest text allowed is 7.8 pt (prints at 6.5 pt).

`save()` writes figures/out/<name>.png (English) or <name>_fr.png
(FIG_LANG=fr) at 300 dpi WITHOUT a tight bounding box, so the printed scale is
exactly 4.42 / 5.3 for every figure. It then checks what was drawn:

* smallest printed text size (fails below 6.5 pt);
* text-on-text overlaps (any two drawn strings whose boxes intersect);
* text running out of the box it sits in (FancyBboxPatch / Rectangle / Polygon);
* text cut by the canvas edge.

The result goes to figures/out/checks/<name>[_fr].json and to stdout; any
problem is printed as "CHECK-FAIL" so make_all_b2.py can report it.

French: i18n_fig (Book 1) translates every Text as it is set when FIG_LANG=fr.
Its lookup tables are redirected here to figures/i18n_fr_b2.py (COMMON +
PER_FIGURE), so Book 1's own dictionary is not touched.
"""
from __future__ import annotations

import json
import math
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent                 # ops_book/figures
OPS = HERE.parent                                      # books/O1-spacecraft-mission-operations
ROOT = OPS.parents[1]                                  # repo root (c2o)
DOCS = ROOT / "design" / "docs"                        # shared assets
ASSETS = DOCS / "assets" / "figures"
CFG = ROOT / "sim" / "configs" / "eosat1"
OUT = HERE / "out"
CHECKS = OUT / "checks"

for p in (str(ASSETS), str(HERE), str(ROOT / "sim" / "packages" / "smo-common" / "src")):
    if p not in sys.path:
        sys.path.insert(0, p)

import matplotlib                                       # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt                         # noqa: E402
from matplotlib.patches import (FancyBboxPatch, Rectangle, Polygon, Circle,  # noqa: E402,F401
                                FancyArrowPatch, Ellipse, RegularPolygon, Wedge, PathPatch)
from matplotlib.text import Text                        # noqa: E402

import i18n_fig                                         # noqa: E402


def _b2_tables():
    import importlib
    mod = importlib.import_module("i18n_fr_b2")
    return mod.PER_FIGURE.get(i18n_fig.figure_name(), {}), mod.COMMON


i18n_fig._tables = _b2_tables                          # Book 2 dictionary, not Book 1's

from oer_style import apply_style, COLORS, SERIES      # noqa: E402,F401
import oer_diagram                                      # noqa: E402

apply_style()
FR = i18n_fig.FR
tr = i18n_fig.tr

# ------------------------------------------------------------------ geometry
W = oer_diagram.W            # 5.3 in drawing width -> 4.42 in printed
SCALE = 4.42 / W
FS = oer_diagram.FS          # 8.5 pt body (7.1 pt printed)
FS_HEAD = oer_diagram.FS_HEAD
FS_SMALL = 7.8               # 6.5 pt printed: the floor
MIN_PRINTED_PT = 6.5
DPI = 300

INK = COLORS["ink"]
GREY = COLORS["grey"]
GREY_L = COLORS["grey_light"]
BLUE = COLORS["accent"]
ORANGE = COLORS["accent_2"]
GREEN = COLORS["accent_3"]
PURPLE = COLORS["accent_4"]
GOLD = COLORS["accent_5"]
TEAL = COLORS["accent_6"]
BAND = COLORS["band"]
BAND2 = COLORS["band_2"]
# severity tints used by the cards (AUTHOR_DECISIONS 8-9): yellow / orange / red
SEV_Y = "#f6e7a6"
SEV_O = "#f4c7a1"
SEV_R = "#e8a3a3"
SEV_R_EDGE = "#a32020"


def canvas(height: float, width: float = W):
    """Blank inch-grid canvas (data units = inches, origin bottom-left)."""
    fig = plt.figure(figsize=(width, height))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.set_axis_off()
    ax.grid(False)
    return fig, ax


_fp_cache = {}


def tw(s: str, fs: float = FS, weight: str = "normal") -> float:
    """Rendered width (in) of s at fs pt, after translation (multi-line: widest line)."""
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    key = (fs, weight)
    if key not in _fp_cache:
        _fp_cache[key] = FontProperties(family=["Montserrat", "DejaVu Sans"], size=fs, weight=weight)
    t = tr(s) if s else ""
    best = 0.0
    for ln in t.split("\n"):
        if ln.strip():
            ext = TextPath((0, 0), ln, prop=_fp_cache[key]).get_extents()
            best = max(best, ext.x1 / 72.0)
    return best


def th(s: str, fs: float = FS, ls: float = 1.2) -> float:
    """Approximate rendered height (in) of s (after translation)."""
    n = (tr(s) if s else "").count("\n") + 1
    # fitted to Montserrat window extents in matplotlib 3.x
    return (fs / 72.0) * (1.463 + (n - 1) * (2.46 * ls - 1.49))


def nl(s: str) -> int:
    """Rendered line count of s (French when FIG_LANG=fr)."""
    return oer_diagram.nlines(s)


def box(ax, x, y, w, h, text="", *, face="white", edge=BLUE, lw=1.1, dashed=False,
        fs=FS, weight="normal", color=INK, ha="center", z=2, style="round", ls=None,
        italic=False, pad=0.06, va="center"):
    """Box with lower-left (x, y), size (w, h) in inches, and centred text."""
    if style == "round":
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.05",
                                    facecolor=face, edgecolor=edge, lw=lw,
                                    linestyle=ls or ("--" if dashed else "-"), zorder=z))
    else:
        ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge, lw=lw,
                               linestyle=ls or ("--" if dashed else "-"), zorder=z))
    if text:
        tx = x + w / 2 if ha == "center" else (x + pad if ha == "left" else x + w - pad)
        ty = y + h / 2 if va == "center" else (y + h - pad if va == "top" else y + pad)
        ax.text(tx, ty, text, ha=ha, va=va, fontsize=fs, fontweight=weight, color=color,
                zorder=z + 1, linespacing=1.2, style="italic" if italic else "normal")


class B:
    """Geometry of a drawn box: centre, size and edge midpoints."""
    def __init__(self, cx, cy, w, h):
        self.cx, self.cy, self.w, self.h = cx, cy, w, h
        self.l, self.r, self.b, self.t = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2

    @property
    def L(self): return (self.l, self.cy)
    @property
    def R(self): return (self.r, self.cy)
    @property
    def T(self): return (self.cx, self.t)
    @property
    def Bm(self): return (self.cx, self.b)


def cbox(ax, cx, cy, text, *, w=None, h=None, fs=FS_SMALL, padx=0.08, pady=0.06, minw=0.0, **kw):
    """Auto-sized box centred on (cx, cy); size from the (translated) text. Returns B."""
    ww = w if w is not None else max(tw(text, fs, kw.get("weight", "normal")) + 2 * padx, minw)
    hh = h if h is not None else th(text, fs) + 2 * pady
    box(ax, cx - ww / 2, cy - hh / 2, ww, hh, text, fs=fs, **kw)
    return B(cx, cy, ww, hh)


def label(ax, x, y, text, *, fs=FS, ha="center", va="center", color=INK, weight="normal",
          italic=False, rot=0, z=5, bg=None, ls=1.2):
    kw = {}
    if bg:
        kw["bbox"] = dict(boxstyle="square,pad=0.03", facecolor=bg, edgecolor="none")
    return ax.text(x, y, text, ha=ha, va=va, fontsize=fs, color=color, fontweight=weight,
                   style="italic" if italic else "normal", rotation=rot, zorder=z,
                   linespacing=ls, **kw)


def arrow(ax, p0, p1, *, color=GREY, lw=1.1, dashed=False, style="-|>", ms=8, rad=0.0, z=1.5,
          shrinkA=0, shrinkB=0):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=ms, color=color, lw=lw,
                                 linestyle="--" if dashed else "-", zorder=z,
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=shrinkA,
                                 shrinkB=shrinkB))


def line(ax, xs, ys, *, color=GREY, lw=1.1, dashed=False, z=1.5, ls=None):
    ax.plot(xs, ys, color=color, lw=lw, linestyle=ls or ("--" if dashed else "-"), zorder=z,
            solid_capstyle="butt")


def diamond(ax, cx, cy, w, h, text="", *, face=BAND, edge=BLUE, fs=FS, lw=1.1, z=2):
    ax.add_patch(Polygon([(cx - w / 2, cy), (cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2)],
                         closed=True, facecolor=face, edgecolor=edge, lw=lw, zorder=z))
    if text:
        ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, zorder=z + 1, linespacing=1.15)


def note_illustrative(ax, x, y, text="Illustrative schematic: not to scale", ha="left", va="bottom"):
    return label(ax, x, y, text, fs=FS_SMALL, ha=ha, va=va, color=GREY, italic=True)


# ------------------------------------------------------------------ data
# Console names as the book prints them (Chapter 4 prose names); the simulator's
# mcs/positions.yaml has the same seven positions (its attitude console label is
# "Flight Dynamics (FDYN)"; the book prints "Flight Dynamics (AOCS)" in prose and
# FDYN on cards, AUTHOR_DECISIONS 7/17).
CONSOLES = ["Flight Director", "FDIR / Systems", "Power & Thermal", "Flight Dynamics (AOCS)",
            "TT&C", "Payload Operations", "Propulsion"]


def check_consoles():
    pos = load_yaml("mcs/positions.yaml")["positions"]
    assert len(pos) == len(CONSOLES) == 7, "console count changed in mcs/positions.yaml"
    return pos

def load_yaml(rel: str):
    import yaml
    return yaml.safe_load((CFG / rel).read_text(encoding="utf-8"))


def load_numbers():
    return json.loads((OPS / "numbers.json").read_text(encoding="utf-8"))


def propagator(mask: float | None = None, stations: list[str] | None = None):
    """The repository's own SGP4 propagator on the orbit.yaml TLE, reset to t0."""
    from smo_common.orbit.propagator import OrbitPropagator, GroundStation
    orbit = load_yaml("orbit.yaml")
    gs = [GroundStation(name=g["name"], lat_deg=g["lat_deg"], lon_deg=g["lon_deg"],
                        alt_km=g["alt_km"],
                        min_elevation_deg=g["min_elevation_deg"] if mask is None else mask)
          for g in orbit["ground_stations"] if stations is None or g["name"] in stations]
    p = OrbitPropagator(orbit["tle_line1"], orbit["tle_line2"], ground_stations=gs,
                        earth_radius_km=orbit["earth_radius_km"])
    t0 = datetime.fromisoformat(orbit["t0_epoch"].replace("Z", "+00:00"))
    p.reset(t0)
    return p, t0, orbit


def iso(s: str) -> datetime:
    return datetime.fromisoformat(s)


def land_rings():
    """Natural Earth 110 m land (public domain), exterior rings, as in the
    simulator's own displays (shared/ui-viz/land110m.js)."""
    src = (ROOT / "shared" / "ui-viz" / "land110m.js").read_text(encoding="utf-8")
    body = src[src.index("[", src.index("export const LAND")):src.rindex("]") + 1]
    body = re.sub(r"//[^\n]*", "", body)
    body = re.sub(r",\s*]", "]", body)
    arr = json.loads(body)
    rings = []
    for r in arr:
        pts = list(zip(r[0::2], r[1::2]))
        rings.append(pts)
    return rings


# ------------------------------------------------------------------ save + checks
_drawn: list[Text] = []
_orig_draw = Text.draw


def _rec_draw(self, renderer):
    if self.get_visible() and self.get_text().strip():
        _drawn.append(self)
    return _orig_draw(self, renderer)


Text.draw = _rec_draw


def _box_patches(fig):
    out = []
    for ax in fig.axes:
        for p in ax.patches:
            if isinstance(p, (FancyBboxPatch, Rectangle, Polygon, Circle, Ellipse, RegularPolygon)) \
                    and p is not ax.patch and p.get_visible() and not getattr(p, "_no_contain", False):
                out.append(p)
    return out


def check(fig, name: str, allow_overlap: set | None = None) -> dict:
    """Draw once and audit the text. Returns the report dict."""
    allow_overlap = allow_overlap or set()
    _drawn.clear()
    fig.set_dpi(DPI)
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    fw, fh = fig.bbox.width, fig.bbox.height
    items = []
    seen = set()
    for t in _drawn:
        if id(t) in seen:
            continue
        seen.add(id(t))
        bb = t.get_window_extent(r)
        items.append((t, bb))
    problems = []
    sizes = [(t.get_fontsize() * SCALE, t.get_text()) for t, _ in items]
    minpt = min(sizes) if sizes else (99, "")
    if minpt[0] < MIN_PRINTED_PT - 1e-6:
        problems.append(f"small text {minpt[0]:.2f} pt: {minpt[1][:40]!r}")
    tol = 0.5
    for i in range(len(items)):
        ti, bi = items[i]
        for j in range(i + 1, len(items)):
            tj, bj = items[j]
            ix = min(bi.x1, bj.x1) - max(bi.x0, bj.x0)
            iy = min(bi.y1, bj.y1) - max(bi.y0, bj.y0)
            if ix > tol and iy > tol:
                key = (ti.get_text(), tj.get_text())
                if key in allow_overlap or key[::-1] in allow_overlap:
                    continue
                problems.append(f"overlap {ti.get_text()[:30]!r} / {tj.get_text()[:30]!r}")
    for t, b in items:
        if b.x0 < -0.5 or b.y0 < -0.5 or b.x1 > fw + 0.5 or b.y1 > fh + 0.5:
            problems.append(f"off canvas {t.get_text()[:40]!r}")
    # containment: text whose centre sits in a box must fit inside that box
    patches = []
    for p in _box_patches(fig):
        try:
            pb = p.get_window_extent(r)
        except Exception:
            continue
        patches.append((p, pb))
    for t, b in items:
        if getattr(t, "_no_contain", False):
            continue
        cx, cy = (b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2
        best = None
        for p, pb in patches:
            if pb.x0 <= cx <= pb.x1 and pb.y0 <= cy <= pb.y1:
                if best is None or pb.width * pb.height < best[1].width * best[1].height:
                    best = (p, pb)
        if best is not None:
            pb = best[1]
            if pb.width * pb.height > 0.6 * fw * fh:
                continue
            m = -4.0 if isinstance(best[0], (FancyBboxPatch, Rectangle)) else 1.0   # text must sit 4 px inside a box
            if b.x0 < pb.x0 - m or b.x1 > pb.x1 + m or b.y0 < pb.y0 - m or b.y1 > pb.y1 + m:
                problems.append(f"text out of box {t.get_text()[:40]!r}")
    # crossing: text that straddles the edge of a box it is not centred in
    for t, b in items:
        if getattr(t, "_no_contain", False):
            continue
        cx, cy = (b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2
        for p, pb in patches:
            if not isinstance(p, (FancyBboxPatch, Rectangle, Polygon)):
                continue
            if pb.width * pb.height > 0.6 * fw * fh:
                continue
            if pb.x0 <= cx <= pb.x1 and pb.y0 <= cy <= pb.y1:
                continue
            ix = min(b.x1, pb.x1) - max(b.x0, pb.x0)
            iy = min(b.y1, pb.y1) - max(b.y0, pb.y0)
            if ix > 3 and iy > 3:
                problems.append(f"text crosses a box {t.get_text()[:40]!r}")
                break
    rep = {"figure": name, "lang": "fr" if FR else "en", "width_in": fig.get_figwidth(),
           "printed_scale": round(SCALE * W / fig.get_figwidth(), 4) if fig.get_figwidth() else None,
           "min_printed_pt": round(minpt[0], 2), "min_text": minpt[1][:60],
           "n_text": len(items), "problems": problems}
    return rep


def save(fig, name: str, allow_overlap: set | None = None) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    CHECKS.mkdir(parents=True, exist_ok=True)
    assert abs(fig.get_figwidth() - W) < 1e-6, "Book 2 figures are drawn 5.3 in wide"
    rep = check(fig, name, allow_overlap)
    out = OUT / f"{name}{i18n_fig.SUFFIX}.png"
    fig.savefig(out, dpi=DPI)
    plt.close(fig)
    (CHECKS / f"{name}{i18n_fig.SUFFIX}.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1),
                                                         encoding="utf-8")
    status = "OK" if not rep["problems"] else "CHECK-FAIL"
    print(f"{status} {out.name}  min {rep['min_printed_pt']} pt printed  ({rep['n_text']} strings)")
    for p in rep["problems"]:
        print(f"CHECK-FAIL {name}{i18n_fig.SUFFIX}: {p}")
    return out




# ------------------------------------------------------------------ polar maps
def polar_xy(lat, lon, *, pole=1, rmax=90.0, R=1.0, cx=0.0, cy=0.0):
    """Azimuthal equidistant projection centred on the north (pole=1) or south
    (pole=-1) pole; colatitude rmax maps to radius R. Arrays accepted."""
    import numpy as np
    lat = np.asarray(lat, dtype=float)
    lon = np.asarray(lon, dtype=float)
    r = (90.0 - pole * lat) / rmax * R
    th = np.radians(lon)
    x = cx + r * np.sin(th) * (1 if pole == 1 else 1)
    y = cy - r * np.cos(th) * (1 if pole == 1 else -1)
    return x, y


def footprint_deg(alt_km: float, mask_deg: float, re_km: float = 6371.0) -> float:
    """Earth central angle (deg) of the visibility circle for a mask elevation."""
    import math
    e = math.radians(mask_deg)
    return math.degrees(math.acos(re_km * math.cos(e) / (re_km + alt_km)) - e)


def small_circle(lat0, lon0, lam_deg, n=181):
    """Points (lat, lon in deg) on the small circle of radius lam about (lat0, lon0)."""
    import numpy as np
    la0, lo0, d = np.radians(lat0), np.radians(lon0), np.radians(lam_deg)
    az = np.linspace(0, 2 * np.pi, n)
    la = np.arcsin(np.sin(la0) * np.cos(d) + np.cos(la0) * np.sin(d) * np.cos(az))
    lo = lo0 + np.arctan2(np.sin(az) * np.sin(d) * np.cos(la0), np.cos(d) - np.sin(la0) * np.sin(la))
    return np.degrees(la), (np.degrees(lo) + 540) % 360 - 180


def draw_polar_base(ax, *, pole=1, rmax=90.0, R=1.0, cx=0.0, cy=0.0, land=True, grid=(30, 60)):
    """Disc, land (Natural Earth 110 m, public domain), graticule."""
    import numpy as np
    c0 = Circle((cx, cy), R, facecolor="#f4f7fb", edgecolor=GREY, lw=0.8, zorder=0.2)
    c0._no_contain = True
    ax.add_patch(c0)
    if land:
        for ring in land_rings():
            la = np.array([p[1] for p in ring])
            lo = np.array([p[0] for p in ring])
            col = 90.0 - pole * la
            if np.all(col > rmax):
                continue
            # clip to the disc by clamping colatitude (keeps the polygon closed)
            la_c = np.where(col > rmax, pole * (90.0 - rmax), la)
            x, y = polar_xy(la_c, lo, pole=pole, rmax=rmax, R=R, cx=cx, cy=cy)
            pg = Polygon(np.column_stack([x, y]), closed=True, facecolor="#dcdcdc", edgecolor="#b5b5b5",
                         lw=0.3, zorder=0.4)
            pg._no_contain = True
            ax.add_patch(pg)
    for c in np.arange(grid[0], rmax + 0.1, grid[0]):
        cc = Circle((cx, cy), c / rmax * R, facecolor="none", edgecolor=GREY_L, lw=0.4, zorder=0.5)
        cc._no_contain = True
        ax.add_patch(cc)
    for lo in range(0, 360, grid[1]):
        x, y = polar_xy([pole * 90, pole * (90 - rmax)], [lo, lo], pole=pole, rmax=rmax, R=R, cx=cx, cy=cy)
        ax.plot(x, y, color=GREY_L, lw=0.4, zorder=0.5)
    disc = Circle((cx, cy), R, transform=ax.transData)
    return disc


def ground_track(hours: float, step_s: float = 30.0, start_offset_s: float = 0.0):
    """(t_s, lat, lon, in_eclipse) arrays from the repository propagator."""
    import numpy as np
    p, t0, _ = propagator()
    ts = np.arange(0, hours * 3600 + step_s, step_s) + start_offset_s
    la, lo, ec = [], [], []
    for t in ts:
        s = p.propagate_to(t0 + timedelta(seconds=float(t)))
        la.append(s.lat_deg)
        lo.append(s.lon_deg)
        ec.append(bool(s.in_eclipse))
    return ts, np.array(la), np.array(lo), np.array(ec), t0


def split_on_jumps(x, y, max_jump):
    """Break a polyline where consecutive points jump more than max_jump (inches)."""
    import numpy as np
    segs, cur = [], [0]
    for i in range(1, len(x)):
        if np.hypot(x[i] - x[i - 1], y[i] - y[i - 1]) > max_jump:
            segs.append(cur)
            cur = []
        cur.append(i)
    segs.append(cur)
    return segs


__all__ = [n for n in dir() if not n.startswith("_")]
