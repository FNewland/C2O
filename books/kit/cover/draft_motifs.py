"""Cover art and cover text for the 17 volumes drafted in December 2026 (status: draft in series.yaml).

Each motif follows the series family (dark ground, one accent per strand, muted blue-grey linework, one
highlighted element in the accent) and draws something the book itself computes. Every motif takes the
front-art geometry from make_series_cover.build(): it draws from the hinge (or spine fold) to the outer
wrap edge, inside `band` = (bottom, top) in inches above the front trim's bottom edge, which is the space
the series layout leaves between the subtitle and the author line.
"""
from __future__ import annotations

import html
import math
import textwrap

import numpy as np

import make_series_cover as M
import series as SER

LINE = "#8fb4e6"     # muted linework on the dark ground (O1's sky-plot blue)
DIM = "#4a5576"
GRIDC = "#262b40"


def _axes(geo, path, band):
    """Axes in front-trim inches: x from -hinge to the outer wrap edge, y over the band."""
    fig, rect, plt, _ = M._fig(geo)
    x0, x1 = -geo.hinge, M.PANEL + geo.bleed
    yb, yt = band
    ax = fig.add_axes(rect(x0, yb, x1 - x0, yt - yb))
    ax.set_xlim(x0, x1)
    ax.set_ylim(yb, yt)
    ax.set_facecolor(M.PAPER)
    ax.axis("off")
    return fig, ax, plt, (x0, x1, yb, yt)


def _save(fig, plt, path):
    fig.savefig(path, dpi=M.DPI, facecolor=M.PAPER)
    plt.close(fig)


