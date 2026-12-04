#!/usr/bin/env python3
"""S5 Ch 7/8 -- small orbit-determination library used by the ch07_* and ch08_* scripts.

Stand-in for the planned tools/odkit and tools/orbitdyn (TOOLS.md, not yet built).

Dynamics (inertial frame; TEME is treated as inertial over the arcs used, the
precession/nutation of TEME over days being far below the effects studied):
  two-body + zonal J2, J3, J4 + drag with a co-rotating exponential atmosphere
  scaled to the reference density (6.45e-13 kg/m^3, prop.yaml design case) at the orbit's mean
  WGS-84 geodetic altitude of 505.8 km (first-order geodetic altitude), local scale height 63.8 km. Drag parameter p = 1/B (m^2/kg) is
  optionally estimated as a scale factor k on the nominal 1/B.
State-transition matrix from the variational equations with the Jacobian of the
acceleration taken by central differences (checked against a finite-difference
STM of the full trajectory in ch07_batch_gps.py).

Measurements:
  GPS position (inertial; the simulator's ECEF fix rotated back with the same
  GMST, which is an exact orthogonal map, so isotropic noise is unchanged),
  GPS velocity, two-way range from a ground station (station ECEF rotated to
  inertial with GMST, light-time ignored: < 7 ms at 2200 km, 50 m of motion,
  applied identically in truth and model so it does not bias the examples).
"""
from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import yaml
from scipy.integrate import solve_ivp
from sgp4.api import Satrec, jday

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
CFG = REPO / "sim" / "configs" / "eosat1"

MU = 398600.4418e9          # m^3/s^2
RE = 6378.137e3             # m
J2, J3, J4 = 1.08262668e-3, -2.53265649e-6, -1.61962159e-6
OMEGA_E = 7.2921150e-5      # rad/s
RHO_REF = 6.45e-13          # kg/m^3 at 513 km (prop.yaml design case)
H_REF = 63.822e3            # m, local scale height of the configuration's exponential model
R_REF = RE + 513e3
F_WGS84 = 1 / 298.257223563
H_GEO_REF = 505.8e3         # m, mean WGS-84 geodetic altitude of the TLE orbit (EOSAT1_SERIES_BASELINE)
B_NOM = 77.9                # kg/m^2
T0 = datetime(2026, 8, 20, 12, 0, 0, tzinfo=timezone.utc)


def load_tle():
    o = yaml.safe_load((CFG / "orbit.yaml").read_text(encoding="utf-8"))
    return o["tle_line1"], o["tle_line2"], o


def sgp4_state(sat, t):
    jd, fr = jday(t.year, t.month, t.day, t.hour, t.minute, t.second + t.microsecond * 1e-6)
    e, r, v = sat.sgp4(jd, fr)
    if e:
        raise RuntimeError(f"sgp4 error {e}")
    return np.array(r) * 1e3, np.array(v) * 1e3


def gmst(t):
    jd = t.timestamp() / 86400.0 + 2440587.5
    T = (jd - 2451545.0) / 36525.0
    g = (280.46061837 + 360.98564736629 * (jd - 2451545.0) + 0.000387933 * T * T
         - T**3 / 38710000.0) % 360.0
    return math.radians(g)


def rot3(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])


def station_ecef(lat_deg, lon_deg, alt_km):
    f = 1 / 298.257223563
    e2 = 2 * f - f * f
    lat, lon = math.radians(lat_deg), math.radians(lon_deg)
    N = RE / math.sqrt(1 - e2 * math.sin(lat) ** 2)
    h = alt_km * 1e3
    return np.array([(N + h) * math.cos(lat) * math.cos(lon), (N + h) * math.cos(lat) * math.sin(lon),
                     (N * (1 - e2) + h) * math.sin(lat)])


