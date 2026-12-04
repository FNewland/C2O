"""Closed-loop attitude simulation: rigid body with reaction wheels, environment, sensors,
estimator and control laws (books/S4 Chapters 3, 9, 10 and 13).

Truth model
  * rigid body with N wheels, body momentum H = I omega + A h_w,
    I omega' = tau_ext + tau_mtq - A tau_w - omega x (I omega + A h_w),  h_w' = tau_w;
  * attitude quaternion (scalar last, inertial -> body) with q' = 1/2 Omega(omega) q;
  * fixed-step classical Runge-Kutta (RK4), step ``h``; torques are held over a step
    (zero-order hold), as the EOSAT-1 simulator does (books/S4 WE13.4).

Environment (reused from tool T8 ``c2o_adcsbud`` through its API)
  * geomagnetic field: ``c2o_adcsbud.env.field_model`` (simulator tilted dipole, IGRF-14
    dipole or full IGRF-14) evaluated in ECI with the Earth rotation angle;
  * disturbance torques at the actual attitude: ``torques.gravity_gradient_vector``,
    ``torques.magnetic_torque_vector`` and the aerodynamic and SRP plate forces with the arms,
    pressure and field of ``profile.model_preset('sim' | 'worst')``;
  * cylindrical eclipse ``env.eclipse_cylindrical``.

Orbit: circular Keplerian orbit (radius, inclination, RAAN, initial argument of latitude) with
the Sun fixed at a given beta angle for the run, the geometry of books/S4 ``sim_harness``;
or an SGP4 track of a TLE (``c2o_core.orbit.propagate_sgp4``).

Sensors: gyro (angle random walk + first-order Gauss-Markov bias), one or two star trackers
(NEA across and about the boresight), magnetometer (white noise, optional IIR filter on the
differenced field as in the simulator's B-dot pipeline).

Modes: ``detumble`` (B-dot), ``point`` (quaternion PD on the nadir or an inertial reference,
truth or MEKF attitude), ``desat`` (cross-product dump while the wheels hold the attitude).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from . import control as C
from . import mekf as M
from . import quat as Q
from ._core import constants

from c2o_adcsbud import env as adenv          # noqa: E402  (tool T8, MIT)
from c2o_adcsbud import profile as adprofile  # noqa: E402
from c2o_adcsbud import torques as adtorques  # noqa: E402
from c2o_adcsbud import wheels as adwheels    # noqa: E402

MU = float(constants.MU_EARTH)
R_E = float(constants.R_EARTH_EQ)
W_EARTH = float(constants.OMEGA_EARTH)
DEG = Q.DEG


# ------------------------------------------------------------------ orbit and environment
@dataclass
class CircularOrbit:
    altitude: float
    inclination: float
    raan: float = 0.0
    u0: float = 0.0
    gmst0: float = 0.0
    beta: float = 0.0            # Sun elevation above the orbit plane, rad
    sun_phase: float = 0.0       # Sun azimuth in the orbit plane from the node, rad
    r_earth: float = R_E
    mu: float = MU

    def __post_init__(self):
        self.r = self.r_earth + self.altitude
        self.n = math.sqrt(self.mu / self.r ** 3)
        self.v = math.sqrt(self.mu / self.r)
        cO, sO = math.cos(self.raan), math.sin(self.raan)
        ci, si = math.cos(self.inclination), math.sin(self.inclination)
        self.p = np.array([cO, sO, 0.0])                     # node line
        self.q = np.array([-sO * ci, cO * ci, si])           # 90 deg ahead in the plane
        self.h = Q.cross3(self.p, self.q)
        self.sun = (math.cos(self.beta) * (math.cos(self.sun_phase) * self.p
                                           + math.sin(self.sun_phase) * self.q)
                    + math.sin(self.beta) * self.h)

    @property
    def period(self) -> float:
        return 2.0 * math.pi / self.n

    def state(self, t: float) -> tuple[np.ndarray, np.ndarray]:
        u = self.u0 + self.n * t
        r = self.r * (math.cos(u) * self.p + math.sin(u) * self.q)
        v = self.v * (-math.sin(u) * self.p + math.cos(u) * self.q)
        return r, v

    def gmst(self, t: float) -> float:
        return self.gmst0 + W_EARTH * t

    def sun_eci(self, t: float) -> np.ndarray:
        return self.sun


@dataclass
class Environment:
    orbit: CircularOrbit
    field_name: str = "sim_tilted_dipole"
    field_year: float = 2026.0
    disturbances: str | None = None        # None, "sim" or "worst" (adcsbud presets)
    rho: float = 0.0
    cd: float = 2.2
    drag_area: float = 0.0
    cp_offset: float = 0.0
    srp_area: float = 0.0
    cr: float = 1.0
    srp_offset: float = 0.05
    residual_dipole: tuple = (0.0, 0.0, 0.0)
    include: tuple = ("gg", "aero", "srp", "mag")
    constant_torque: tuple = (0.0, 0.0, 0.0)   # body-frame bias torque, N m (test cases)

    def __post_init__(self):
        self.field = adenv.field_model(self.field_name, year=self.field_year)
        self.model = None
        if self.disturbances:
            self.model = adprofile.model_preset(
                self.disturbances, np.eye(3), self.residual_dipole, self.rho, self.cd,
                self.drag_area, self.cp_offset, self.srp_area, self.cr, self.srp_offset,
                year=self.field_year)

    def b_eci(self, t: float, r=None) -> np.ndarray:
        if r is None:
            r, _ = self.orbit.state(t)
        return self.field.eci(r, self.orbit.gmst(t))

    def torque(self, t: float, Cb: np.ndarray, inertia: np.ndarray) -> np.ndarray:
        """External disturbance torque in body axes at attitude matrix ``Cb``."""
        if self.model is None:
            return np.array(self.constant_torque, float)
        r, v = self.orbit.state(t)
        R = float(np.linalg.norm(r))
        tau = np.array(self.constant_torque, float)
        m = self.model
        if "gg" in self.include:
            tau += adtorques.gravity_gradient_vector(Cb @ (-r / R), inertia, R)
        if "aero" in self.include and m.rho:
            vb = Cb @ v
            f = -0.5 * m.rho * float(np.linalg.norm(vb)) * m.cd * m.drag_area * vb
            tau += Q.cross3(m.aero_arm, f)
        if "srp" in self.include and m.srp_area:
            s = self.orbit.sun_eci(t)
            if not adenv.eclipse_cylindrical(r, s):
                tau += Q.cross3(m.srp_arm, -m.srp_pressure * m.cr * m.srp_area * (Cb @ s))
        if "mag" in self.include:
            tau += adtorques.magnetic_torque_vector(m.residual_dipole, Cb @ self.b_eci(t, r))
        return tau


# ------------------------------------------------------------------ spacecraft
@dataclass
class Spacecraft:
    inertia: np.ndarray
    wheel_axes: np.ndarray | None = None          # 3 x N
    wheel_inertia: float = 5.2e-5
    wheel_max_torque: float = 2e-3
    wheel_max_momentum: float = 0.03
    wheel_bias: np.ndarray | None = None          # N, initial wheel momentum (N m s)
    rod_max_dipole: float = 1.6
    rod_mask: tuple = (1, 1, 1)

    def __post_init__(self):
        self.inertia = np.asarray(self.inertia, float)
        self.inv_inertia = np.linalg.inv(self.inertia)
        if self.wheel_axes is not None:
            self.wheel_axes = np.asarray(self.wheel_axes, float)
            self.alloc = C.allocation_matrix(self.wheel_axes)

    @property
    def n_wheels(self) -> int:
        return 0 if self.wheel_axes is None else self.wheel_axes.shape[1]


def eosat1_pyramid(elevation_deg: float = 30.0) -> np.ndarray:
    return adwheels.pyramid(math.radians(elevation_deg))


# ------------------------------------------------------------------ sensors
@dataclass
class Sensors:
    gyro_arw: float = 0.0                 # rad/sqrt(s)
    gyro_bias_sigma: float = 0.0          # rad/s
    gyro_bias_tau: float = 1800.0         # s
    st_boresights: tuple = ((0.0, 0.0, 1.0),)
    st_nea_cross: float = 0.0             # rad 1 sigma
    st_nea_roll: float = 0.0
    st_bias: tuple = (0.0, 0.0, 0.0)      # fixed misalignment, rad (body rotation vector)
    mag_sigma: float = 0.0                # T per axis
    mag_period: float = 1.0               # s, magnetometer sample period
    bdot_filter: float | None = None      # IIR weight on the new sample (simulator: 0.3)

    def st_covariance(self) -> np.ndarray:
        covs = [M.tracker_covariance(b, max(self.st_nea_cross, 1e-12), max(self.st_nea_roll, 1e-12))
                for b in self.st_boresights]
        return M.fuse_trackers(covs)


# ------------------------------------------------------------------ simulation
@dataclass
class ModeSettings:
    mode: str = "point"                    # detumble | point | desat
    omega_n: float = 0.04
    zeta: float = 0.7
    rate_cap: float = 0.5 * DEG
    reference: str = "nadir"               # nadir | inertial
    q_ref_inertial: tuple = (0.0, 0.0, 0.0, 1.0)
    estimator: str = "truth"               # truth | mekf
    bdot_gain: float = 5e5
    exit_rate: float = 0.5 * DEG
    exit_hold: float = 30.0
    desat_gain: float = 0.002
    desat_deadband: float = 5e-4
    feedforward: bool = True
    integral: bool = False                 # slow integral term (FINE): Ki = Kp omega_n / 8


@dataclass
class SimResult:
    t: np.ndarray
    omega: np.ndarray
    pointing_error: np.ndarray        # true vs reference, rad (body rotation vector)
    knowledge_error: np.ndarray       # true vs estimate, rad
    control_error: np.ndarray         # estimate vs reference, rad
    h_wheels: np.ndarray              # body-frame wheel momentum, N m s
    dipole: np.ndarray
    exit_time: float | None
    seed: int | None
    notes: dict = field(default_factory=dict)

    def stats(self, t_from: float = 0.0, which: str = "pointing_error") -> dict:
        sel = self.t >= t_from
        e = getattr(self, which)[sel]
        if len(e) == 0:
            return {}
        tot = np.linalg.norm(e, axis=1)
        return {"n": int(len(e)), "mean_rad": e.mean(axis=0).tolist(), "std_rad": e.std(axis=0).tolist(),
                "rms_rad": np.sqrt((e ** 2).mean(axis=0)).tolist(),
                "total_mean_rad": float(tot.mean()), "total_p9973_rad": float(np.percentile(tot, 99.73)),
                "total_max_rad": float(tot.max()),
                "axis_p9973_rad": np.percentile(np.abs(e), 99.73, axis=0).tolist()}


def _rk4(q, w, hw, h, sc: Spacecraft, tau_body, tau_w):
    I, Ii = sc.inertia, sc.inv_inertia
    A = sc.wheel_axes

    def f(q_, w_, hw_):
        Hw = A @ hw_ if A is not None else np.zeros(3)
        tw = A @ tau_w if A is not None else np.zeros(3)
        wd = Ii @ (tau_body - tw - Q.cross3(w_, I @ w_ + Hw))
        return Q.qdot(q_, w_), wd, tau_w
    k1 = f(q, w, hw)
    k2 = f(q + h / 2 * k1[0], w + h / 2 * k1[1], hw + h / 2 * k1[2])
    k3 = f(q + h / 2 * k2[0], w + h / 2 * k2[1], hw + h / 2 * k2[2])
    k4 = f(q + h * k3[0], w + h * k3[1], hw + h * k3[2])
    q = q + h / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
    w = w + h / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
    hw = hw + h / 6 * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2])
    return q / np.linalg.norm(q), w, hw


def reference(t: float, env: Environment, ms: ModeSettings):
    """Reference quaternion and reference rate (body axes of the reference)."""
    if ms.reference == "inertial":
        return Q.normalize(ms.q_ref_inertial), np.zeros(3)
    r, v = env.orbit.state(t)
    n = float(np.linalg.norm(Q.cross3(r, v))) / float(r @ r)
    return Q.nadir_attitude(r, v), Q.BODY_FROM_LVLH_EOSAT1 @ np.array([0.0, -n, 0.0])


def simulate(sc: Spacecraft, env: Environment, ms: ModeSettings, sensors: Sensors | None = None,
             q0=None, omega0=(0.0, 0.0, 0.0), duration: float = 600.0, h: float = 0.5,
             ctrl_dt: float = 1.0, seed: int | None = 0, record_every: int = 1,
             gyro_model_filter: M.GyroModel | None = None, stop_on_exit: bool = True) -> SimResult:
    """Run one closed-loop case. ``ctrl_dt`` must be a multiple of ``h``."""
    rng = np.random.default_rng(seed)
    sens = sensors or Sensors()
    nsub = max(1, int(round(ctrl_dt / h)))
    if ms.reference == "nadir" and q0 is None:
        q0 = reference(0.0, env, ms)[0]
    q = Q.normalize(q0 if q0 is not None else [0, 0, 0, 1.0])
    w = np.asarray(omega0, float)
    hw = np.zeros(sc.n_wheels) if sc.wheel_bias is None else np.asarray(sc.wheel_bias, float).copy()
    b_gyro = rng.normal(0.0, sens.gyro_bias_sigma, 3) if sens.gyro_bias_sigma else np.zeros(3)
    a_b = math.exp(-ctrl_dt / sens.gyro_bias_tau) if sens.gyro_bias_tau else 1.0
    st_R = sens.st_covariance() if (sens.st_nea_cross or sens.st_nea_roll) else 1e-16 * np.eye(3)
    st_L = np.linalg.cholesky(st_R)
    filt = None
    if ms.estimator == "mekf":
        gm = gyro_model_filter or M.GyroModel(max(sens.gyro_arw, 1e-9), sens.gyro_bias_sigma,
                                              sens.gyro_bias_tau)
        p0 = 30.0 * Q.ARCSEC
        filt = M.MEKF(gm, P=np.diag([p0 ** 2] * 3 + [max(sens.gyro_bias_sigma, 1e-8) ** 2] * 3))
        filt.q = Q.normalize(Q.qmul(Q.from_rotvec(rng.normal(0.0, p0, 3)), q))
    st_bias_q = Q.from_rotvec(sens.st_bias)
    n_ctrl = int(math.ceil(duration / ctrl_dt))
    rec = {k: [] for k in ("t", "omega", "pe", "ke", "ce", "hw", "m")}
    tau_c = np.zeros(3)
    tau_w = np.zeros(sc.n_wheels)
    m_cmd = np.zeros(3)
    b_prev, bdot_f, b_held = None, np.zeros(3), None
    hold, t_exit = 0.0, None
    t = 0.0
    q_est, w_est = q.copy(), w.copy()
    integ = np.zeros(3)
    n_mag =max(1, int(round(sens.mag_period / h)))
    step = 0
    for k in range(n_ctrl):
        Cb = Q.dcm(q)
        q_ref, w_ref = reference(t, env, ms) if ms.mode != "detumble" else (None, None)
        # ---- sensing and estimation (once per control tick)
        w_meas = w + b_gyro + (rng.normal(0.0, sens.gyro_arw / math.sqrt(ctrl_dt), 3)
                               if sens.gyro_arw else 0.0)
        if filt is not None:
            if k > 0:
                filt.propagate(w_meas_prev, ctrl_dt)
            qm = Q.normalize(Q.qmul(Q.from_rotvec(st_L @ rng.normal(size=3)),
                                    Q.qmul(st_bias_q, q)))
            filt.update_quaternion(qm, st_R)
            q_est, w_est = filt.q.copy(), w_meas - filt.b
        else:
            q_est, w_est = q.copy(), w.copy()
        w_meas_prev = w_meas
        b_gyro = a_b * b_gyro + (rng.normal(0.0, sens.gyro_bias_sigma * math.sqrt(1 - a_b * a_b), 3)
                                 if sens.gyro_bias_sigma else 0.0)
        # ---- control
        r, v = env.orbit.state(t)
        B_eci = env.b_eci(t, r)
        B_body = Cb @ B_eci
        if ms.mode == "detumble":
            if step % n_mag == 0 or b_held is None:
                b_held = B_body + (rng.normal(0.0, sens.mag_sigma, 3) if sens.mag_sigma else 0.0)
            if b_prev is None:
                bdot = -Q.cross3(w, B_body)
            else:
                raw = (b_held - b_prev) / ctrl_dt
                bdot = raw if sens.bdot_filter is None else \
                    (1 - sens.bdot_filter) * bdot_f + sens.bdot_filter * raw
            bdot_f = bdot
            b_prev = b_held.copy()
            m_cmd = C.bdot_dipole(bdot, ms.bdot_gain, sc.rod_max_dipole, sc.rod_mask)
            tau_c = Q.cross3(m_cmd, B_body)
            tau_w = np.zeros(sc.n_wheels)
        else:
            err = Q.error(q_est, q_ref)
            emax = ms.rate_cap * ms.zeta / ms.omega_n
            en = float(np.linalg.norm(err))
            saturated = en > emax
            if saturated:
                err = err * (emax / en)
            Kp, Kd = C.pd_gains(sc.inertia, ms.omega_n, ms.zeta)
            Hw = sc.wheel_axes @ hw if sc.n_wheels else np.zeros(3)
            tau_cmd = -Kp * err - Kd * (w_est - w_ref)
            if ms.integral:
                if saturated:
                    integ[:] = 0.0                          # anti-windup hold-off
                else:
                    lim = 0.05 * DEG * 8.0 / ms.omega_n
                    integ[:] = np.clip(integ + err * ctrl_dt, -lim, lim)
                tau_cmd = tau_cmd - Kp * (ms.omega_n / 8.0) * integ
            if ms.feedforward:
                tau_cmd = tau_cmd + Q.cross3(w_ref, sc.inertia @ w_est + Hw)
            m_cmd = np.zeros(3)
            if ms.mode == "desat" and float(np.linalg.norm(Hw)) > ms.desat_deadband:
                m_cmd = C.desat_dipole(Hw, B_body, ms.desat_gain, sc.rod_max_dipole)
            tau_m = Q.cross3(m_cmd, B_body)
            # wheels supply the attitude torque, the rods add theirs on the body
            tau_w = -(sc.alloc @ (tau_cmd - tau_m)) if sc.n_wheels else np.zeros(0)
            if sc.n_wheels:
                tau_w = np.clip(tau_w, -sc.wheel_max_torque, sc.wheel_max_torque)
            tau_c = tau_m
        # ---- record
        if k % record_every == 0:
            rec["t"].append(t)
            rec["omega"].append(w.copy())
            if q_ref is not None:
                rec["pe"].append(Q.error(q, q_ref))
                rec["ce"].append(Q.error(q_est, q_ref))
            else:
                rec["pe"].append(np.zeros(3))
                rec["ce"].append(np.zeros(3))
            rec["ke"].append(Q.error(q, q_est))
            rec["hw"].append(sc.wheel_axes @ hw if sc.n_wheels else np.zeros(3))
            rec["m"].append(m_cmd.copy())
        # ---- propagate the truth over the control tick
        for _ in range(nsub):
            tau_ext = env.torque(t, Q.dcm(q), sc.inertia)
            q, w, hw = _rk4(q, w, hw, h, sc, tau_ext + tau_c, tau_w)
            t += h
            step += 1
            if ms.mode == "detumble":
                hold = hold + h if np.linalg.norm(w) < ms.exit_rate else 0.0
                if hold >= ms.exit_hold and t_exit is None:
                    t_exit = t
        if t_exit is not None and stop_on_exit:
            break
    arr = {k: np.array(v) for k, v in rec.items()}
    return SimResult(arr["t"], arr["omega"], arr["pe"], arr["ke"], arr["ce"], arr["hw"], arr["m"],
                     t_exit, seed, {"h": h, "ctrl_dt": ctrl_dt, "mode": ms.mode,
                                    "estimator": ms.estimator})