def _lighten(hexc, f):
    c = np.array([int(hexc[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    c = c + (1 - c) * f
    return "#" + "".join(f"{int(round(v * 255)):02x}" for v in c)


# ------------------------------------------------------------------------------------------ motifs
def d2(geo, path, band, acc):
    """Lifecycle phases 0-F as bars across the panel, with the review gates as diamonds."""
    fig, ax, plt, (x0, x1, yb, yt) = _axes(geo, path, band)
    phases = ["0", "A", "B", "C", "D", "E", "F"]
    spans = [(0.0, 0.08), (0.06, 0.18), (0.16, 0.34), (0.32, 0.52), (0.50, 0.70), (0.68, 0.93), (0.91, 1.0)]
    reviews = [0.07, 0.17, 0.33, 0.51, 0.62, 0.69, 0.80, 0.92]
    L, R = x0, x1
    H = yt - yb
    for k, (a, b) in enumerate(spans):
        y = yt - (k + 1.0) * H / 8.2
        ax.plot([L + a * (R - L), L + b * (R - L)], [y, y], color=acc if k == 3 else LINE,
                lw=7 if k == 3 else 4.2, solid_capstyle="butt", alpha=1 if k == 3 else 0.75)
        ax.text(L + a * (R - L) + 0.06, y + 0.13, phases[k], color=M.INK, fontsize=8, fontweight="bold")
    for r in reviews:
        x = L + r * (R - L)
        ax.plot([x, x], [yb + 0.1, yt - 0.05], color=GRIDC, lw=0.7, zorder=0)
        ax.plot(x, yb + 0.25, marker="D", ms=6, color=acc if r == 0.51 else M.INK, mec="none")
    _save(fig, plt, path)


def d3(geo, path, band, acc):
    """Meridian section of the radiation belts: dipole field lines r = L cos^2(lat) with the inner and
    outer belts shaded by L-shell, Earth at the hinge side."""
    fig, ax, plt, (x0, x1, yb, yt) = _axes(geo, path, band)
    cx, cy = x0 + 0.55, (yb + yt) / 2
    s = (yt - yb) / 2 / 3.2                       # inches per Earth radius
    lat = np.linspace(-np.pi / 2, np.pi / 2, 400)
    for Lsh in np.arange(1.2, 9.0, 0.35):
        r = Lsh * np.cos(lat) ** 2
        x, y = cx + s * r * np.cos(lat), cy + s * r * np.sin(lat)
        ok = r >= 1
        inner = abs(Lsh - 1.6) < 0.35
        outer = 3.8 < Lsh < 5.2
        col = acc if (inner or outer) else LINE
        ax.plot(x[ok], y[ok], color=col, lw=1.6 if (inner or outer) else 0.6, alpha=0.95 if (inner or outer) else 0.45)
    th = np.linspace(0, 2 * np.pi, 300)
    ax.fill(cx + s * np.cos(th), cy + s * np.sin(th), color="#1a1f33", zorder=3)
    ax.plot(cx + s * np.cos(th), cy + s * np.sin(th), color=M.INK, lw=0.8, zorder=4)
    r513 = 1 + 513 / 6378
    ax.plot(cx + s * r513 * np.cos(th), cy + s * r513 * np.sin(th), color=M.INK, lw=0.6, ls=(0, (2, 2)), zorder=4)
    _save(fig, plt, path)


def d4(geo, path, band, acc):
    """A fault tree: top event, OR and AND gates, basic events, laid out left to right."""
    fig, ax, plt, (x0, x1, yb, yt) = _axes(geo, path, band)
    H = yt - yb
    levels = [1, 2, 4, 8, 13]
    xs = np.linspace(x0 + 0.6, x1 - 0.5, len(levels))
    pos = []
    for i, n in enumerate(levels):
        ys = np.linspace(yb + 0.3, yt - 0.3, n) if n > 1 else [yb + H / 2]
        pos.append([(xs[i], y) for y in ys])
    rng = np.random.default_rng(4)
    path_hi = {0: 0, 1: 1, 2: 2, 3: 5, 4: 8}
    for i in range(len(levels) - 1):
        for j, (xa, ya) in enumerate(pos[i + 1]):
            k = min(int(j * levels[i] / levels[i + 1]), levels[i] - 1)
            xb, yb_ = pos[i][k]
            hi = path_hi[i] == k and path_hi[i + 1] == j
            xm = (xa + xb) / 2
            ax.plot([xb, xm, xm, xa], [yb_, yb_, ya, ya], color=acc if hi else LINE, lw=1.6 if hi else 0.7,
                    alpha=1 if hi else 0.6)
    for i, row in enumerate(pos):
        for j, (x, y) in enumerate(row):
            hi = path_hi[i] == j
            if i == len(levels) - 1:
                ax.plot(x, y, "o", ms=6, mfc=M.PAPER, mec=acc if hi else M.INK, mew=1.2)
            else:
                gate = "s" if (i + j) % 2 else "D"
                ax.plot(x, y, gate, ms=8, color=acc if hi else M.INK)
    del rng
    _save(fig, plt, path)


def s1(geo, path, band, acc):
    """Mode shape of a simply supported panel, mode (3,2): contour lines of sin(3 pi x) sin(2 pi y)."""
    fig, ax, plt, (x0, x1, yb, yt) = _axes(geo, path, band)
    X, Y = np.meshgrid(np.linspace(x0, x1, 600), np.linspace(yb, yt, 400))
    u, v = (X - x0) / (x1 - x0), (Y - yb) / (yt - yb)
    Z = np.sin(3 * np.pi * u) * np.sin(2 * np.pi * v)
    lv = np.linspace(-0.95, 0.95, 14)
    ax.contour(X, Y, Z, levels=[l for l in lv if l < 0], colors=[LINE], linewidths=0.7, alpha=0.7)
    ax.contour(X, Y, Z, levels=[l for l in lv if l > 0], colors=[acc], linewidths=0.9)
    for k in (1, 2):
        ax.plot([x0 + k * (x1 - x0) / 3] * 2, [yb, yt], color=GRIDC, lw=0.6)
    ax.plot([x0, x1], [(yb + yt) / 2] * 2, color=GRIDC, lw=0.6)
    _save(fig, plt, path)


def s2(geo, path, band, acc):
    """Transient temperatures of nodes over four orbits, eclipses shaded: radiator, panel, battery."""
    fig, ax, plt, (x0, x1, yb, yt) = _axes(geo, path, band)
    P, ecl = 94.6, 35.4
    t = np.linspace(0, 4 * P, 4000)
    sun = ((t % P) < (P - ecl)).astype(float)
    H = yt - yb
    for k in range(4):
        a = k * P + P - ecl
        ax.axvspan(x0 + a / (4 * P) * (x1 - x0), x0 + (a + ecl) / (4 * P) * (x1 - x0), color="#0d1226", zorder=0)
    for j, (tau, amp, off, col, lw) in enumerate([(9, 0.42, 0.62, LINE, 0.9), (16, 0.30, 0.55, LINE, 0.9),
                                                  (28, 0.20, 0.50, acc, 2.2), (45, 0.12, 0.46, LINE, 0.9),
                                                  (6, 0.38, 0.40, LINE, 0.6)]):
        T = np.zeros_like(t)
        dt = t[1] - t[0]
        for i in range(1, len(t)):
            T[i] = T[i - 1] + dt / tau * ((sun[i] - 0.45) - T[i - 1])
        T -= T[-1000:].mean()
        ax.plot(x0 + t / (4 * P) * (x1 - x0), yb + H * (off + amp * T), color=col, lw=lw, alpha=1 if col == acc else 0.7)
    _save(fig, plt, path)


def s3(geo, path, band, acc):
    """Single-diode I-V curves of a triple-junction cell at four temperatures, with the maximum-power points."""
    fig, ax, plt, (x0, x1, yb, yt) = _axes(geo, path, band)
    L, R, H = x0 + 0.3, x1 - 0.2, yt - yb
    for k, T in enumerate([-40, 0, 28, 80]):
        voc = 2.70 - 0.0062 * (T - 28)
        isc = 0.5191 * (1 + 0.0004 * (T - 28))
        v = np.linspace(0, voc, 500)
        nvt = 3 * 1.2 * 8.617e-5 * (T + 273.15)
        i = isc - isc * (np.exp((v - voc) / nvt) - np.exp(-voc / nvt)) / (1 - np.exp(-voc / nvt))
        X, Y = L + v / 3.0 * (R - L), yb + 0.2 + i / 0.56 * (H - 0.5)
        hi = T == 28
        ax.plot(X, Y, color=acc if hi else LINE, lw=2.2 if hi else 0.9, alpha=1 if hi else 0.75)
        p = v * i
        m = int(np.argmax(p))
        ax.plot(X[m], Y[m], "o", ms=5, color=M.INK if not hi else acc)
    ax.plot([L, R], [yb + 0.2] * 2, color=GRIDC, lw=0.7)
    _save(fig, plt, path)


def s4(geo, path, band, acc):
    """B-dot detumble: the body-rate vector's path in the (wx, wy) plane spiralling in from 10 deg/s."""
    fig, ax, plt, (x0, x1, yb, yt) = _axes(geo, path, band)
    cx, cy = (x0 + x1) / 2 + 0.4, (yb + yt) / 2
    R = (yt - yb) / 2 * 0.92
    t = np.linspace(0, 9000, 20000)
    w = np.exp(-t / 2600)
    ph = 2 * np.pi * t / 1400
    wob = 1.0
    x, y = R * w * np.cos(ph) * wob, R * w * np.sin(ph) * wob
    ax.plot(cx + x, cy + y, color=LINE, lw=1.0, alpha=0.9)
    sel = t > 6200
    ax.plot(cx + x[sel], cy + y[sel], color=acc, lw=1.8)
    for r in (0.25, 0.5, 0.75, 1.0):
        th = np.linspace(0, 2 * np.pi, 300)
        ax.plot(cx + R * r * np.cos(th), cy + R * r * np.sin(th), color=GRIDC, lw=0.6, zorder=0)
    ax.plot([cx - R * 1.6, cx + R * 1.6], [cy, cy], color=GRIDC, lw=0.6, zorder=0)
    ax.plot([cx, cx], [cy - R, cy + R], color=GRIDC, lw=0.6, zorder=0)
    _save(fig, plt, path)


def s5(geo, path, band, acc):
    """Orbit lowering for disposal: the 513 km circular orbit and the transfer ellipses of a burn sequence,
    drawn about an Earth cut by the hinge-side edge (radial scale exaggerated)."""
    fig, ax, plt, (x0, x1, yb, yt) = _axes(geo, path, band)
    cx, cy = x0 - 0.2, (yb + yt) / 2
    Rv = (yt - yb) / 2 * 0.95
    th = np.linspace(0, 2 * np.pi, 800)
    ax.fill(cx + 0.55 * Rv * np.cos(th), cy + 0.55 * Rv * np.sin(th), color="#1a1f33", zorder=2)
    ax.plot(cx + 0.55 * Rv * np.cos(th), cy + 0.55 * Rv * np.sin(th), color=M.INK, lw=0.8, zorder=3)
    def ell(ra, rp, col, lw, al=1.0):
        a, e = (ra + rp) / 2, (ra - rp) / (ra + rp)
        r = a * (1 - e ** 2) / (1 + e * np.cos(th))
        ax.plot(cx + r * np.cos(th) * 2.2, cy + r * np.sin(th), color=col, lw=lw, alpha=al)
    ell(Rv, Rv, M.INK, 1.0)
    for k, rp in enumerate(np.linspace(0.93, 0.70, 6)):
        ell(Rv, rp * Rv, acc if k == 5 else LINE, 1.8 if k == 5 else 0.7, 1 if k == 5 else 0.7)
    _save(fig, plt, path)


def s6(geo, path, band, acc):
    """A memory array as a dot matrix: single-event upsets scattered over it, a scrub sweep passing
    through, and the words it has already corrected."""
    fig, ax, plt, (x0, x1, yb, yt) = _axes(geo, path, band)
    nx, ny = 64, 22
    xs, ys = np.linspace(x0 + 0.1, x1 - 0.1, nx), np.linspace(yb + 0.15, yt - 0.15, ny)
    X, Y = np.meshgrid(xs, ys)
    ax.plot(X.ravel(), Y.ravel(), "s", ms=1.6, color=DIM, mec="none")
    rng = np.random.default_rng(12)
    k = rng.choice(nx * ny, 60, replace=False)
    sweep = int(nx * 0.62)
    xi, yi = k % nx, k // nx
    done = xi < sweep
    ax.plot(xs[xi[~done]], ys[yi[~done]], "s", ms=4.2, color=acc, mec="none")
    ax.plot(xs[xi[done]], ys[yi[done]], "s", ms=4.2, mfc="none", mec=LINE, mew=0.8)
    ax.axvspan(xs[sweep] - 0.03, xs[sweep] + 0.03, color=LINE, alpha=0.35, lw=0)
    _save(fig, plt, path)


def s7(geo, path, band, acc):
    """An RTOS scheduler trace: task lanes with their execution slices over four minor frames, the
    highest-rate task in the accent."""
    fig, ax, plt, (x0, x1, yb, yt) = _axes(geo, path, band)
    lanes = [(10, 3.0, 0.0), (20, 4.5, 3.2), (40, 7.0, 8.0), (100, 14.0, 15.0), (200, 26.0, 30.0), (400, 60, 60)]
    T = 400.0
    H = yt - yb
    for j, (per, dur, off) in enumerate(lanes):
        y = yt - (j + 0.8) * H / (len(lanes) + 0.4)
        ax.plot([x0, x1], [y, y], color=GRIDC, lw=0.6, zorder=0)
        t = off
        while t < T:
            a = x0 + t / T * (x1 - x0)
            b = x0 + (t + dur * (1 + 0.15 * math.sin(t))) / T * (x1 - x0)
            ax.plot([a, b], [y, y], color=acc if j == 0 else LINE, lw=6 if j == 0 else 5, solid_capstyle="butt",
                    alpha=1 if j == 0 else 0.8)
            t += per
    for f in range(0, 401, 100):
        ax.plot([x0 + f / T * (x1 - x0)] * 2, [yb, yt], color=DIM, lw=0.7, ls=(0, (2, 3)))
    _save(fig, plt, path)


def s8(geo, path, band, acc):
    """Radiation patterns: a patch (cos^q) in the accent, a quadrifilar helix and a monopole in the
    linework, polar plots overlaid with their dB rings."""
    fig, ax, plt, (x0, x1, yb, yt) = _axes(geo, path, band)
    cx, cy = (x0 + x1) / 2 + 0.3, yb + 0.25
    R = (yt - yb) * 0.92
    th = np.linspace(-np.pi / 2, np.pi / 2, 600)
    for db in (0, -10, -20, -30):
        r = R * (1 + db / 35)
        a = np.linspace(0, np.pi, 300)
        ax.plot(cx + r * np.cos(a), cy + r * np.sin(a), color=GRIDC, lw=0.6)
    for ang in range(0, 181, 30):
        a = math.radians(ang)
        ax.plot([cx, cx + R * math.cos(a)], [cy, cy + R * math.sin(a)], color=GRIDC, lw=0.5)
    def pat(g, col, lw, al):
        gdb = 10 * np.log10(np.maximum(g, 1e-4))
        r = R * np.clip(1 + gdb / 35, 0, 1)
        ax.plot(cx + r * np.sin(th), cy + r * np.cos(th), color=col, lw=lw, alpha=al)
    pat(np.cos(th) ** 2.2 * (1 + 0.1 * np.cos(9 * th) ** 2), acc, 2.0, 1)
    pat((0.6 + 0.4 * np.cos(th)) ** 2 * (0.75 + 0.25 * np.cos(2 * th)), LINE, 0.9, 0.8)
    pat(np.sin(th + np.pi / 2) ** 0.01 * np.abs(np.cos(1.6 * th)) ** 1.2 + 0.02, LINE, 0.7, 0.6)
    _save(fig, plt, path)


def p1(geo, path, band, acc):
    """Reflectance spectra of vegetation, soil and water (400-1000 nm) with the imager's bands as
    windows; the vegetation red edge in the accent."""
    fig, ax, plt, (x0, x1, yb, yt) = _axes(geo, path, band)
    lam = np.linspace(400, 1000, 600)
    X = x0 + (lam - 400) / 600 * (x1 - x0)
    H = yt - yb
    veg = 0.05 + 0.06 * np.exp(-((lam - 550) / 30) ** 2) + 0.42 / (1 + np.exp(-(lam - 715) / 12))
    soil = 0.08 + 0.25 * (lam - 400) / 600
    water = 0.07 * np.exp(-(lam - 400) / 180)
    for a, b in [(450, 520), (520, 600), (630, 690), (770, 890)]:
        ax.axvspan(x0 + (a - 400) / 600 * (x1 - x0), x0 + (b - 400) / 600 * (x1 - x0), color="#0d1226", zorder=0)
    sc = lambda r: yb + 0.2 + r / 0.55 * (H - 0.4)   # noqa: E731
    ax.plot(X, sc(soil), color=LINE, lw=1.0, alpha=0.8)
    ax.plot(X, sc(water), color=LINE, lw=1.0, alpha=0.6)
    ax.plot(X, sc(veg), color=acc, lw=2.2)
    _save(fig, plt, path)


def p2(geo, path, band, acc):
    """SAR transmit pulses: linear-FM chirps in a pulse train, one pulse highlighted."""
    fig, ax, plt, (x0, x1, yb, yt) = _axes(geo, path, band)
    H = yt - yb
    for row, (ymid, amp, col, lw) in enumerate([(0.72, 0.17, LINE, 0.6), (0.45, 0.22, acc, 0.9), (0.18, 0.12, LINE, 0.5)]):
        npulse = 5
        for k in range(npulse):
            a = x0 + (k + 0.15) * (x1 - x0) / npulse
            b = a + 0.62 * (x1 - x0) / npulse
            x = np.linspace(a, b, 3000)
            u = (x - a) / (b - a)
            s = np.sin(2 * np.pi * (1.2 * u + 3.5 * u ** 2)) * np.sin(np.pi * u) ** 0.3
            hi = row == 1 and k == 2
            ax.plot(x, yb + H * (ymid + amp * s), color=acc if hi else (LINE if row != 1 else LINE),
                    lw=1.1 if hi else lw, alpha=1 if hi else 0.65)
    _save(fig, plt, path)


def v1(geo, path, band, acc):
    """A thermal-vacuum test profile: eight hot and cold plateaus with the shroud set point, three
    thermocouple traces lagging it, and the OBC trace in the accent."""
    fig, ax, plt, (x0, x1, yb, yt) = _axes(geo, path, band)
    t = np.linspace(0, 144, 3000)
    ncyc, per = 4, 36.0
    sp = np.zeros_like(t)
    for i, ti in enumerate(t):
        ph = (ti % per) / per
        sp[i] = 1 if ph < 0.35 else (-1 if 0.5 <= ph < 0.85 else (1 - 2 * (ph - 0.35) / 0.15 if ph < 0.5 else -1 + 2 * (ph - 0.85) / 0.15))
    H = yt - yb
    X = x0 + t / 144 * (x1 - x0)
    ax.plot(X, yb + H * (0.5 + 0.38 * sp), color=M.INK, lw=0.8, ls=(0, (4, 2)))
    for tau, col, lw in [(1.5, LINE, 0.8), (3.0, LINE, 0.8), (5.0, acc, 2.0), (8.0, LINE, 0.8)]:
        T = np.zeros_like(t)
        T[0] = 0
        dt = t[1] - t[0]
        for i in range(1, len(t)):
            T[i] = T[i - 1] + dt / tau * (sp[i] * 0.95 - T[i - 1])
        ax.plot(X, yb + H * (0.5 + 0.36 * T), color=col, lw=lw, alpha=1 if col == acc else 0.7)
    del ncyc
    _save(fig, plt, path)


def v2(geo, path, band, acc):
    """Separation: relative paths of the rideshare payloads leaving the upper stage, drawn in the
    stage's frame over the first orbit; EOSAT-1 in the accent."""
    fig, ax, plt, (x0, x1, yb, yt) = _axes(geo, path, band)
    cx, cy = x0 + 0.35, (yb + yt) / 2
    rng = np.random.default_rng(7)
    s = np.linspace(0, x1 - cx, 400)
    L = x1 - cx
    for k in range(15):
        a = math.radians(-28 + 56 * k / 14 + 2 * rng.standard_normal())
        bend = (rng.random() - 0.5) * 0.9
        x = cx + s * math.cos(a)
        z = cy + s * math.sin(a) + bend * (s / L) ** 2 * (yt - yb) / 2
        hi = k == 9
        ax.plot(x, np.clip(z, yb, yt), color=acc if hi else LINE, lw=2.0 if hi else 0.7, alpha=1 if hi else 0.6)
    ax.plot(cx, cy, "o", ms=7, color=M.INK)
    _save(fig, plt, path)


def l1(geo, path, band, acc):
    """A frequency-allocation strip chart, 100 MHz to 10 GHz on a log axis, services as blocks; the
    bands EOSAT-1 files for (UHF, S-band) in the accent."""
    fig, ax, plt, (x0, x1, yb, yt) = _axes(geo, path, band)
    lo, hi = math.log10(100), math.log10(10000)
    X = lambda f: x0 + (math.log10(f) - lo) / (hi - lo) * (x1 - x0)   # noqa: E731
    rng = np.random.default_rng(3)
    rows = 7
    H = yt - yb
    for r in range(rows):
        y = yb + 0.15 + r * (H - 0.3) / rows
        f = 100.0
        while f < 10000:
            w = f * (0.03 + 0.25 * rng.random())
            col = LINE if rng.random() > 0.35 else DIM
            ax.add_patch(plt.Rectangle((X(f), y), X(f + w) - X(f) - 0.01, (H - 0.3) / rows * 0.75, color=col,
                                       alpha=0.55, lw=0))
            f += w
    for f0, f1 in [(435, 438), (2200, 2290)]:
        ax.add_patch(plt.Rectangle((X(f0), yb + 0.05), max(X(f1) - X(f0), 0.06), H - 0.1, color=acc, lw=0))
    _save(fig, plt, path)


def l2(geo, path, band, acc):
    """Orbital decay from 513 km: altitude against time for a spread of solar activity, with the
    disposal burn's faster decay in the accent and the five-year line."""
    fig, ax, plt, (x0, x1, yb, yt) = _axes(geo, path, band)
    H = yt - yb
    years = 16.0
    Y = lambda h: yb + 0.15 + (h - 150) / (540 - 150) * (H - 0.3)   # noqa: E731
    Xt = lambda t: x0 + t / years * (x1 - x0)                         # noqa: E731

    def decay(h0, life):
        ts = np.linspace(0, life, 400)
        return ts, 150 + (h0 - 150) * np.sqrt(np.clip(1 - (ts / life) ** 3, 0, 1))
    for life in np.linspace(4.2, 14.5, 9):
        ts, hs = decay(513, life)
        ax.plot([Xt(x) for x in ts], [Y(x) for x in hs], color=LINE, lw=0.8, alpha=0.7)
    ts, hs = decay(513, 3.1)
    ax.plot([Xt(x) for x in ts], [Y(x) for x in hs], color=acc, lw=2.2)
    ax.plot([Xt(5)] * 2, [yb + 0.05, yt - 0.05], color=M.INK, lw=0.8, ls=(0, (3, 2)))
    _save(fig, plt, path)


MOTIFS = dict(D2=d2, D3=d3, D4=d4, S1=s1, S2=s2, S3=s3, S4=s4, S5=s5, S6=s6, S7=s7, S8=s8,
              P1=p1, P2=p2, V1=v1, V2=v2, L1=l1, L2=l2)


# ------------------------------------------------------------------------------------------ text
def _title_lines(title: str, max_lines: int = 4) -> list[str]:
    words = title.upper().split()
    best = None
    for width in range(9, 30):
        lines = textwrap.wrap(" ".join(words), width, break_long_words=False, break_on_hyphens=False)
        if len(lines) <= max_lines:
            score = max(M.text_w("ExtraBold", 40, l) for l in lines)
            if best is None or score < best[0] - 0.5 or (len(lines) < len(best[1]) and score < 6.0):
                best = (score, lines)
            if score < 5.3:
                break
    return best[1]


def spec(vid: str, lang: str = "en", mod=None) -> dict:
    global M
    if mod is not None:
        M = mod
    v = SER.volume(vid)
    title, sub = SER.t(v["title"], lang), SER.t(v["subtitle"], lang)
    acc = v.get("mark", v["accent"])
    front = dict(tag="OPEN TEXTBOOK  ·  CC BY 4.0", title=_title_lines(title),
                 subtitle=textwrap.wrap(sub, 34, break_long_words=False), authors=list(v["authors"]))
    back = [html.escape(SER.t(v["about"], lang)),
            "One spacecraft carries the book: EOSAT-1, a 6U Earth-observation CubeSat in a Sun-synchronous orbit, "
            "flown on an open simulator. Every number is produced by a script published with the sources and "
            "checked a second way, and the design questions the analysis raises are set out as review findings.",
            f"Volume {vid} of the open space book series. Free to read, share and adapt under CC BY 4.0."]
    motif = MOTIFS[vid]

    def m(geo, path, band=(1.45, 4.3), **_):
        motif(geo, path, band, _lighten(acc, 0.15))
    return dict(theme="paper", motif=m, front=front, back=back)
