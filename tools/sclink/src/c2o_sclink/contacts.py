"""Station contacts from the TLE and the data volume a rate ladder moves through them.

Propagation: ``c2o_core.orbit.propagate_sgp4`` (SGP4, MIT ``sgp4`` package) in
TEME, rotated to a pseudo-Earth-fixed frame by GMST (IAU 1982); polar motion
and the equation of the equinoxes are neglected (elevation error well below
0.01 deg). Stations are geodetic on WGS-84; elevation is taken against the
geodetic vertical.

Data volume: at each time step the downlink uses, at the station chosen, the
highest rung whose margin at that elevation is at least ``margin_policy_db``
and whose ground-policy elevation (``Tier.min_elevation_rad``) is met. The
volume is the sum of rate x step (information bits; frame, RS and
convolutional overheads are outside the information rate).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Callable, Sequence

import numpy as np

from ._core import F_EARTH, OMEGA_EARTH, R_EARTH_EQ
from .budget import Link, Tier, evaluate


@dataclass(frozen=True)
class GroundStation:
    name: str
    lat_rad: float
    lon_rad: float
    alt_m: float
    min_elevation_rad: float


@dataclass
class Pass:
    station: str
    i0: int
    i1: int                  # exclusive
    t_start_s: float
    duration_s: float
    max_elevation_deg: float
    complete: bool           # not cut by the start or end of the run
    volume_bits: float = 0.0
    rung_time_s: dict = field(default_factory=dict)


def gmst_rad(jd_ut1: np.ndarray) -> np.ndarray:
    """Greenwich mean sidereal time, IAU 1982 (Vallado, Fundamentals of Astrodynamics, eq. 3-47)."""
    t = (np.asarray(jd_ut1) - 2451545.0) / 36525.0
    g = (67310.54841 + (876600 * 3600 + 8640184.812866) * t + 0.093104 * t ** 2 - 6.2e-6 * t ** 3)
    return np.radians((g % 86400) / 240.0)


def station_ecef(lat_rad: float, lon_rad: float, alt_m: float) -> np.ndarray:
    e2 = F_EARTH * (2 - F_EARTH)
    n = R_EARTH_EQ / math.sqrt(1 - e2 * math.sin(lat_rad) ** 2)
    return np.array([(n + alt_m) * math.cos(lat_rad) * math.cos(lon_rad),
                     (n + alt_m) * math.cos(lat_rad) * math.sin(lon_rad),
                     (n * (1 - e2) + alt_m) * math.sin(lat_rad)])


def _jd(t: datetime) -> float:
    t = t.astimezone(timezone.utc)
    return (t - datetime(2000, 1, 1, 12, tzinfo=timezone.utc)).total_seconds() / 86400.0 + 2451545.0


def propagate_ecef(tle1: str, tle2: str, start: datetime, duration_s: float, step_s: float):
    """(times s, r_ecef m, v_ecef m/s) on a uniform grid."""
    from c2o_core.orbit import propagate_sgp4
    n = int(round(duration_s / step_s)) + 1
    ts = np.arange(n) * step_s
    times = [start + timedelta(seconds=float(t)) for t in ts]
    r, v = propagate_sgp4(tle1, tle2, times)
    th = gmst_rad(_jd(start) + ts / 86400.0)
    c, s = np.cos(th), np.sin(th)
    re = np.stack([c * r[:, 0] + s * r[:, 1], -s * r[:, 0] + c * r[:, 1], r[:, 2]], axis=1)
    ve = np.stack([c * v[:, 0] + s * v[:, 1], -s * v[:, 0] + c * v[:, 1], v[:, 2]], axis=1)
    ve = ve - np.cross([0.0, 0.0, OMEGA_EARTH], re)
    return ts, re, ve


def look_angles(r_ecef: np.ndarray, v_ecef: np.ndarray, st: GroundStation):
    """(elevation rad, range m, range rate m/s) of the satellite from a station."""
    rs = station_ecef(st.lat_rad, st.lon_rad, st.alt_m)
    up = np.array([math.cos(st.lat_rad) * math.cos(st.lon_rad),
                   math.cos(st.lat_rad) * math.sin(st.lon_rad), math.sin(st.lat_rad)])
    rho = r_ecef - rs
    rng = np.linalg.norm(rho, axis=1)
    el = np.arcsin((rho @ up) / rng)
    rdot = np.sum(rho * v_ecef, axis=1) / rng
    return el, rng, rdot


def find_passes(ts: np.ndarray, el: np.ndarray, st: GroundStation) -> list[Pass]:
    vis = el >= st.min_elevation_rad
    n = len(ts)
    edges = list(np.flatnonzero(np.diff(vis.astype(int)) != 0) + 1)
    if vis[0]:
        edges = [0] + edges
    if vis[-1]:
        edges = edges + [n]
    out = []
    step = ts[1] - ts[0] if n > 1 else 0.0
    for a, b in zip(edges[0::2], edges[1::2]):
        k = a + int(np.argmax(el[a:b]))
        out.append(Pass(st.name, int(a), int(b), float(ts[a]), float(ts[b - 1] - ts[a]),
                        float(math.degrees(el[k])), complete=bool(a > 0 and b < n)))
    _ = step
    return out


def rung_rates(link: Link, tiers: Sequence[Tier], el: np.ndarray, margin_policy_db: float,
               gain_fn: Callable[[np.ndarray], np.ndarray] | None = None) -> tuple[np.ndarray, np.ndarray]:
    """(rate bps, index of the rung used, -1 for none) at each elevation."""
    rate = np.zeros_like(el, dtype=float)
    idx = np.full(el.shape, -1, dtype=int)
    g = None if gain_fn is None else gain_fn(el)
    for i, t in sorted(enumerate(tiers), key=lambda x: x[1].rate_bps):
        m = evaluate(link, el, t, tx_gain_dbi=g)["margin_db"]
        ok = (m >= margin_policy_db) & (el >= t.min_elevation_rad)
        rate = np.where(ok, t.rate_bps, rate)
        idx = np.where(ok, i, idx)
    return rate, idx


def data_volume(tle1: str, tle2: str, start: datetime, duration_s: float, step_s: float,
                stations: Sequence[GroundStation], link_for_station: Callable[[str], Link],
                tiers: Sequence[Tier], margin_policy_db: float = 3.0, fixed_tier: str | None = None,
                gain_fn=None) -> dict:
    """Passes per station and the downlink volume per pass and per day."""
    ts, r, v = propagate_ecef(tle1, tle2, start, duration_s, step_s)
    use = [t for t in tiers if fixed_tier is None or t.name == fixed_tier]
    if not use:
        raise ValueError(f"tier {fixed_tier!r} not in the ladder")
    passes: list[Pass] = []
    best_rate = np.zeros(len(ts))
    any_vis = np.zeros(len(ts), dtype=bool)
    per_station = {}
    for st in stations:
        el, rng, rdot = look_angles(r, v, st)
        vis = el >= st.min_elevation_rad
        any_vis |= vis
        rate, idx = rung_rates(link_for_station(st.name), use, el, margin_policy_db, gain_fn)
        rate = np.where(vis, rate, 0.0)
        best_rate = np.maximum(best_rate, rate)
        ps = find_passes(ts, el, st)
        for p in ps:
            seg = slice(p.i0, p.i1)
            p.volume_bits = float(np.sum(rate[seg]) * step_s)
            p.rung_time_s = {t.name: float(np.sum(idx[seg] == i) * step_s) for i, t in enumerate(use)}
        passes += ps
        full = [p for p in ps if p.complete]
        per_station[st.name] = {
            "passes": len(full), "contact_s": float(np.sum(vis) * step_s),
            "mean_pass_s": float(np.mean([p.duration_s for p in full])) if full else 0.0,
            "max_elevation_deg": float(max((p.max_elevation_deg for p in full), default=0.0)),
            "volume_bits": float(np.sum(rate) * step_s)}
    days = duration_s / 86400.0
    full = [p for p in passes if p.complete]
    return {
        "start_utc": start.isoformat(), "duration_s": duration_s, "step_s": step_s,
        "margin_policy_db": margin_policy_db, "fixed_tier": fixed_tier,
        "passes_complete": len(full),
        "passes_per_day": len(full) / days,
        "mean_pass_s": float(np.mean([p.duration_s for p in full])) if full else 0.0,
        "contact_s_per_day_union": float(np.sum(any_vis) * step_s / days),
        "volume_bits_per_day_best_station": float(np.sum(best_rate) * step_s / days),
        "mean_volume_bits_per_pass": float(np.mean([p.volume_bits for p in full])) if full else 0.0,
        "per_station": per_station, "passes": full,
        "_series": {"t": ts, "best_rate": best_rate},
    }
