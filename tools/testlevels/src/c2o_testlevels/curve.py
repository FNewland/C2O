"""Break-point spectra joined by straight lines on log-log axes.

Every test-level table in GEVS, ECSS-E-ST-10-03 and the launch-provider user's
guides is a list of break points joined by straight lines on log-log axes:
random acceleration spectral densities (ASD, g^2/Hz), shock response spectra
(SRS, g peak) and sine sweep profiles (g 0-peak, with constant-displacement
segments that are also straight lines, slope 2, on log-log axes).

Between two break points (f1, p1) and (f2, p2) a curve is

    p(f) = p1 (f / f1)^n,    n = ln(p2/p1) / ln(f2/f1)

so the integral of p(f) f^k over a segment has the closed form

    p1 f1^(k+1) [(f2/f1)^m - 1] / m,    m = n + k + 1      (m != 0)
    p1 f1^(k+1) ln(f2/f1)                                  (m == 0)

which gives g_rms (k = 0), velocity (k = -2) and displacement (k = -4) rms
values without numerical quadrature. The envelope (or lower envelope) of
several curves is also exact: on each interval between the union of all break
points every curve is one straight line in log-log, so the crossings are found
in closed form and the envelope is again a break-point curve.

Internally a curve is a list of non-degenerate segments (f1 < f2). A step (two
values at one frequency) is a discontinuity between consecutive segments;
:meth:`Curve.points` writes it as two points at the same frequency. Values
outside the curve's band are zero.

Units: frequency in Hz (SI). ASD in g^2/Hz and SRS or sine levels in g, the
units every test standard prints; multiply by ``c2o_core.units.g0`` (or its
square) explicitly where SI is needed (TOOL_MAP principle 5).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Iterable, Sequence

import numpy as np

_LOG2 = math.log10(2.0)
_EPS = 1e-12

Seg = tuple[float, float, float, float]  # f1, p1, f2, p2


def segment_integral(f1: float, p1: float, f2: float, p2: float, k: float = 0.0) -> float:
    """Exact integral of p(f) f^k over one log-log straight segment."""
    if f2 <= f1:
        return 0.0
    n = math.log(p2 / p1) / math.log(f2 / f1)
    m = n + k + 1.0
    r = f2 / f1
    if abs(m) < 1e-12:
        return p1 * f1 ** (k + 1.0) * math.log(r)
    return p1 * f1 ** (k + 1.0) * (r ** m - 1.0) / m


def _slope(s: Seg) -> float:
    f1, p1, f2, p2 = s
    return math.log(p2 / p1) / math.log(f2 / f1)


def _eval(s: Seg, f: float) -> float:
    f1, p1, f2, p2 = s
    return p1 * (f / f1) ** _slope(s)


def _split(segs: list[Seg], cuts: Iterable[float]) -> list[Seg]:
    """Split segments at the given frequencies (cuts at ends are ignored)."""
    cuts = sorted(set(cuts))
    out: list[Seg] = []
    for s in segs:
        f1, p1, f2, p2 = s
        inner = [c for c in cuts if f1 * (1 + _EPS) < c < f2 * (1 - _EPS)]
        if not inner:
            out.append(s)
            continue
        fs = [f1] + inner + [f2]
        ps = [p1] + [_eval(s, c) for c in inner] + [p2]
        out.extend((fs[i], ps[i], fs[i + 1], ps[i + 1]) for i in range(len(fs) - 1))
    return out


def _merge(segs: list[Seg], rtol: float = 1e-9) -> list[Seg]:
    """Join consecutive collinear, continuous segments."""
    out: list[Seg] = []
    for s in segs:
        if out:
            a = out[-1]
            if (abs(a[2] - s[0]) <= _EPS * s[0] and abs(a[3] - s[1]) <= rtol * s[1]
                    and abs(_slope(a) - _slope(s)) <= 1e-9):
                out[-1] = (a[0], a[1], s[2], s[3])
                continue
        out.append(s)
    return out


@dataclass
class Curve:
    """A break-point curve, straight segments on log-log axes.

    ``power`` is True for power-like quantities (ASD: 1 dB = 10^(1/10)) and
    False for amplitude-like quantities (SRS, sine: 1 dB = 10^(1/20)).
    """
    segments: list[Seg]
    power: bool = True
    name: str = ""
    unit: str = ""
    source: str = ""
    meta: dict = field(default_factory=dict)

    # ------------------------------------------------------------ construction
    @classmethod
    def from_points(cls, points: Sequence[Sequence[float]], **kw) -> "Curve":
        pts = [(float(f), float(p)) for f, p in points]
        if len(pts) < 2:
            raise ValueError("a curve needs at least two break points")
        for i, (f, p) in enumerate(pts):
            if not (f > 0 and p > 0 and math.isfinite(f) and math.isfinite(p)):
                raise ValueError(f"break point {i} ({f}, {p}): frequency and level must be > 0")
            if i and f < pts[i - 1][0]:
                raise ValueError("break-point frequencies must not decrease")
        segs = [(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1])
                for i in range(len(pts) - 1) if pts[i + 1][0] > pts[i][0]]
        if not segs:
            raise ValueError("a curve needs a band of non-zero width")
        return cls(segs, **kw)

    @classmethod
    def from_slopes(cls, f0: float, p0: float,
                    segments: Sequence[Sequence], **kw) -> "Curve":
        """Build from a start point and segments ``(f_end, db_per_oct, level)``.

        Give exactly one of ``db_per_oct`` (slope) or ``level`` (end value) per
        segment, as the standards print them (for example GEVS Table 2.4-4:
        20 Hz 0.01, +3 dB/oct to 80 Hz, 0.04 to 500 Hz, -3 dB/oct to 2000 Hz).
        """
        power = kw.get("power", True)
        per_db = 10.0 if power else 20.0
        pts = [(float(f0), float(p0))]
        for seg in segments:
            f_end, db_oct, level = (list(seg) + [None, None])[:3]
            f_prev, p_prev = pts[-1]
            if (db_oct is None) == (level is None):
                raise ValueError("each segment needs exactly one of db_per_oct or level")
            if level is not None:
                pts.append((float(f_end), float(level)))
            else:
                n = float(db_oct) / (per_db * _LOG2)
                pts.append((float(f_end), p_prev * (float(f_end) / f_prev) ** n))
        return cls.from_points(pts, **kw)

    @classmethod
    def from_slopes_back(cls, f_flat_lo: float, level: float, f_flat_hi: float,
                         f_lo: float, f_hi: float, db_up: float, db_down: float, **kw) -> "Curve":
        """Flat plateau with a rising slope below it and a falling slope above it.

        The usual shape of GEVS and NASA-STD-7001 spectra, defined from the
        plateau: ``f_lo`` to ``f_flat_lo`` at ``db_up`` dB/oct, plateau
        ``level`` from ``f_flat_lo`` to ``f_flat_hi``, then ``db_down`` dB/oct
        to ``f_hi``.
        """
        per_db = 10.0 if kw.get("power", True) else 20.0
        nu, nd = db_up / (per_db * _LOG2), db_down / (per_db * _LOG2)
        pts = [(f_lo, level * (f_lo / f_flat_lo) ** nu), (f_flat_lo, level),
               (f_flat_hi, level), (f_hi, level * (f_hi / f_flat_hi) ** nd)]
        return cls.from_points(pts, **kw)

    @classmethod
    def flat(cls, level: float, f_lo: float, f_hi: float, **kw) -> "Curve":
        return cls.from_points([(f_lo, level), (f_hi, level)], **kw)

    def _like(self, segs: list[Seg], **kw) -> "Curve":
        d = dict(power=self.power, name=self.name, unit=self.unit, source=self.source,
                 meta=dict(self.meta))
        d.update(kw)
        return type(self)(_merge(segs), **d)

    # ------------------------------------------------------------ inspection
    @property
    def f_min(self) -> float:
        return self.segments[0][0]

    @property
    def f_max(self) -> float:
        return self.segments[-1][2]

    def points(self) -> list[tuple[float, float]]:
        """Break points; a step appears as two points at one frequency."""
        pts = [(self.segments[0][0], self.segments[0][1])]
        for f1, p1, f2, p2 in self.segments:
            if abs(pts[-1][0] - f1) > _EPS * f1 or abs(pts[-1][1] - p1) > 1e-12 * p1:
                pts.append((f1, p1))
            pts.append((f2, p2))
        return pts

    def slopes_db_per_oct(self) -> list[tuple[float, float, float]]:
        """(f1, f2, dB/oct) for each segment."""
        per_db = 10.0 if self.power else 20.0
        return [(s[0], s[2], per_db * _LOG2 * _slope(s)) for s in self.segments]

    def __call__(self, f):
        return self.value_at(f)

    def value_at(self, f):
        """Value at ``f`` (scalar or array); zero outside the band and in gaps.

        Right-continuous at a step (the value just above the step frequency),
        except at the upper band edge.
        """
        scalar = np.isscalar(f)
        fq = np.atleast_1d(np.asarray(f, dtype=float))
        fa = np.array([s[0] for s in self.segments])
        fb = np.array([s[2] for s in self.segments])
        pa = np.array([s[1] for s in self.segments])
        n = np.array([_slope(s) for s in self.segments])
        idx = np.clip(np.searchsorted(fa, fq, side="right") - 1, 0, len(fa) - 1)
        ok = (fq >= fa[idx]) & (fq <= fb[idx] * (1 + _EPS))
        with np.errstate(divide="ignore", invalid="ignore"):
            v = np.where(ok, pa[idx] * (fq / fa[idx]) ** n[idx], 0.0)
        return float(v[0]) if scalar else v

    def limits_at(self, f: float) -> tuple[float, float]:
        """(left limit, right limit) at ``f``; zero where undefined."""
        left = right = 0.0
        for s in self.segments:
            if s[0] < f <= s[2] * (1 + _EPS):
                left = _eval(s, min(f, s[2]))
            if s[0] * (1 - _EPS) <= f < s[2]:
                right = _eval(s, max(f, s[0]))
        return left, right

    # ------------------------------------------------------------ operations
    def db_factor(self, db: float) -> float:
        return 10.0 ** (db / (10.0 if self.power else 20.0))

    def scaled(self, factor: float, **kw) -> "Curve":
        if factor <= 0:
            raise ValueError("scale factor must be positive")
        return self._like([(a, p * factor, b, q * factor) for a, p, b, q in self.segments], **kw)

    def scaled_db(self, db: float, **kw) -> "Curve":
        return self.scaled(self.db_factor(db), **kw)

    def band(self, f_lo: float | None = None, f_hi: float | None = None) -> "Curve":
        """The part of the curve between ``f_lo`` and ``f_hi``."""
        lo = self.f_min if f_lo is None else max(f_lo, self.f_min)
        hi = self.f_max if f_hi is None else min(f_hi, self.f_max)
        if hi <= lo:
            raise ValueError(f"band {f_lo}-{f_hi} Hz is outside the curve ({self.f_min}-{self.f_max} Hz)")
        segs = [s for s in _split(self.segments, [lo, hi])
                if s[0] >= lo * (1 - _EPS) and s[2] <= hi * (1 + _EPS)]
        return self._like(segs)

    def scaled_in_bands(self, bands: Iterable[tuple[float, float]], db: float, **kw) -> "Curve":
        """Scale the curve by ``db`` inside each band (steps at the band edges).

        Used for notching and for tolerance bands that change at a frequency.
        """
        bands = [(float(a), float(b)) for a, b in bands]
        segs = _split(self.segments, [x for ab in bands for x in ab])
        k = self.db_factor(db)
        out = []
        for s in segs:
            mid = math.sqrt(s[0] * s[2])
            if any(a <= mid <= b for a, b in bands):
                out.append((s[0], s[1] * k, s[2], s[3] * k))
            else:
                out.append(s)
        return self._like(out, **kw)

    def integral(self, k: float = 0.0, f_lo: float | None = None, f_hi: float | None = None) -> float:
        """Exact integral of value(f) f^k df over the band (or a sub-band)."""
        c = self if f_lo is None and f_hi is None else self.band(f_lo, f_hi)
        return sum(segment_integral(*s, k=k) for s in c.segments)

    def ratio_db(self, other: "Curve") -> list[tuple[float, float]]:
        """dB of self/other at every break point of either curve in the common band.

        The ratio of two log-log straight lines is a log-log straight line, so
        its extremes lie at these frequencies.
        """
        lo, hi = max(self.f_min, other.f_min), min(self.f_max, other.f_max)
        per = 10.0 if self.power else 20.0
        fs = sorted({f for f, _ in self.points() + other.points() if lo <= f <= hi} | {lo, hi})
        out = []
        for f in fs:
            for a, b in zip(self.limits_at(f), other.limits_at(f)):
                if a > 0 and b > 0:
                    out.append((f, per * math.log10(a / b)))
        return out

    def min_margin_db(self, other: "Curve") -> tuple[float, float]:
        """(smallest dB of self over other, frequency where it occurs)."""
        r = self.ratio_db(other)
        f, m = min(r, key=lambda x: x[1])
        return m, f

    def to_dict(self) -> dict:
        return {"name": self.name, "unit": self.unit, "source": self.source,
                "breakpoints": [[f, p] for f, p in self.points()],
                "slopes_db_per_oct": [[a, b, s] for a, b, s in self.slopes_db_per_oct()]}


def envelope(curves: Sequence[Curve], mode: str = "max", **kw) -> Curve:
    """Exact upper (``mode="max"``) or lower (``"min"``) envelope of curves.

    The result covers the union of the bands (``max``) or their intersection
    (``min``). Crossings are solved in closed form; collinear pieces are merged.
    """
    if not curves:
        raise ValueError("envelope of no curves")
    if mode not in ("max", "min"):
        raise ValueError("mode must be 'max' or 'min'")
    power = curves[0].power
    if any(c.power != power for c in curves):
        raise ValueError("cannot envelope power-like and amplitude-like curves together")
    if mode == "max":
        lo, hi = min(c.f_min for c in curves), max(c.f_max for c in curves)
    else:
        lo, hi = max(c.f_min for c in curves), min(c.f_max for c in curves)
        if hi <= lo:
            raise ValueError("the curves have no common band")
    cuts = sorted({lo, hi} | {x for c in curves for s in c.segments for x in (s[0], s[2])
                              if lo <= x <= hi})
    pieces = [_split(c.segments, cuts) for c in curves]
    out: list[Seg] = []
    for a, b in zip(cuts[:-1], cuts[1:]):
        if b <= a * (1 + _EPS):
            continue
        mid = math.sqrt(a * b)
        lines = []
        for segs in pieces:
            for s in segs:
                if s[0] <= mid <= s[2]:
                    lines.append(s)
                    break
        if not lines:
            raise ValueError(f"no curve defines {a:g}-{b:g} Hz (gap in the band)")
        if mode == "min" and len(lines) < len(curves):
            raise ValueError(f"not every curve defines {a:g}-{b:g} Hz")
        x0 = math.log(a)
        L = [(math.log(_eval(s, a)), _slope(s)) for s in lines]
        xs = {x0, math.log(b)}
        for i in range(len(L)):
            for j in range(i + 1, len(L)):
                dn = L[i][1] - L[j][1]
                if abs(dn) > 1e-14:
                    x = x0 + (L[j][0] - L[i][0]) / dn
                    if x0 < x < math.log(b):
                        xs.add(x)
        xs = sorted(xs)
        pick = max if mode == "max" else min
        for x1, x2 in zip(xs[:-1], xs[1:]):
            xm = 0.5 * (x1 + x2)
            ci, ni = pick(L, key=lambda t: t[0] + t[1] * (xm - x0))
            f1, f2 = math.exp(x1), math.exp(x2)
            if x1 == x0:
                f1 = a
            if x2 == math.log(b):
                f2 = b
            out.append((f1, math.exp(ci + ni * (x1 - x0)), f2, math.exp(ci + ni * (x2 - x0))))
    d = dict(power=power, name=kw.pop("name", f"{mode} envelope"), unit=curves[0].unit)
    d.update(kw)
    return type(curves[0])(_merge(out), **d)


def crossings(a: Curve, b: Curve) -> list[float]:
    """Frequencies where curve ``a`` crosses curve ``b`` (exact)."""
    lo, hi = max(a.f_min, b.f_min), min(a.f_max, b.f_max)
    if hi <= lo:
        return []
    cuts = sorted({lo, hi} | {x for c in (a, b) for s in c.segments for x in (s[0], s[2])
                              if lo <= x <= hi})
    sa, sb = _split(a.segments, cuts), _split(b.segments, cuts)
    out: list[float] = []
    prev = None
    for f1, f2 in zip(cuts[:-1], cuts[1:]):
        mid = math.sqrt(f1 * f2)
        s1 = next((s for s in sa if s[0] <= mid <= s[2]), None)
        s2 = next((s for s in sb if s[0] <= mid <= s[2]), None)
        if s1 is None or s2 is None:
            prev = None
            continue
        d1 = math.log(_eval(s1, f1) / _eval(s2, f1))
        d2 = math.log(_eval(s1, f2) / _eval(s2, f2))
        if prev is not None and prev * d1 < 0:          # sign change across a step
            out.append(f1)
        if d1 * d2 < 0:
            x = math.log(f1) + d1 / (d1 - d2) * math.log(f2 / f1)
            out.append(math.exp(x))
        prev = d2 if d2 != 0 else prev
    return out