# ------------------------------------------------------------------ dynamics
def accel(r, v, kdrag=1.0, b_nom=B_NOM, rho_scale=1.0, zonal=True, drag=True):
    """Acceleration (m/s^2): two-body, zonal J2-J4, drag (co-rotating atmosphere)."""
    x, y, z = r
    rn = math.sqrt(x * x + y * y + z * z)
    a = -MU * r / rn**3
    if zonal:
        zr2 = (z / rn) ** 2
        f2 = 1.5 * J2 * MU * RE**2 / rn**5
        a = a + f2 * np.array([x * (5 * zr2 - 1), y * (5 * zr2 - 1), z * (5 * zr2 - 3)])
        f3 = -2.5 * J3 * MU * RE**3 / rn**7
        a = a + f3 * np.array([x * (3 * z - 7 * z**3 / rn**2), y * (3 * z - 7 * z**3 / rn**2),
                               6 * z * z - 7 * z**4 / rn**2 - 0.6 * rn * rn])
        f4 = 1.875 * J4 * MU * RE**4 / rn**7
        a = a + f4 * np.array([x * (1 - 14 * zr2 + 21 * zr2 * zr2), y * (1 - 14 * zr2 + 21 * zr2 * zr2),
                               z * (5 - 70.0 / 3.0 * zr2 + 21 * zr2 * zr2)])
    if drag:
        # altitude above the WGS-84 ellipsoid to first order in the flattening. The reference density is
        # applied at the TLE orbit's mean WGS-84 geodetic altitude, 505.8 km (series baseline; the
        # configuration's "513 km" is measured on a 6371 km ellipsoid), so that the orbit-mean density
        # equals the prop.yaml design value and the decay equals the configuration's 37.5 m/day.
        h_geo = rn - RE * (1.0 - F_WGS84 * (z / rn) ** 2)
        rho = rho_scale * RHO_REF * math.exp(-(h_geo - H_GEO_REF) / H_REF)
        vrel = v - np.cross([0, 0, OMEGA_E], r)
        vr = np.linalg.norm(vrel)
        a = a - 0.5 * rho * vr * vrel * kdrag / b_nom
    return a


def potential(r):
    """Gravity potential (two-body + J2-J4) for checking accel by numerical gradient."""
    rn = np.linalg.norm(r)
    s = r[2] / rn
    P2 = 0.5 * (3 * s * s - 1)
    P3 = 0.5 * (5 * s**3 - 3 * s)
    P4 = (35 * s**4 - 30 * s * s + 3) / 8
    return MU / rn * (1 - J2 * (RE / rn) ** 2 * P2 - J3 * (RE / rn) ** 3 * P3 - J4 * (RE / rn) ** 4 * P4)


def eom(t, y, kdrag=1.0, rho_scale=1.0, zonal=True, drag=True):
    return np.concatenate([y[3:6], accel(y[:3], y[3:6], kdrag, B_NOM, rho_scale, zonal, drag)])


def propagate(y0, times, kdrag=1.0, rho_scale=1.0, zonal=True, drag=True, rtol=1e-11, atol=1e-4):
    sol = solve_ivp(eom, (times[0], times[-1]), y0, t_eval=times, method="DOP853",
                    args=(kdrag, rho_scale, zonal, drag), rtol=rtol, atol=atol)
    return sol.y.T


def _jac(r, v, kdrag, rho_scale, zonal, drag, est_drag):
    """d(accel)/d(r, v[, k]) by central differences."""
    n = 7 if est_drag else 6
    J = np.zeros((3, n))
    for i in range(3):
        h = 1.0
        dr = np.zeros(3); dr[i] = h
        J[:, i] = (accel(r + dr, v, kdrag, B_NOM, rho_scale, zonal, drag)
                   - accel(r - dr, v, kdrag, B_NOM, rho_scale, zonal, drag)) / (2 * h)
        hv = 1e-3
        dv = np.zeros(3); dv[i] = hv
        J[:, 3 + i] = (accel(r, v + dv, kdrag, B_NOM, rho_scale, zonal, drag)
                       - accel(r, v - dv, kdrag, B_NOM, rho_scale, zonal, drag)) / (2 * hv)
    if est_drag:
        hk = 1e-3
        J[:, 6] = (accel(r, v, kdrag + hk, B_NOM, rho_scale, zonal, drag)
                   - accel(r, v, kdrag - hk, B_NOM, rho_scale, zonal, drag)) / (2 * hk)
    return J


def eom_stm(t, y, n, rho_scale, zonal, drag):
    est_drag = n == 7
    r, v = y[:3], y[3:6]
    k = y[6] if est_drag else 1.0
    Phi = y[n:].reshape(n, n)
    A = np.zeros((n, n))
    A[0:3, 3:6] = np.eye(3)
    A[3:6, :] = _jac(r, v, k, rho_scale, zonal, drag, est_drag)
    dy = np.zeros_like(y)
    dy[:3] = v
    dy[3:6] = accel(r, v, k, B_NOM, rho_scale, zonal, drag)
    dy[n:] = (A @ Phi).ravel()
    return dy


def propagate_stm(x0, times, rho_scale=1.0, zonal=True, drag=True, rtol=1e-10, atol=1e-6):
    """x0: 6 (state) or 7 (state + drag scale k). Returns states (N, n), STMs (N, n, n)."""
    n = len(x0)
    y0 = np.concatenate([x0, np.eye(n).ravel()])
    sol = solve_ivp(eom_stm, (times[0], times[-1]), y0, t_eval=times, method="DOP853",
                    args=(n, rho_scale, zonal, drag), rtol=rtol, atol=atol)
    Y = sol.y.T
    return Y[:, :n], Y[:, n:].reshape(-1, n, n)


