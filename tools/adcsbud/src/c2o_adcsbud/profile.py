"""Disturbance torques along the orbit and the wheel momentum they build up.

The spacecraft holds the nominal nadir attitude perfectly; the wheels absorb
every external torque. Body momentum to be stored obeys (books/S4 WE4.3)

    dh/dt = -tau_ext - omega x h,     omega = n about the orbit-normal body axis,

integrated with the trapezoid rule on the torque and a predictor-corrector for
omega x h (exact for a torque constant in the body frame about the pitch axis,
and it keeps the bounded roll/yaw exchange bounded).

Orbit routes: a TLE propagated by SGP4 (``c2o_core.orbit.propagate_sgp4``) or
a circular Keplerian orbit from altitude, inclination, RAAN and epoch.

Torque models (``DisturbanceModel``):

* gravity gradient, vector form, full inertia tensor (products of inertia give the
  only nadir-pointing term);
* aerodynamic, cannonball drag about a centre-of-pressure offset vector ``aero_arm``;
* solar radiation pressure, flat-plate force along the Sun line about ``srp_arm``,
  zero in the cylindrical umbra;
* residual dipole D x B with a field model from :mod:`c2o_adcsbud.env`;
* optionally the gyroscopic term -omega x (I omega) of the rotating nominal frame.

``model_preset("sim")`` reproduces the EOSAT-1 simulator's
``aocs_basic._disturbance_torques`` as coded (aero arm along +X, i.e. along the
flow, SRP arm +Y 0.05 m, P = 4.5e-6 N/m^2, simulator dipole); ``"worst"`` is the
physical worst case of books/S4 (both arms along +Z, across the flow, P = S/c,
IGRF-14).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta, timezone

import numpy as np

from ._core import orbit as core_orbit
from .env import (FieldModel, MU, R_E, decimal_year, eclipse_cylindrical, field_model, gmst,
                  orbit_rate, solar_pressure)

#: body axes from LVLH (x ~ velocity, y = -orbit normal, z = nadir) for EOSAT-1:
#: +X ~ velocity, +Y = orbit normal, -Z = nadir (aocs_basic.BODY_FROM_LVLH)
BODY_FROM_LVLH_EOSAT1 = np.diag([1.0, -1.0, -1.0])
SOURCES = ("gg", "aero", "srp", "mag", "gyro")


@dataclass
class Track:
    t: np.ndarray          # s from epoch
    r: np.ndarray          # (N, 3) m, ECI (TEME for SGP4)
    v: np.ndarray          # (N, 3) m/s
    jd: np.ndarray         # Julian dates (UTC)
    period: float          # s
    source: str

    def __len__(self) -> int:
        return len(self.t)


def track_tle(tle1: str, tle2: str, duration_s: float, step_s: float,
              start: datetime | None = None) -> Track:
    """SGP4 track from a TLE, starting at ``start`` (default: the TLE epoch)."""
    if start is None:
        yy, doy = int(tle1[18:20]), float(tle1[20:32])
        start = datetime(2000 + yy if yy < 57 else 1900 + yy, 1, 1, tzinfo=timezone.utc) + \
            timedelta(days=doy - 1.0)
    t = np.arange(0.0, duration_s + 1e-9, step_s)
    times = [start + timedelta(seconds=float(x)) for x in t]
    r, v = core_orbit.propagate_sgp4(tle1, tle2, times)
    jd = np.array([core_orbit.julian_date(x) for x in times])
    period = 86400.0 / float(tle2[52:63])
    return Track(t, r, v, jd, period, "sgp4")


def track_circular(alt_m: float, inc_rad: float, raan_rad: float, start: datetime,
                   duration_s: float, step_s: float, u0_rad: float = 0.0,
                   r_earth: float = R_E, mu: float = MU) -> Track:
    """Keplerian circular orbit (no J2): argument of latitude u = u0 + n t."""
    r0 = r_earth + alt_m
    n = orbit_rate(r0, mu)
    t = np.arange(0.0, duration_s + 1e-9, step_s)
    u = u0_rad + n * t
    cO, sO, ci, si = math.cos(raan_rad), math.sin(raan_rad), math.cos(inc_rad), math.sin(inc_rad)
    P = np.array([cO, sO, 0.0])
    Q = np.array([-sO * ci, cO * ci, si])
    r = r0 * (np.outer(np.cos(u), P) + np.outer(np.sin(u), Q))
    v = r0 * n * (np.outer(-np.sin(u), P) + np.outer(np.cos(u), Q))
    jd0 = core_orbit.julian_date(start)
    return Track(t, r, v, jd0 + t / 86400.0, 2 * math.pi / n, "circular")


def lvlh_dcm(r, v) -> np.ndarray:
    """ECI -> LVLH: z = nadir, y = -orbit normal, x completes (~ velocity)."""
    z = -r / np.linalg.norm(r)
    h = np.cross(r, v)
    y = -h / np.linalg.norm(h)
    return np.vstack([np.cross(y, z), y, z])


@dataclass
class DisturbanceModel:
    inertia: np.ndarray
    residual_dipole: np.ndarray
    rho: float
    cd: float
    drag_area: float
    aero_arm: np.ndarray
    srp_area: float
    cr: float
    srp_arm: np.ndarray
    srp_pressure: float
    field: FieldModel
    body_from_lvlh: np.ndarray = field(default_factory=lambda: BODY_FROM_LVLH_EOSAT1.copy())
    include_gyro: bool = True
    name: str = "custom"


def model_preset(preset: str, inertia, residual_dipole, rho: float, cd: float, drag_area: float,
                 cp_offset: float, srp_area: float, cr: float, srp_offset: float = 0.05,
                 year: float = 2026.0) -> DisturbanceModel:
    """``sim``: simulator as coded; ``worst``: arms across the flow, P = S/c, IGRF-14."""
    common = dict(inertia=np.asarray(inertia, float), residual_dipole=np.asarray(residual_dipole, float),
                  rho=rho, cd=cd, drag_area=drag_area, srp_area=srp_area, cr=cr)
    if preset == "sim":
        return DisturbanceModel(aero_arm=np.array([cp_offset, 0, 0]), srp_arm=np.array([0, srp_offset, 0]),
                                srp_pressure=4.5e-6, field=field_model("sim_tilted_dipole"),
                                name="sim", **common)
    if preset == "worst":
        return DisturbanceModel(aero_arm=np.array([0, 0, cp_offset]), srp_arm=np.array([0, 0, srp_offset]),
                                srp_pressure=solar_pressure(), field=field_model("igrf14", year=year),
                                name="worst", **common)
    raise ValueError("preset must be 'sim' or 'worst'")


@dataclass
class TorqueHistory:
    track: Track
    torques: dict[str, np.ndarray]   # source -> (N, 3) body frame, N m
    eclipse: np.ndarray
    omega_body: np.ndarray           # rate of the nominal frame in body axes, rad/s
    model: str = ""

    @property
    def total(self) -> np.ndarray:
        return sum(self.torques.values())

    def stats(self) -> dict[str, dict[str, float]]:
        """Peak and RMS of |tau| and the orbit-mean body-frame vector per source."""
        out = {}
        for k, tau in list(self.torques.items()) + [("total", self.total)]:
            m = np.linalg.norm(tau, axis=1)
            out[k] = {"peak_Nm": float(m.max()), "rms_Nm": float(math.sqrt(np.mean(m * m))),
                      "mean_body_Nm": [float(x) for x in tau.mean(axis=0)]}
        return out


def torques_along(track: Track, model: DisturbanceModel,
                  orbit_rate_rad_s: float | None = None) -> TorqueHistory:
    """Body-frame disturbance torques along ``track`` in the perfect nominal attitude.

    ``orbit_rate_rad_s`` is the rate of the nominal frame (default 2 pi / period of the track).
    """
    N = len(track)
    out = {k: np.zeros((N, 3)) for k in SOURCES}
    ecl = np.zeros(N, bool)
    I = model.inertia
    n = orbit_rate_rad_s if orbit_rate_rad_s else 2 * math.pi / track.period
    # rate of the nominal frame: n about the orbit normal, expressed in body axes
    w_b = model.body_from_lvlh @ np.array([0.0, -n, 0.0])
    t0 = datetime(2000, 1, 1, 12, tzinfo=timezone.utc)
    for i in range(N):
        r, v = track.r[i], track.v[i]
        C = model.body_from_lvlh @ lvlh_dcm(r, v)
        R = float(np.linalg.norm(r))
        nad = C @ (-r / R)
        out["gg"][i] = 3 * MU / R ** 3 * np.cross(nad, I @ nad)
        vb = C @ v
        f_aero = -0.5 * model.rho * float(np.linalg.norm(vb)) * model.cd * model.drag_area * vb
        out["aero"][i] = np.cross(model.aero_arm, f_aero)
        s = core_orbit.sun_vector_eci(t0 + timedelta(days=float(track.jd[i] - 2451545.0)))
        ecl[i] = eclipse_cylindrical(r, s)
        if not ecl[i]:
            out["srp"][i] = np.cross(model.srp_arm, -model.srp_pressure * model.cr * model.srp_area * (C @ s))
        B = model.field.eci(r, gmst(float(track.jd[i])))
        out["mag"][i] = np.cross(model.residual_dipole, C @ B)
        if model.include_gyro:
            out["gyro"][i] = -np.cross(w_b, I @ w_b)
    return TorqueHistory(track, out, ecl, w_b, model.name)


def wheel_momentum(t: np.ndarray, tau: np.ndarray, omega_body) -> np.ndarray:
    """Body-frame momentum the wheels must store to hold the nominal attitude, N m s (N, 3)."""
    w = np.asarray(omega_body, float)
    h = np.zeros((len(t), 3))
    for i in range(1, len(t)):
        dt = t[i] - t[i - 1]
        f = -0.5 * (tau[i] + tau[i - 1])
        hp = h[i - 1] + dt * (f - np.cross(w, h[i - 1]))
        h[i] = h[i - 1] + dt * (f - 0.5 * (np.cross(w, h[i - 1]) + np.cross(w, hp)))
    return h


@dataclass
class MomentumSummary:
    per_source: dict[str, dict[str, float]]
    total_h_body: list[float]
    orbits: float
    growth_per_orbit: float
    period: float

    def to_dict(self) -> dict:
        return {"per_source": self.per_source, "total_h_body_Nms": self.total_h_body,
                "orbits": self.orbits, "growth_per_orbit_Nms": self.growth_per_orbit,
                "period_s": self.period}


def momentum_summary(hist: TorqueHistory) -> MomentumSummary:
    """|h| after one orbit and at the end, peak |h|, per source and in total."""
    t = hist.track.t
    P = hist.track.period
    i1 = int(np.argmin(np.abs(t - P)))
    orbits = float(t[-1] / P)
    per = {}
    for k, tau in list(hist.torques.items()) + [("total", hist.total)]:
        h = wheel_momentum(t, tau, hist.omega_body)
        m = np.linalg.norm(h, axis=1)
        per[k] = {"h_1orbit_Nms": float(m[i1]), "h_end_Nms": float(m[-1]), "h_peak_Nms": float(m.max()),
                  "tau_peak_Nm": float(np.linalg.norm(tau, axis=1).max())}
        if k == "total":
            h_end = h[-1]
    return MomentumSummary(per, [float(x) for x in h_end], orbits, per["total"]["h_end_Nms"] / orbits, P)


def with_density(model: DisturbanceModel, rho: float) -> DisturbanceModel:
    return replace(model, rho=rho)


__all__ = ["Track", "track_tle", "track_circular", "DisturbanceModel", "model_preset", "torques_along",
           "TorqueHistory", "wheel_momentum", "momentum_summary", "MomentumSummary", "lvlh_dcm",
           "BODY_FROM_LVLH_EOSAT1", "decimal_year"]
