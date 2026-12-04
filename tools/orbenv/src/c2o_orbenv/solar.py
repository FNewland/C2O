"""Solar-activity scenarios: F10.7 as a function of time.

Each scenario is a callable ``f(t: datetime) -> F10.7 (sfu)`` used as the daily
and 81-day mean value (the D3 convention).

* :func:`constant` - sustained activity (D3 uses 70, 140 and 200 sfu).
* :func:`swpc_series` - the NOAA SWPC Cycle 25 monthly prediction (shipped copy,
  2026-05 to 2030-12; ``predicted_f10.7`` or a bound such as ``high75_f10.7``),
  then after its last month either Cycle 24 observed F10.7 shifted by +22 years
  (``after="analogue"``, D3 Chapter 14's Cycle 26 assumption), or a constant
  (``after=70.0``, the D3 weak-cycle bound). Before the first predicted month the
  observed monthly mean is used. The method is books/D3 ``ch14_lifetime.py``
  ``build_forecast``.
* :func:`spacecdf_series` - SpaceCDF's NOAA Cycle 25 + Hathaway Cycle 26
  scenarios (``strong``/``nominal``/``weak``), imported from ``spacecdf-common``.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from functools import lru_cache

import numpy as np

from . import datafiles

SWPC_KEYS = ("predicted_f10.7", "high25_f10.7", "high_f10.7", "high75_f10.7", "low25_f10.7",
             "low_f10.7", "low75_f10.7")


def constant(f107: float):
    f = float(f107)

    def fn(_t):
        return f
    fn.describe = f"constant F10.7 = {f:g} sfu"   # type: ignore[attr-defined]
    return fn


@lru_cache(maxsize=1)
def swpc_table() -> tuple[dict, ...]:
    return tuple(json.loads(datafiles.path_of("swpc_predicted_solar_cycle").read_text(encoding="utf-8")))


def swpc_monthly(which: str = "predicted_f10.7") -> dict[tuple[int, int], float]:
    if which not in SWPC_KEYS:
        raise KeyError(f"SWPC column must be one of {SWPC_KEYS}")
    return {(int(p["time-tag"][:4]), int(p["time-tag"][5:7])): float(p[which]) for p in swpc_table()}


@lru_cache(maxsize=1)
def observed_monthly() -> dict[tuple[int, int], float]:
    p = datafiles.path_of("f107_monthly_obs")
    arr = np.loadtxt(p, delimiter=",", comments="#", skiprows=2, ndmin=2)
    return {(int(r[0]), int(r[1])): float(r[2]) for r in arr}


def swpc_series(which: str = "predicted_f10.7", after: str | float = "analogue",
                shift_years: int = 22):
    pred = swpc_monthly(which)
    obs = observed_monthly()
    first, last = min(pred), max(pred)

    def fn(t: datetime) -> float:
        key = (t.year, t.month)
        if key in pred:
            return pred[key]
        if key < first:
            return obs.get(key, 140.0)
        if after != "analogue":
            return float(after)
        y, m = t.year - shift_years, t.month
        while (y, m) not in obs:
            y -= shift_years
            if y < 1950:
                return 70.0
        return obs[(y, m)]
    tail = ("Cycle 24 observed shifted +%d yr" % shift_years if after == "analogue"
            else f"F10.7 = {float(after):g} sfu")
    fn.describe = f"SWPC {which} to {last[0]}-{last[1]:02d}, then {tail}"  # type: ignore[attr-defined]
    fn.last_month = last  # type: ignore[attr-defined]
    return fn


def months(start: str, n: int) -> list[str]:
    y, m = int(start[:4]), int(start[5:7])
    out = []
    for k in range(n):
        yy, mm = y + (m - 1 + k) // 12, (m - 1 + k) % 12 + 1
        out.append(f"{yy:04d}-{mm:02d}")
    return out


def series_months(fn, start: str, n: int) -> list[tuple[str, float]]:
    """(month tag, F10.7) for ``n`` months from ``start`` ("YYYY-MM"), mid-month value."""
    return [(tag, float(fn(datetime(int(tag[:4]), int(tag[5:7]), 15, tzinfo=timezone.utc))))
            for tag in months(start, n)]


def decimal_year(t: datetime) -> float:
    if t.tzinfo is None:
        t = t.replace(tzinfo=timezone.utc)
    y0 = datetime(t.year, 1, 1, tzinfo=timezone.utc)
    y1 = datetime(t.year + 1, 1, 1, tzinfo=timezone.utc)
    return t.year + (t - y0).total_seconds() / (y1 - y0).total_seconds()


def spacecdf_series(scenario: str = "nominal"):
    try:
        from spacecdf_common.physics.disposal import f107_at
    except ImportError as exc:  # pragma: no cover - environment
        raise ImportError("SpaceCDF scenarios need spacecdf-common") from exc

    def fn(t: datetime) -> float:
        return float(f107_at(decimal_year(t), scenario))
    fn.describe = f"SpaceCDF {scenario} (NOAA Cycle 25 + Hathaway Cycle 26)"  # type: ignore[attr-defined]
    return fn


def scenario(spec) -> tuple[str, object]:
    """Build a scenario from a case-file entry.

    ``140`` or ``{constant: 140}``; ``{swpc: predicted_f10.7, after: analogue|<sfu>}``;
    ``{spacecdf: nominal}``. Returns (description, callable).
    """
    if isinstance(spec, (int, float)) and not isinstance(spec, bool):
        fn = constant(spec)
    elif isinstance(spec, dict) and "constant" in spec:
        fn = constant(spec["constant"])
    elif isinstance(spec, dict) and "swpc" in spec:
        fn = swpc_series(spec["swpc"], spec.get("after", "analogue"), int(spec.get("shift_years", 22)))
    elif isinstance(spec, dict) and "spacecdf" in spec:
        fn = spacecdf_series(spec["spacecdf"])
    else:
        raise ValueError(f"cannot read F10.7 scenario {spec!r}")
    return fn.describe, fn  # type: ignore[attr-defined]