def ric_matrix(r, v):
    """Rows: radial, in-track (along-track), cross-track unit vectors."""
    rh = r / np.linalg.norm(r)
    ch = np.cross(r, v); ch /= np.linalg.norm(ch)
    ih = np.cross(ch, rh)
    return np.vstack([rh, ih, ch])


def batch_ls(x0, times, z, H_fn, W, P0inv=None, xbar=None, n_iter=8, **kw):
    """Gauss-Newton batch weighted least squares.

    z: list of measurement vectors; H_fn(t_index, state) -> (h, dh/dstate[6]) ;
    W: list of weight matrices. Returns x_hat, P, residuals (post-fit), history.
    """
    x = np.array(x0, float)
    n = len(x)
    hist = []
    for it in range(n_iter):
        X, PHI = propagate_stm(x, times, **kw)
        Lam = np.zeros((n, n)) if P0inv is None else P0inv.copy()
        N = np.zeros(n) if P0inv is None else P0inv @ (xbar - x)
        res = []
        for k in range(len(times)):
            if z[k] is None:
                res.append(None)
                continue
            h, Hs = H_fn(k, X[k])
            Hk = np.zeros((len(h), n))
            Hk[:, :6] = Hs
            Hx = Hk @ PHI[k]
            dz = z[k] - h
            Lam += Hx.T @ W[k] @ Hx
            N += Hx.T @ W[k] @ dz
            res.append(dz)
        dx = np.linalg.solve(Lam, N)
        x = x + dx
        hist.append(float(np.linalg.norm(dx[:3])))
        if np.linalg.norm(dx[:3]) < 1e-3 and it > 0:
            break
    P = np.linalg.inv(Lam)
    return x, P, res, hist


# ------------------------------------------------------------------ measurement generation
def sim_pdop(rng, n):
    """PDOP as the simulator draws it after the time to first fix: 1.2 + N(0, 0.3), clipped to [0.8, 6]
    (aocs_basic._tick_gyro_and_gps)."""
    return np.clip(1.2 + rng.normal(0.0, 0.3, n), 0.8, 6.0)


def gps_pos_measurements(R_true, rng, pdop=None, gm_sigma=0.0, gm_tau=1800.0, dt=8.0):
    """Simulator GPS position model: per-axis white noise 5 m x PDOP (aocs_basic._publish_gps_pvt),
    optionally plus a first-order Gauss-Markov error of steady-state sigma gm_sigma and time constant
    gm_tau (not in the simulator; used to show covariance realism)."""
    n = len(R_true)
    if pdop is None:
        pdop = sim_pdop(rng, n)
    noise = rng.normal(size=(n, 3)) * (5.0 * pdop)[:, None]
    if gm_sigma > 0:
        phi = math.exp(-dt / gm_tau)
        q = gm_sigma * math.sqrt(1 - phi * phi)
        b = rng.normal(0, gm_sigma, 3)
        gm = np.zeros((n, 3))
        for k in range(n):
            gm[k] = b
            b = phi * b + rng.normal(0, q, 3)
        noise = noise + gm
    return R_true + noise, pdop


def sgp4_truth(times_s, sat=None):
    if sat is None:
        l1, l2, _ = load_tle()
        sat = Satrec.twoline2rv(l1, l2)
    X = np.array([np.concatenate(sgp4_state(sat, T0 + timedelta(seconds=float(t)))) for t in times_s])
    return X, sat


# ------------------------------------------------------------------ ground range
def stations():
    _, _, o = load_tle()
    return [(g["name"], station_ecef(g["lat_deg"], g["lon_deg"], g["alt_km"]), g["lat_deg"], g["lon_deg"],
             g["min_elevation_deg"]) for g in o["ground_stations"]]


def station_inertial(ecef, t_s):
    th = gmst(T0 + timedelta(seconds=float(t_s)))
    return rot3(-th) @ ecef


def range_visibility(X, times, sta):
    """Boolean (N, n_sta) elevation >= mask, and the inertial station positions (N, n_sta, 3)."""
    N, S = len(times), len(sta)
    vis = np.zeros((N, S), bool)
    pos = np.zeros((N, S, 3))
    for k, t in enumerate(times):
        th = gmst(T0 + timedelta(seconds=float(t)))
        Rm = rot3(-th)
        for j, (_, ecef, lat, lon, mask) in enumerate(sta):
            p = Rm @ ecef
            la, lo = math.radians(lat), math.radians(lon)
            up = Rm @ np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])
            d = X[k, :3] - p
            el = math.degrees(math.asin(np.dot(d, up) / np.linalg.norm(d)))
            vis[k, j] = el >= mask
            pos[k, j] = p
    return vis, pos
