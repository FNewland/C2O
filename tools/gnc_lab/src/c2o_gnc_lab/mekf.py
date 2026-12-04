"""Multiplicative extended Kalman filter with gyro bias (books/S4 Chapter 8).

State: attitude quaternion (scalar last, inertial -> body) and gyro bias b (rad/s); error
state x = [dtheta (body rotation vector), db]. Truth model of the gyro:

    omega_meas = omega + b + n_v,     db/dt = -b / tau + n_u      (first-order Gauss-Markov)

with angle random walk sigma_v (rad/sqrt(s)) and steady-state bias sigma_b over correlation
time tau (n_u spectral density 2 sigma_b^2 / tau). ``tau = inf`` gives the random-walk bias
of Farrenkopf's model with rate random walk sigma_u (rad/s^1.5).

Discrete error model over a step dt (books/S4 WE8.1):

    Phi = [[I - [w x] dt, -I dt], [0, exp(-dt/tau) I]],  Qd = diag(sigma_v^2 dt, q_b dt)

and optionally the exact single-axis Q of the random-walk case (cross terms in dt^2, dt^3),
which the published benchmark (Markley 2000) uses. Updates: star-tracker quaternion
(H = [I 0]), unit-vector observation (H = [[b_hat x], 0]), Joseph form, chi-square gate on
the innovation, reset q <- dq(dtheta) (x) q.

``steady_state_axis`` solves the single-axis discrete Riccati equation (scipy
``solve_discrete_are``); it is the analytic route the closed-loop filter is checked against.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
from scipy.linalg import solve_discrete_are
from scipy.stats import chi2

from . import quat as Q


# ------------------------------------------------------------------ single-axis analysis
def bias_driving_density(sigma_b: float | None = None, tau: float | None = None,
                         sigma_u: float | None = None) -> float:
    """Spectral density q_b of the bias driving noise, (rad/s)^2/s."""
    if sigma_u is not None:
        return sigma_u ** 2
    if sigma_b is None or tau is None:
        raise ValueError("give sigma_u, or sigma_b and tau")
    return 2.0 * sigma_b ** 2 / tau


def axis_model(sigma_v: float, dt: float, sigma_b: float | None = None, tau: float | None = None,
               sigma_u: float | None = None, exact_q: bool = False):
    """(Phi, Qd) of the single-axis [angle, bias] model."""
    qb = bias_driving_density(sigma_b, tau, sigma_u)
    a = 1.0 if (tau is None or not math.isfinite(tau)) else math.exp(-dt / tau)
    Phi = np.array([[1.0, -dt], [0.0, a]])
    if exact_q:
        if a != 1.0:
            raise ValueError("exact_q is the random-walk (tau = inf) discretisation")
        Qd = np.array([[sigma_v ** 2 * dt + qb * dt ** 3 / 3.0, -qb * dt ** 2 / 2.0],
                       [-qb * dt ** 2 / 2.0, qb * dt]])
    else:
        Qd = np.diag([sigma_v ** 2 * dt, qb * dt])
    return Phi, Qd


@dataclass
class AxisSteadyState:
    prior_angle: float      # rad, 1 sigma just before an update
    post_angle: float       # rad, 1 sigma just after an update
    prior_bias: float       # rad/s
    post_bias: float        # rad/s
    gain_angle: float       # steady-state Kalman gain on the angle

    def to_dict(self, unit: float = 1.0) -> dict:
        return {"prior_angle": self.prior_angle / unit, "post_angle": self.post_angle / unit,
                "prior_bias_rad_s": self.prior_bias, "post_bias_rad_s": self.post_bias,
                "gain_angle": self.gain_angle}


def steady_state_axis(sigma_v: float, sigma_meas: float, dt: float, sigma_b: float | None = None,
                      tau: float | None = None, sigma_u: float | None = None,
                      exact_q: bool = False) -> AxisSteadyState:
    """Steady-state single-axis filter by the discrete algebraic Riccati equation."""
    Phi, Qd = axis_model(sigma_v, dt, sigma_b, tau, sigma_u, exact_q)
    H = np.array([[1.0, 0.0]])
    R = np.array([[sigma_meas ** 2]])
    Pm = solve_discrete_are(Phi.T, H.T, Qd, R)
    K = Pm @ H.T / float((H @ Pm @ H.T + R)[0, 0])
    Pp = (np.eye(2) - K @ H) @ Pm
    return AxisSteadyState(math.sqrt(Pm[0, 0]), math.sqrt(Pp[0, 0]), math.sqrt(Pm[1, 1]),
                           math.sqrt(Pp[1, 1]), float(K[0, 0]))


def steady_state_iterated(sigma_v: float, sigma_meas: float, dt: float, n_steps: int = 20000,
                          sigma_b: float | None = None, tau: float | None = None,
                          sigma_u: float | None = None, exact_q: bool = False,
                          p0_angle: float = 1e-2, p0_bias: float = 1e-5) -> AxisSteadyState:
    """Independent route: iterate the covariance recursion until it stops changing."""
    Phi, Qd = axis_model(sigma_v, dt, sigma_b, tau, sigma_u, exact_q)
    P = np.diag([p0_angle ** 2, p0_bias ** 2])
    for _ in range(n_steps):
        Pm = Phi @ P @ Phi.T + Qd
        k = Pm[:, 0] / (Pm[0, 0] + sigma_meas ** 2)
        P = Pm - np.outer(k, Pm[0, :])
    return AxisSteadyState(math.sqrt(Pm[0, 0]), math.sqrt(P[0, 0]), math.sqrt(Pm[1, 1]),
                           math.sqrt(P[1, 1]), float(k[0]))


def continuous_closed_form(sigma_v: float, sigma_meas: float, dt: float,
                           sigma_u: float) -> float:
    """Farrenkopf-type continuous limit of the angle sigma (books/S4 WE8.1 closed form):
    sqrt( sqrt(r) sqrt(sigma_v^2 + 2 sigma_u sqrt(r)) ), r = sigma_meas^2 dt."""
    r = sigma_meas ** 2 * dt
    return math.sqrt(math.sqrt(r) * math.sqrt(sigma_v ** 2 + 2.0 * sigma_u * math.sqrt(r)))


def coast_sigma(p0_angle: float, p0_bias: float, t: float, sigma_v: float,
                sigma_u: float = 0.0, p0_cross: float = 0.0) -> float:
    """Angle sigma after coasting ``t`` s on the gyro (no updates), random-walk bias:
    p(t) = p0 - 2 p0_tb t + pb t^2 + sigma_v^2 t + sigma_u^2 t^3 / 3 (books/S4 WE8.4)."""
    p = (p0_angle ** 2 - 2.0 * p0_cross * t + p0_bias ** 2 * t * t + sigma_v ** 2 * t
         + sigma_u ** 2 * t ** 3 / 3.0)
    return math.sqrt(max(p, 0.0))


def measurement_sigma(nea: float, n_average: int = 1, floor: float = 0.0) -> float:
    """Per-fix star-tracker sigma: sqrt(NEA^2 / n + floor^2) (books/S4 Table 8.1)."""
    return math.sqrt(nea ** 2 / n_average + floor ** 2)


def chi2_band(dof: int, runs: int, confidence: float = 0.95) -> tuple[float, float]:
    """Two-sided acceptance band of the run-averaged NEES (Bar-Shalom): chi2(dof runs)/runs."""
    a = (1.0 - confidence) / 2.0
    n = dof * runs
    return float(chi2.ppf(a, n) / runs), float(chi2.ppf(1 - a, n) / runs)


def gate_threshold(dof: int, false_alarm: float) -> float:
    return float(chi2.isf(false_alarm, dof))


# ------------------------------------------------------------------ the filter
@dataclass
class GyroModel:
    arw: float                  # sigma_v, rad/sqrt(s)
    bias_sigma: float = 0.0     # steady-state bias sigma, rad/s
    bias_tau: float = math.inf  # s; inf = random walk with rrw
    rrw: float = 0.0            # sigma_u, rad/s^1.5 (random-walk case)

    @property
    def q_bias(self) -> float:
        if math.isfinite(self.bias_tau):
            return 2.0 * self.bias_sigma ** 2 / self.bias_tau
        return self.rrw ** 2


@dataclass
class MEKF:
    gyro: GyroModel
    q: np.ndarray = field(default_factory=lambda: np.array([0.0, 0.0, 0.0, 1.0]))
    b: np.ndarray = field(default_factory=lambda: np.zeros(3))
    P: np.ndarray = field(default_factory=lambda: np.diag([1e-4] * 3 + [1e-10] * 3))
    gate: float | None = None           # chi-square gate on the innovation (None = off)
    rejections: int = 0
    last_nis: float = float("nan")

    def propagate(self, omega_meas, dt: float) -> None:
        w = np.asarray(omega_meas, float) - self.b
        self.q = Q.propagate(self.q, w, dt)
        g = self.gyro
        a = math.exp(-dt / g.bias_tau) if math.isfinite(g.bias_tau) else 1.0
        self.b = a * self.b
        Phi = np.eye(6)
        Phi[:3, :3] = np.eye(3) - Q.skew(w) * dt
        Phi[:3, 3:] = -np.eye(3) * dt
        Phi[3:, 3:] = a * np.eye(3)
        Qd = np.diag([g.arw ** 2 * dt] * 3 + [g.q_bias * dt] * 3)
        self.P = Phi @ self.P @ Phi.T + Qd

    def _update(self, nu, H, R) -> bool:
        S = H @ self.P @ H.T + R
        Sinv = np.linalg.inv(S)
        d2 = float(nu @ Sinv @ nu)
        self.last_nis = d2
        if self.gate is not None and d2 > self.gate:
            self.rejections += 1
            return False
        K = self.P @ H.T @ Sinv
        dx = K @ nu
        IKH = np.eye(6) - K @ H
        self.P = IKH @ self.P @ IKH.T + K @ R @ K.T
        self.q = Q.normalize(Q.qmul(Q.from_rotvec(dx[:3]), self.q))
        self.b = self.b + dx[3:]
        return True

    def update_quaternion(self, q_meas, R) -> bool:
        """Star-tracker attitude (already in body axes); R is 3x3 (rad^2) in body axes."""
        nu = Q.error(q_meas, self.q)
        H = np.hstack([np.eye(3), np.zeros((3, 3))])
        return self._update(nu, H, np.asarray(R, float))

    def update_vector(self, b_meas, r_ref, sigma: float) -> bool:
        """Unit-vector observation b = A r with isotropic noise ``sigma`` (rad)."""
        bh = Q.dcm(self.q) @ np.asarray(r_ref, float)
        bh = bh / np.linalg.norm(bh)
        bm = np.asarray(b_meas, float) / np.linalg.norm(b_meas)
        H = np.hstack([Q.skew(bh), np.zeros((3, 3))])
        R = sigma ** 2 * (np.eye(3) - np.outer(bh, bh)) + 1e-12 * sigma ** 2 * np.eye(3)
        return self._update(bm - bh, H, R)

    def knowledge_3sigma(self) -> float:
        """3 sqrt(tr P_theta), rad (the simulator's reported knowledge)."""
        return 3.0 * math.sqrt(float(np.trace(self.P[:3, :3])))


def tracker_covariance(boresight_body, nea_cross: float, nea_roll: float) -> np.ndarray:
    """Body-axes covariance of one tracker's attitude: nea_roll about the boresight,
    nea_cross across it."""
    z = np.asarray(boresight_body, float)
    z = z / np.linalg.norm(z)
    return nea_cross ** 2 * (np.eye(3) - np.outer(z, z)) + nea_roll ** 2 * np.outer(z, z)


def fuse_trackers(covs) -> np.ndarray:
    """Information-weighted fusion of independent tracker covariances."""
    return np.linalg.inv(sum(np.linalg.inv(c) for c in covs))


# ------------------------------------------------------------------ Monte Carlo consistency
def nees_run(gyro_truth: GyroModel, gyro_filter: GyroModel, sigma_meas: float, rate,
             duration: float, dt: float, seed: int, meas_every: int = 1,
             p0_angle: float = 0.01 * Q.DEG, p0_bias: float | None = None) -> dict:
    """One seeded run of the filter against a simulated truth at constant body rate.

    The truth bias follows the truth gyro model; star-tracker fixes carry isotropic noise
    ``sigma_meas``. Returns the NEES time series (6 dof) and the final errors.
    """
    rng = np.random.default_rng(seed)
    gt, gf = gyro_truth, gyro_filter
    sb0 = gt.bias_sigma if math.isfinite(gt.bias_tau) else 0.0
    b_true = rng.normal(0.0, sb0, 3) if sb0 else np.zeros(3)
    q_true = Q.random_quaternion(rng)
    pb = p0_bias if p0_bias is not None else max(gf.bias_sigma, 1e-9)
    f = MEKF(gf, P=np.diag([p0_angle ** 2] * 3 + [pb ** 2] * 3))
    f.q = Q.normalize(Q.qmul(Q.from_rotvec(rng.normal(0.0, p0_angle, 3)), q_true))
    f.b = b_true + rng.normal(0.0, pb, 3)
    w = np.asarray(rate, float)
    a = math.exp(-dt / gt.bias_tau) if math.isfinite(gt.bias_tau) else 1.0
    qb_sd = math.sqrt(gt.q_bias * dt) if not math.isfinite(gt.bias_tau) else \
        gt.bias_sigma * math.sqrt(1.0 - a * a)
    nees = []
    n = int(round(duration / dt))
    for k in range(n):
        # gyro sample over the step: mean rate + bias + ARW averaged over dt
        meas = w + b_true + rng.normal(0.0, gt.arw / math.sqrt(dt), 3)
        q_true = Q.propagate(q_true, w, dt)
        b_true = a * b_true + rng.normal(0.0, qb_sd, 3)
        f.propagate(meas, dt)
        if (k + 1) % meas_every == 0:
            qm = Q.normalize(Q.qmul(Q.from_rotvec(rng.normal(0.0, sigma_meas, 3)), q_true))
            f.update_quaternion(qm, sigma_meas ** 2 * np.eye(3))
        e = np.concatenate([Q.error(q_true, f.q), b_true - f.b])
        nees.append(float(e @ np.linalg.solve(f.P, e)))
    return {"nees": np.array(nees), "angle_error": Q.error(q_true, f.q),
            "bias_error": b_true - f.b, "P": f.P.copy(), "seed": seed}
