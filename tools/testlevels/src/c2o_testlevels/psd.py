"""Random vibration acceleration spectral densities (ASD, g^2/Hz).

``PSD`` is a :class:`~c2o_testlevels.curve.Curve` with power-like dB and the
rms integrals in closed form:

* ``grms()``           sqrt(int W df)                          [g]
* ``velocity_rms()``   g0 / (2 pi) sqrt(int W f^-2 df)         [m/s]
* ``displacement_rms()`` g0 / (2 pi)^2 sqrt(int W f^-4 df)     [m]

Module functions take plain lists so that benchmark files can call them.
"""
from __future__ import annotations

import math
from typing import Sequence

import numpy as np

from ._core import g0
from .curve import Curve, crossings, envelope


class PSD(Curve):
    """Random-vibration ASD in g^2/Hz (break points, log-log segments)."""

    def __init__(self, segments, power: bool = True, name: str = "", unit: str = "g2/Hz",
                 source: str = "", meta: dict | None = None):
        if not power:
            raise ValueError("an ASD is a power-like quantity")
        super().__init__(segments, True, name, unit or "g2/Hz", source, meta or {})

    def grms(self, f_lo: float | None = None, f_hi: float | None = None) -> float:
        """Overall g_rms, exact (optionally over a sub-band)."""
        return math.sqrt(self.integral(0.0, f_lo, f_hi))

    def mean_square(self, f_lo: float | None = None, f_hi: float | None = None) -> float:
        return self.integral(0.0, f_lo, f_hi)

    def velocity_rms(self) -> float:
        """Input velocity rms in m/s (exact)."""
        return g0 / (2 * math.pi) * math.sqrt(self.integral(-2.0))

    def displacement_rms(self) -> float:
        """Input displacement rms in m (exact)."""
        return g0 / (2 * math.pi) ** 2 * math.sqrt(self.integral(-4.0))

    def segment_table(self) -> list[dict]:
        """Per-segment slope and mean square (the hand calculation of a g_rms)."""
        rows = []
        for (f1, f2, dbo), s in zip(self.slopes_db_per_oct(), self.segments):
            ms = self.integral(0.0, f1, f2)
            rows.append({"f1_hz": f1, "f2_hz": f2, "asd1": s[1], "asd2": s[3],
                         "db_per_oct": dbo, "mean_square_g2": ms})
        return rows

    def grms_numeric(self, n: int = 200_001) -> float:
        """Trapezoid rule on a log grid (independent check of :meth:`grms`)."""
        f = np.geomspace(self.f_min, self.f_max, n)
        return math.sqrt(np.trapezoid(self.value_at(f), f))


def as_psd(obj, **kw) -> PSD:
    """A :class:`PSD` from a PSD, a Curve or a list of [f, asd] break points."""
    if isinstance(obj, PSD):
        return obj
    if isinstance(obj, Curve):
        return PSD(obj.segments, name=obj.name, source=obj.source, meta=obj.meta)
    if isinstance(obj, dict):
        return psd_from_spec(obj, **kw)
    return PSD.from_points(obj, **kw)


def psd_from_spec(spec: dict, **kw) -> PSD:
    """Build from a YAML mapping: ``breakpoints`` or ``start``+``segments``,
    or ``plateau`` (f_flat_lo, level, f_flat_hi, f_lo, f_hi, db_up, db_down)."""
    name = spec.get("name", kw.pop("name", ""))
    source = spec.get("source", kw.pop("source", ""))
    if "breakpoints" in spec:
        return PSD.from_points(spec["breakpoints"], name=name, source=source)
    if "segments" in spec:
        f0, p0 = spec["start"]
        return PSD.from_slopes(f0, p0, [(s.get("f_hz"), s.get("db_per_oct"), s.get("level"))
                                        for s in spec["segments"]], name=name, source=source)
    if "plateau" in spec:
        p = spec["plateau"]
        return PSD.from_slopes_back(p["f_flat_lo"], p["level"], p["f_flat_hi"], p["f_lo"],
                                    p["f_hi"], p["db_up"], p["db_down"], name=name, source=source)
    raise ValueError("a PSD spec needs 'breakpoints', 'start'+'segments' or 'plateau'")


def psd_envelope(curves: Sequence, **kw) -> PSD:
    return as_psd(envelope([as_psd(c) for c in curves], "max", **kw))


# ------------------------------------------------------------------ benchmark-friendly
def grms_breakpoints(f_hz: Sequence[float], asd: Sequence[float]) -> float:
    """g_rms of a break-point ASD given as two lists (exact log-log integral)."""
    return PSD.from_points(list(zip(f_hz, asd))).grms()


def grms_plateau(f_flat_lo: float, level: float, f_flat_hi: float, f_lo: float, f_hi: float,
                 db_up: float, db_down: float) -> float:
    """g_rms of a plateau spectrum defined by slopes in dB/oct (GEVS style)."""
    return PSD.from_slopes_back(f_flat_lo, level, f_flat_hi, f_lo, f_hi, db_up, db_down).grms()


def grms_flat(level: float, f_lo: float, f_hi: float) -> float:
    """sqrt(W (f2 - f1)): closed-form flat ASD."""
    return math.sqrt(level * (f_hi - f_lo))


def envelope_grms(curves: Sequence[Sequence[Sequence[float]]],
                  scales_db: Sequence[float] | None = None) -> float:
    """g_rms of the envelope of break-point ASDs, each first raised by ``scales_db``."""
    ps = [PSD.from_points(c) for c in curves]
    if scales_db:
        ps = [p.scaled_db(d) for p, d in zip(ps, scales_db)]
    return psd_envelope(ps).grms()


def grms_from_db(grms: float, db: float) -> float:
    """g_rms of a spectrum raised by ``db`` everywhere: grms 10^(db/20)."""
    return grms * 10.0 ** (db / 20.0)


__all__ = ["PSD", "as_psd", "psd_from_spec", "psd_envelope", "grms_breakpoints", "grms_plateau",
           "grms_flat", "envelope_grms", "grms_from_db", "crossings"]
