"""Shock response spectra (SRS): specifications, envelopes, margins, computation.

An SRS specification is a break-point curve in g (peak, maximax absolute
acceleration) at a stated Q, usually 10. Amplitude dB: +3 dB = x 1.413.

* :func:`srs_level`: test SRS from a maximum expected flight environment (MEFE)
  with the margin of the standard (NASA-STD-7003A Table 1: MEFE + 3 dB for
  qualification and protoflight; GEVS Table 2.2-2: 1.4 x limit).
* :func:`srs_envelope`: exact envelope of several SRS (for example the shocks
  at a unit from separation and from deployments).
* :func:`srs_margin_db`: smallest dB of one SRS over another; since the ratio of
  two log-log straight lines is a log-log straight line, its minimum lies at a
  break point of either curve.
* :func:`srs_from_time_history`: maximax SRS of an acceleration record by exact
  zero-order-hold simulation of base-excited SDOF oscillators (scipy).
* :func:`halfsine_residual_srs`: closed-form undamped residual spectrum of a
  half-sine pulse, used as the benchmark of the SRS routine.
"""
from __future__ import annotations

import math
from typing import Sequence

import numpy as np

from ._core import g0
from .curve import Curve, envelope
from .standards import MODELS, Rule, Standard, load_standard


class SRS(Curve):
    """Shock response spectrum in g peak (amplitude dB) at quality factor ``q``."""

    def __init__(self, segments, power: bool = False, name: str = "", unit: str = "g",
                 source: str = "", meta: dict | None = None, q: float | None = None):
        if power:
            raise ValueError("an SRS is an amplitude-like quantity")
        meta = dict(meta or {})
        if q is not None:
            meta["q"] = float(q)
        super().__init__(segments, False, name, unit or "g", source, meta)

    @property
    def q(self) -> float | None:
        return self.meta.get("q")

    def pseudo_velocity_m_s(self, f) -> np.ndarray | float:
        """PV = SRS g0 / (2 pi f), m/s."""
        if np.isscalar(f):
            return float(self.value_at(float(f))) * g0 / (2 * math.pi * float(f))
        f = np.asarray(f, dtype=float)
        return self.value_at(f) * g0 / (2 * math.pi * f)


def as_srs(obj, q: float | None = None, **kw) -> SRS:
    if isinstance(obj, SRS):
        return obj
    if isinstance(obj, Curve):
        return SRS(obj.segments, name=obj.name, source=obj.source, meta=obj.meta, q=q)
    if isinstance(obj, dict):
        return SRS.from_points(obj["breakpoints"], q=obj.get("q", q), name=obj.get("name", ""),
                               source=obj.get("source", ""))
    return SRS.from_points(obj, q=q, **kw)


def srs_level(mefe, model: str = "protoflight", standard: str | Standard = "nasa-std-7003",
              margin_db: float | None = None) -> tuple[SRS, Rule | None]:
    """Test SRS for a model: MEFE x factor (or + margin dB) from the standard row."""
    if model not in MODELS:
        raise ValueError(f"model must be one of {MODELS}")
    s = as_srs(mefe)
    if margin_db is not None:
        return as_srs(s.scaled_db(margin_db, name=f"{model} SRS")), None
    std = load_standard(standard)
    r = std.model_rule("shock", model)
    if "factor" in r.value:
        lvl = s.scaled(float(r.value["factor"]), name=f"{model} SRS (x{r.value['factor']:g})")
    else:
        lvl = s.scaled_db(float(r.value["margin_db"]), name=f"{model} SRS ({r.value['margin_db']:+g} dB)")
    return as_srs(lvl), r


def srs_envelope(curves: Sequence, **kw) -> SRS:
    cs = [as_srs(c) for c in curves]
    qs = {c.q for c in cs if c.q is not None}
    if len(qs) > 1:
        raise ValueError(f"cannot envelope SRS computed at different Q: {sorted(qs)}")
    out = as_srs(envelope(cs, "max", **kw))
    if qs:
        out.meta["q"] = qs.pop()
    return out


def srs_margin_db(test, spec) -> tuple[float, float]:
    """(smallest 20 log10(test/spec), frequency) over the common band."""
    return as_srs(test).min_margin_db(as_srs(spec))


def db_to_factor(db: float) -> float:
    """Amplitude dB to factor (3 dB -> 1.413)."""
    return 10.0 ** (db / 20.0)


def factor_to_db(k: float) -> float:
    return 20.0 * math.log10(k)


def srs_from_time_history(t: Sequence[float], a: Sequence[float], fns: Sequence[float],
                          q: float = 10.0, tail_periods: float = 3.0) -> np.ndarray:
    """Maximax absolute-acceleration SRS of a record ``a(t)`` (same unit as ``a``).

    Each oscillator is simulated by scipy.signal.lsim (exact for a
    piecewise-linear input) over the record plus ``tail_periods`` natural
    periods of free decay to catch the residual peak.
    """
    from scipy import signal
    t = np.asarray(t, dtype=float)
    a = np.asarray(a, dtype=float)
    dt = t[1] - t[0]
    z = 1.0 / (2.0 * q)
    out = []
    for fn in fns:
        wn = 2 * math.pi * fn
        n_ext = int(tail_periods / fn / dt) + 1
        tt = np.arange(len(t) + n_ext) * dt
        aa = np.concatenate([a, np.zeros(n_ext)])
        sys = signal.lti([2 * z * wn, wn ** 2], [1.0, 2 * z * wn, wn ** 2])
        _, y, _ = signal.lsim(sys, aa, tt)
        out.append(float(np.max(np.abs(y))))
    return np.array(out)


def halfsine_residual_srs(amplitude: float, duration_s: float, fns) -> np.ndarray:
    """Undamped residual SRS of a half-sine pulse A sin(pi t / T), 0 <= t <= T.

    A_res = wn A (pi/T) 2|cos(wn T/2)| / |(pi/T)^2 - wn^2|  (wn != pi/T);
    the low-frequency limit is the velocity-change asymptote 4 A T fn.
    """
    fns = np.asarray(fns, dtype=float)
    wn = 2 * np.pi * fns
    w0 = math.pi / duration_s
    return wn * amplitude * w0 * 2 * np.abs(np.cos(wn * duration_s / 2)) / np.abs(w0 ** 2 - wn ** 2)


def random_equivalent_limit(srs_points: Sequence[tuple[float, float]], standard: str | Standard = "lsp-317"):
    """Apply the LSP-REQ-317.01 note 3 cap (0.8 f g above 2000 Hz) to (f, g) pairs."""
    std = load_standard(standard)
    r = std.rule("shock", "random_equivalent")
    above, k = float(r.value["above_hz"]), float(r.value["limit_g_per_hz"])
    return [(f, min(g, k * f) if f > above else g) for f, g in srs_points], r


__all__ = ["SRS", "as_srs", "srs_level", "srs_envelope", "srs_margin_db", "db_to_factor",
           "factor_to_db", "srs_from_time_history", "halfsine_residual_srs",
           "random_equivalent_limit"]
