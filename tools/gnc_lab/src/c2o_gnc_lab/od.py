"""Orbit determination: batch weighted least squares and an extended Kalman filter
(books/S5 Chapters 6 and 7).

Dynamics: two-body plus zonal J2 (optionally J3, J4) in an inertial frame, constants from
``c2o_core.constants`` (EGM96 zonals, WGS-84 radius). The state-transition matrix comes
from the variational equations with the acceleration gradient G = da/dr taken by central
differences (the method of books/S5 ``ch07_odlib.py``), integrated together with the state
by scipy's DOP853.

Measurements:
  * ``gnss``  position (3) or position and velocity (6) fixes, inertial components (the
              receiver's ECEF fix rotated with the Earth rotation angle is an exact orthogonal
              map, so isotropic noise is unchanged);
  * ``range`` two-way range from a ground station (WGS-84 geodetic site rotated to inertial
              with the Earth rotation angle; light time ignored, as books/S5 does).

Batch: Gauss-Newton on the normal equations with an optional a-priori covariance, iterated
to convergence; returns the epoch state, its formal covariance, residual statistics and the
normalised RMS. EKF: sequential updates with state noise compensation (white acceleration of
spectral density sigma_a^2 per axis). Consistency: NEES / NIS and the chi-square band.

``gauss_newton`` is the generic solver; it is benchmarked on the NIST StRD nonlinear
regression problem Misra1a (certified values and standard deviations).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
from scipy.integrate import solve_ivp

from ._core import constants

MU = float(constants.MU_EARTH)
R_E = float(constants.R_EARTH_EQ)
J2, J3, J4 = float(constants.J2), float(constants.J3), float(constants.J4)
W_EARTH = float(constants.OMEGA_EARTH)
F_EARTH = float(constants.F_EARTH)


# ------------------------------------------------------------------ generic Gauss-Newton
def gauss_newton(model, jac, x0, y, sigma=1.0, max_iter: int = 100, tol: float = 1e-12,
                 lm: bool = True) -> dict:
    """Weighted nonlinear least squares min sum ((y - model(x)) / sigma)^2.

    Levenberg-Marquardt damping (``lm``) protects the first iterations from a poor start
    and switches off near the solution, so the converged point and covariance are the
    Gauss-Newton ones. Returns x, the covariance (J^T W J)^-1 scaled by the residual variance
    s^2 = RSS / (n - p) as NIST reports it (``cov_scaled``) and unscaled (``cov``).
    """
    x = np.asarray(x0, float).copy()
    y = np.asarray(y, float)
    w = 1.0 / np.broadcast_to(np.asarray(sigma, float), y.shape) ** 2
    lam = 1e-3 if lm else 0.0

    def cost(xx):
        r = y - model(xx)
        return float(np.sum(w * r * r))
    c = cost(x)
    it = 0
    for it in range(1, max_iter + 1):
        r = y - model(x)
        J = jac(x)
        N = (J.T * w) @ J
        g = (J.T * w) @ r
        D = np.diag(np.diag(N))
        while True:
            dx = np.linalg.solve(N + lam * D, g)
            c_new = cost(x + dx)
            if c_new <= c or lam == 0.0:
                break
            lam *= 10.0
            if lam > 1e12:
                break
        x = x + dx
        c_old, c = c, c_new
        lam = lam / 10.0 if lm else 0.0
        if np.all(np.abs(dx) <= tol * (np.abs(x) + tol)) or abs(c_old - c) <= tol * max(c, 1e-300):
            break
    r = y - model(x)
    J = jac(x)
    N = (J.T * w) @ J
    cov = np.linalg.inv(N)
    dof = len(y) - len(x)
    rss = float(np.sum(w * r * r))
    s2 = rss / dof if dof > 0 else float("nan")
    return {"x": x, "cov": cov, "cov_scaled": cov * s2, "rss": rss, "dof": dof,
            "residual_sd": math.sqrt(s2) if dof > 0 else float("nan"), "iterations": it}


# ------------------------------------------------------------------ dynamics
def accel(r: np.ndarray, zonals: int = 2) -> np.ndarray:
    """Two-body plus zonal harmonics J2..J4 (``zonals`` = 0, 2, 3 or 4)."""
    x, y, z = r
    r2 = float(r @ r)
    rn = math.sqrt(r2)
    a = -MU / (r2 * rn) * r
    if zonals >= 2:
        k = 1.5 * J2 * MU * R_E ** 2 / rn ** 5
        zz = 5.0 * z * z / r2
        a = a + k * np.array([x * (zz - 1.0), y * (zz - 1.0), z * (zz - 3.0)])
    if zonals >= 3:
        k3 = -2.5 * J3 * MU * R_E ** 3 / rn ** 7
        a = a + k3 * np.array([x * (3 * z - 7 * z ** 3 / r2), y * (3 * z - 7 * z ** 3 / r2),
                               6 * z * z - 7 * z ** 4 / r2 - 0.6 * r2])
    if zonals >= 4:
        k4 = 1.875 * J4 * MU * R_E ** 4 / rn ** 7
        z2 = z * z / r2
        a = a + k4 * np.array([x * (1 - 14 * z2 + 21 * z2 * z2), y * (1 - 14 * z2 + 21 * z2 * z2),
                               z * (5 - 70 * z2 / 3 + 21 * z2 * z2)])
    return a


def zonal_potential(r: np.ndarray, zonals: int = 2) -> float:
    """Zonal part of the geopotential, U = -(mu/r) sum J_n (R/r)^n P_n(sin phi) (independent
    route for the accelerations: a = grad U)."""
    rn = float(np.linalg.norm(r))
    s = r[2] / rn
    P = {2: (3 * s * s - 1) / 2, 3: (5 * s ** 3 - 3 * s) / 2, 4: (35 * s ** 4 - 30 * s * s + 3) / 8}
    J = {2: J2, 3: J3, 4: J4}
    return -MU / rn * sum(J[n] * (R_E / rn) ** n * P[n] for n in range(2, zonals + 1))


def accel_gradient(r: np.ndarray, zonals: int = 2, eps: float = 1.0) -> np.ndarray:
    G = np.zeros((3, 3))
    for j in range(3):
        d = np.zeros(3)
        d[j] = eps
        G[:, j] = (accel(r + d, zonals) - accel(r - d, zonals)) / (2 * eps)
    return G


def _rhs(t, y, zonals, stm):
    r, v = y[:3], y[3:6]
    out = np.empty_like(y)
    out[:3] = v
    out[3:6] = accel(r, zonals)
    if stm:
        Phi = y[6:].reshape(6, 6)
        F = np.zeros((6, 6))
        F[:3, 3:] = np.eye(3)
        F[3:, :3] = accel_gradient(r, zonals)
        out[6:] = (F @ Phi).ravel()
    return out


def propagate(x0, times, zonals: int = 2, stm: bool = False, t0: float = 0.0,
              rtol: float = 1e-11, atol: float = 1e-6):
    """States (N, 6) at ``times`` (s from the epoch t0); with ``stm`` also Phi (N, 6, 6)."""
    times = np.atleast_1d(np.asarray(times, float))
    y0 = np.asarray(x0, float)
    if stm:
        y0 = np.concatenate([y0, np.eye(6).ravel()])
    out_y = np.empty((len(times), len(y0)))
    uniq, inv = np.unique(times, return_inverse=True)
    uy = np.empty((len(uniq), len(y0)))
    for mask, sign in ((uniq >= t0, 1), (uniq < t0, -1)):
        if not mask.any():
            continue
        idx = np.nonzero(mask)[0]
        tt = uniq[idx][::sign]
        at0 = tt == t0
        uy[idx[::sign][at0]] = y0
        if at0.all():
            continue
        sol = solve_ivp(_rhs, (t0, float(tt[-1])), y0, method="DOP853", t_eval=tt, rtol=rtol,
                        atol=atol if not stm else np.concatenate([[atol] * 6, [1e-12] * 36]),
                        args=(zonals, stm))
        if not sol.success:
            raise RuntimeError(sol.message)
        uy[idx[::sign]] = sol.y.T
    out_y[:] = uy[inv]
    if stm:
        return out_y[:, :6], out_y[:, 6:].reshape(-1, 6, 6)
    return out_y[:, :6]


def ric_matrix(r, v) -> np.ndarray:
    """Rows: radial, in-track (along h x r), cross-track (orbit normal)."""
    r = np.asarray(r, float)
    h = np.cross(r, v)
    R = r / np.linalg.norm(r)
    Cc = h / np.linalg.norm(h)
    return np.vstack([R, np.cross(Cc, R), Cc])


def semi_major_axis(x) -> float:
    r = float(np.linalg.norm(x[:3]))
    v2 = float(np.asarray(x[3:6]) @ np.asarray(x[3:6]))
    return 1.0 / (2.0 / r - v2 / MU)


def mean_semi_major_axis(x0, zonals: int = 2, n: int = 721) -> float:
    """Average of the osculating a over one orbit of the J2 model (books/S5 P8.3 check)."""
    a0 = semi_major_axis(x0)
    T = 2 * math.pi * math.sqrt(a0 ** 3 / MU)
    xs = propagate(x0, np.linspace(0.0, T, n), zonals)
    return float(np.mean([semi_major_axis(s) for s in xs[:-1]]))


def circular_state(alt: float, inc: float, raan: float = 0.0, u: float = 0.0) -> np.ndarray:
    r = R_E + alt
    v = math.sqrt(MU / r)
    p = np.array([math.cos(raan), math.sin(raan), 0.0])
    q = np.array([-math.sin(raan) * math.cos(inc), math.cos(raan) * math.cos(inc), math.sin(inc)])
    return np.concatenate([r * (math.cos(u) * p + math.sin(u) * q),
                           v * (-math.sin(u) * p + math.cos(u) * q)])


# ------------------------------------------------------------------ measurements
@dataclass
class Station:
    name: str
    lat: float      # rad, geodetic
    lon: float      # rad
    alt: float      # m
    min_elevation: float = 0.0

    def ecef(self) -> np.ndarray:
        e2 = F_EARTH * (2 - F_EARTH)
        N = R_E / math.sqrt(1 - e2 * math.sin(self.lat) ** 2)
        return np.array([(N + self.alt) * math.cos(self.lat) * math.cos(self.lon),
                         (N + self.alt) * math.cos(self.lat) * math.sin(self.lon),
                         (N * (1 - e2) + self.alt) * math.sin(self.lat)])

    def eci(self, t: float, gmst0: float = 0.0) -> np.ndarray:
        g = gmst0 + W_EARTH * t
        c, s = math.cos(g), math.sin(g)
        e = self.ecef()
        return np.array([c * e[0] - s * e[1], s * e[0] + c * e[1], e[2]])

    def elevation(self, r_eci, t: float, gmst0: float = 0.0) -> float:
        rs = self.eci(t, gmst0)
        d = np.asarray(r_eci) - rs
        up = rs / np.linalg.norm(rs)            # geocentric up (adequate for a mask)
        return math.asin(float(d @ up) / float(np.linalg.norm(d)))


@dataclass
class Measurement:
    t: float
    kind: str                     # gnss_pos | gnss_pv | range
    value: np.ndarray
    sigma: np.ndarray
    station: Station | None = None


def predict(meas: Measurement, x: np.ndarray, gmst0: float = 0.0):
    """Predicted value and H (m x 6) for a measurement at state x (inertial)."""
    if meas.kind == "gnss_pos":
        H = np.hstack([np.eye(3), np.zeros((3, 3))])
        return x[:3].copy(), H
    if meas.kind == "gnss_pv":
        return x[:6].copy(), np.eye(6)
    if meas.kind == "range":
        rs = meas.station.eci(meas.t, gmst0)
        d = x[:3] - rs
        rho = float(np.linalg.norm(d))
        return np.array([rho]), np.hstack([d / rho, np.zeros(3)])[None, :]
    raise ValueError(f"unknown measurement kind {meas.kind!r}")


def simulate_measurements(truth_fn, times, kind: str, sigma, seed: int, stations=(),
                          gmst0: float = 0.0, sigma_vel: float | None = None) -> list[Measurement]:
    """Seeded measurements from a truth function t -> state (inertial)."""
    rng = np.random.default_rng(seed)
    out = []
    for t in times:
        x = truth_fn(t)
        if kind == "gnss_pos":
            s = np.full(3, sigma)
            out.append(Measurement(t, kind, x[:3] + rng.normal(0, sigma, 3), s))
        elif kind == "gnss_pv":
            s = np.concatenate([np.full(3, sigma), np.full(3, sigma_vel or sigma * 0.01)])
            out.append(Measurement(t, kind, x[:6] + rng.normal(0, 1, 6) * s, s))
        elif kind == "range":
            for st in stations:
                if st.elevation(x[:3], t, gmst0) >= st.min_elevation:
                    rho = float(np.linalg.norm(x[:3] - st.eci(t, gmst0)))
                    out.append(Measurement(t, kind, np.array([rho + rng.normal(0, sigma)]),
                                           np.array([sigma]), st))
        else:
            raise ValueError(kind)
    return out


# ------------------------------------------------------------------ batch least squares
@dataclass
class BatchResult:
    x0: np.ndarray
    P0: np.ndarray
    iterations: int
    residual_rms: float
    normalised_rms: float
    n_obs: int
    residuals: np.ndarray
    history: list = field(default_factory=list)

    def sigma_ric(self) -> np.ndarray:
        Rm = ric_matrix(self.x0[:3], self.x0[3:])
        return np.sqrt(np.diag(Rm @ self.P0[:3, :3] @ Rm.T))


def batch(measurements: list[Measurement], x_guess, zonals: int = 2, P_apriori=None,
          max_iter: int = 10, tol: float = 1e-4, gmst0: float = 0.0) -> BatchResult:
    """Batch weighted least squares for the epoch (t = 0) state."""
    x0 = np.asarray(x_guess, float).copy()
    xbar = x0.copy()
    times = np.array([m.t for m in measurements])
    hist = []
    it = 0
    for it in range(1, max_iter + 1):
        states, phis = propagate(x0, times, zonals, stm=True)
        N = np.zeros((6, 6))
        g = np.zeros(6)
        if P_apriori is not None:
            Pi = np.linalg.inv(P_apriori)
            N += Pi
            g += Pi @ (xbar - x0)
        res, nres = [], []
        for m, x, Phi in zip(measurements, states, phis):
            yh, H = predict(m, x, gmst0)
            Hx = H @ Phi
            r = m.value - yh
            Wd = 1.0 / m.sigma ** 2
            N += (Hx.T * Wd) @ Hx
            g += (Hx.T * Wd) @ r
            res.extend(r.tolist())
            nres.extend((r / m.sigma).tolist())
        dx = np.linalg.solve(N, g)
        x0 = x0 + dx
        hist.append({"iteration": it, "dx_norm_m": float(np.linalg.norm(dx[:3])),
                     "rms": float(np.sqrt(np.mean(np.square(res))))})
        if np.linalg.norm(dx[:3]) < tol:
            break
    # residuals at the solution
    states = propagate(x0, times, zonals)
    res, nres = [], []
    for m, x in zip(measurements, states):
        yh, _ = predict(m, x, gmst0)
        r = m.value - yh
        res.extend(r.tolist())
        nres.extend((r / m.sigma).tolist())
    res = np.array(res)
    return BatchResult(x0, np.linalg.inv(N), it, float(np.sqrt(np.mean(res ** 2))),
                       float(np.sqrt(np.mean(np.square(nres)))), len(res), res, hist)


def covariance_analysis(measurements: list[Measurement], x_ref, zonals: int = 2,
                        gmst0: float = 0.0) -> np.ndarray:
    """Formal epoch covariance (H^T W H)^-1 on the reference trajectory, no estimation."""
    times = np.array([m.t for m in measurements])
    states, phis = propagate(x_ref, times, zonals, stm=True)
    N = np.zeros((6, 6))
    for m, x, Phi in zip(measurements, states, phis):
        _, H = predict(m, x, gmst0)
        Hx = H @ Phi
        N += (Hx.T * (1.0 / m.sigma ** 2)) @ Hx
    return np.linalg.inv(N)


def map_covariance(P0, x0, t: float, zonals: int = 2) -> tuple[np.ndarray, np.ndarray]:
    """State and covariance mapped from the epoch to time t by the STM."""
    xs, phis = propagate(x0, [t], zonals, stm=True)
    Phi = phis[0]
    return xs[0], Phi @ P0 @ Phi.T


# ------------------------------------------------------------------ EKF
@dataclass
class EKFResult:
    times: np.ndarray
    states: np.ndarray
    covariances: np.ndarray
    nis: np.ndarray
    nis_dof: np.ndarray


def snc_q(sigma_a: float, dt: float) -> np.ndarray:
    """Process noise of a white acceleration with spectral density sigma_a^2 per axis."""
    q = sigma_a ** 2
    Qd = np.zeros((6, 6))
    Qd[:3, :3] = q * dt ** 3 / 3 * np.eye(3)
    Qd[:3, 3:] = Qd[3:, :3] = q * dt ** 2 / 2 * np.eye(3)
    Qd[3:, 3:] = q * dt * np.eye(3)
    return Qd


def ekf(measurements: list[Measurement], x0, P0, sigma_a: float, zonals: int = 2,
        gmst0: float = 0.0) -> EKFResult:
    """Extended Kalman filter, Joseph update, SNC process noise between measurement times."""
    x = np.asarray(x0, float).copy()
    P = np.asarray(P0, float).copy()
    t = 0.0
    T, X, PP, NIS, DOF = [], [], [], [], []
    for m in sorted(measurements, key=lambda mm: mm.t):
        dt = m.t - t
        if dt > 0:
            xs, phis = propagate(x, [dt], zonals, stm=True)
            x, Phi = xs[0], phis[0]
            P = Phi @ P @ Phi.T + snc_q(sigma_a, dt)
            t = m.t
        yh, H = predict(m, x, gmst0)
        R = np.diag(m.sigma ** 2)
        S = H @ P @ H.T + R
        nu = m.value - yh
        K = P @ H.T @ np.linalg.inv(S)
        x = x + K @ nu
        IKH = np.eye(6) - K @ H
        P = IKH @ P @ IKH.T + K @ R @ K.T
        T.append(t)
        X.append(x.copy())
        PP.append(P.copy())
        NIS.append(float(nu @ np.linalg.solve(S, nu)))
        DOF.append(len(nu))
    return EKFResult(np.array(T), np.array(X), np.array(PP), np.array(NIS), np.array(DOF))


def nees(err, P) -> float:
    err = np.asarray(err, float)
    return float(err @ np.linalg.solve(P, err))
