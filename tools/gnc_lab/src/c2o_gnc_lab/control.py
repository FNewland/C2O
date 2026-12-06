"""Attitude control laws and their linear design numbers (books/S4 Chapters 9 and 10).

Quaternion-feedback PD (Wie's form) in the parameterisation of the EOSAT-1 simulator
(``aocs.yaml control.modes``): per axis Kp = 2 I omega_n^2, Kd = 2 zeta I omega_n, acting on
an attitude error ``e`` that is the small rotation angle (twice the quaternion vector part):

    tau = -Kp e - Kd (omega - omega_ref) + omega_ref x (I omega + h_wheels)

Because the error is 2 q_v, the closed loop per axis is I th'' + Kd th' + Kp th = 0, so the
effective natural frequency is sqrt(2) omega_n and the effective damping zeta / sqrt(2)
(books/S4 NUMBERS_ch10: NOMINAL 0.0566 rad/s, 0.495). ``loop_design`` gives those, the
overshoot, settling time, open-loop crossover, phase margin with a loop delay, the delay
margin, the disturbance offset T / Kp, the ramp lag without rate feed-forward and the
error saturation of the acquisition rate limit.

B-dot detumble (m = -k dB/dt, clipped to the rod limit) with the S4 closed-form time
(saturated phase + linear phase, eta = 2/3 for the share of omega across B) and the planar
gain optimum k* = 2 omega_B I / B^2. Cross-product momentum dump m = k (h x B)/|B|^2 with
the planar decay rate k/2 and optimum k = 4 n (books/S4 Section 9.3). Wheel torque
allocation by the pseudo-inverse of the wheel axis matrix (adcsbud ``wheels.pyramid``).
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass

import numpy as np
from scipy.optimize import brentq

DEG = math.pi / 180.0


# ------------------------------------------------------------------ PD design numbers
def pd_gains(inertia, omega_n: float, zeta: float) -> tuple[np.ndarray, np.ndarray]:
    """Per-axis gains from the diagonal of the inertia tensor (as the simulator)."""
    Id = np.diag(np.asarray(inertia, float)) if np.ndim(inertia) == 2 else np.asarray(inertia, float)
    return 2.0 * Id * omega_n ** 2, 2.0 * zeta * Id * omega_n


@dataclass
class LoopAxis:
    axis: str
    inertia: float
    kp: float
    kd: float
    omega_eff: float
    zeta_eff: float
    overshoot: float
    settling_2pct_s: float
    crossover_rad_s: float
    phase_margin_deg: float
    phase_margin_delay_deg: float
    delay_margin_s: float
    disturbance_offset_rad: float | None
    ramp_lag_rad: float | None
    error_saturation_rad: float | None

    def to_dict(self) -> dict:
        return asdict(self)


def crossover(kp: float, kd: float, inertia: float) -> float:
    """|L(j w)| = 1 for L(s) = (Kd s + Kp) / (I s^2)."""
    a, b = kp / inertia, kd / inertia
    return math.sqrt((b * b + math.sqrt(b ** 4 + 4.0 * a * a)) / 2.0)


def loop_axis(axis: str, inertia: float, omega_n: float, zeta: float, delay_s: float = 0.0,
              disturbance: float | None = None, orbit_rate: float | None = None,
              rate_cap: float | None = None) -> LoopAxis:
    kp, kd = 2.0 * inertia * omega_n ** 2, 2.0 * zeta * inertia * omega_n
    we = math.sqrt(kp / inertia)
    ze = kd / (2.0 * inertia * we)
    os_ = math.exp(-math.pi * ze / math.sqrt(1.0 - ze * ze)) if ze < 1 else 0.0
    wc = crossover(kp, kd, inertia)
    pm = math.atan2(kd * wc, kp)
    pm_d = pm - wc * delay_s
    return LoopAxis(axis, inertia, kp, kd, we, ze, os_, 4.0 / (zeta * omega_n), wc,
                    math.degrees(pm), math.degrees(pm_d), pm_d / wc,
                    None if disturbance is None else disturbance / kp,
                    None if orbit_rate is None else zeta * orbit_rate / omega_n,
                    None if rate_cap is None else rate_cap * zeta / omega_n)


def open_loop_response(kp: float, kd: float, inertia: float, delay_s: float = 0.0, w_lo: float | None = None,
                       w_hi: float | None = None, n: int = 121) -> dict:
    """Bode data of L(jw) = (Kd jw + Kp) e^(-jw Td) / (I (jw)^2): gain (dB) and phase (deg),
    the phase unwrapped (it starts at -180 deg and the delay lowers it further)."""
    wc = crossover(kp, kd, inertia)
    w_lo = w_lo or wc / 100.0
    w_hi = w_hi or wc * 100.0
    w = np.logspace(math.log10(w_lo), math.log10(w_hi), n)
    mag = np.hypot(kp, kd * w) / (inertia * w * w)
    ph = np.degrees(np.arctan2(kd * w, kp) - math.pi - w * delay_s)
    return {"w_rad_s": w.tolist(), "gain_db": (20.0 * np.log10(mag)).tolist(), "phase_deg": ph.tolist(),
            "crossover_rad_s": wc, "delay_s": delay_s}


def loop_design(inertia, omega_n: float, zeta: float, delay_s: float = 0.0,
                disturbance=None, orbit_rate: float | None = None,
                rate_cap: float | None = None) -> list[LoopAxis]:
    """Design numbers for the three body axes (inertia diagonal)."""
    Id = np.diag(np.asarray(inertia, float)) if np.ndim(inertia) == 2 else np.asarray(inertia, float)
    dist = [None] * 3 if disturbance is None else list(np.broadcast_to(disturbance, (3,)))
    return [loop_axis(a, float(Id[i]), omega_n, zeta, delay_s, dist[i], orbit_rate, rate_cap)
            for i, a in enumerate("XYZ")]


def closed_loop_step(inertia: float, omega_n: float, zeta: float, theta0: float = 0.0,
                     rate0: float = 0.0, t_end: float = 600.0, dt: float = 0.01) -> dict:
    """Independent route: integrate I th'' = -Kp th - Kd th' and measure overshoot and the
    2 % settling time (rate-kick or step response)."""
    kp, kd = 2.0 * inertia * omega_n ** 2, 2.0 * zeta * inertia * omega_n
    th, w = theta0, rate0
    n = int(t_end / dt)
    ths = np.empty(n)
    for i in range(n):
        def acc(t_, w_):
            return (-kp * t_ - kd * w_) / inertia
        k1t, k1w = w, acc(th, w)
        k2t, k2w = w + dt / 2 * k1w, acc(th + dt / 2 * k1t, w + dt / 2 * k1w)
        k3t, k3w = w + dt / 2 * k2w, acc(th + dt / 2 * k2t, w + dt / 2 * k2w)
        k4t, k4w = w + dt * k3w, acc(th + dt * k3t, w + dt * k3w)
        th += dt / 6 * (k1t + 2 * k2t + 2 * k3t + k4t)
        w += dt / 6 * (k1w + 2 * k2w + 2 * k3w + k4w)
        ths[i] = th
    t = (np.arange(n) + 1) * dt
    out = {"t": t, "theta": ths}
    if theta0:
        out["overshoot"] = float(max(0.0, -ths.min() / theta0))
        out["settling_2pct_s"] = float(t[np.nonzero(np.abs(ths) > 0.02 * abs(theta0))[0][-1]])
    return out


# ------------------------------------------------------------------ B-dot
def bdot_dipole(bdot, k: float, m_max: float, mask=(1, 1, 1)) -> np.ndarray:
    """m = -k dB/dt, scaled uniformly so that no rod exceeds m_max (the simulator's clip)."""
    m = -k * np.asarray(bdot, float) * np.asarray(mask, float)
    mx = float(np.abs(m).max())
    return m * (m_max / mx) if mx > m_max else m


def bdot_closed_form(inertia, k: float, m_max: float, b_field: float, omega0: float,
                     omega_exit: float, eta: float = 2.0 / 3.0) -> dict:
    """books/S4 H6: saturated phase I dw / (eta m_max B) then linear phase tau ln(w_sat / w_exit),
    tau = I_max / (eta k B^2)."""
    I = np.asarray(inertia, float)
    imax = float(np.linalg.eigvalsh(I).max()) if I.ndim == 2 else float(np.max(I))
    w_sat = m_max / (k * b_field)
    t_sat = imax * max(0.0, omega0 - w_sat) / (eta * m_max * b_field)
    tau = imax / (eta * k * b_field ** 2)
    t_lin = tau * math.log(min(omega0, w_sat) / omega_exit)
    return {"omega_sat_rad_s": w_sat, "t_sat_s": t_sat, "tau_s": tau, "t_lin_s": t_lin,
            "t_total_s": t_sat + t_lin, "i_max_kgm2": imax, "eta": eta}


def bdot_gain_optimum(inertia_axis: float, b_rms: float, omega_b: float) -> float:
    """Planar optimum k* = 2 omega_B I / B^2 (books/S4 ch09_bdot_gain)."""
    return 2.0 * omega_b * inertia_axis / b_rms ** 2


# ------------------------------------------------------------------ momentum dump
def desat_dipole(h_body, b_body, k: float, m_max: float | None = None) -> np.ndarray:
    """Cross-product law m = k (h x B) / |B|^2, so that tau = m x B = -k h_perp."""
    B = np.asarray(b_body, float)
    m = k * np.cross(np.asarray(h_body, float), B) / float(B @ B)
    if m_max is not None:
        mx = float(np.abs(m).max())
        if mx > m_max:
            m = m * (m_max / mx)
    return m


def desat_planar(k: float, h0: float, h1: float) -> dict:
    """Field rotating in the plane of h (books/S4 9.3): mean decay rate k/2 (k much below the
    field sweep rate). Time from h0 to h1 = ln(h0/h1) / (k/2)."""
    rate = k / 2.0
    return {"decay_rate_per_s": rate, "time_s": math.log(h0 / h1) / rate}


def desat_gain_optimum(orbit_rate: float) -> float:
    """Planar optimum k = 4 n (two competing asymptotes, field sweep 2 n)."""
    return 4.0 * orbit_rate


def desat_planar_simulate(k: float, h0: float, omega_field: float, t_end: float,
                          dt: float = 1.0) -> np.ndarray:
    """Independent route: h' = -k (h - (h.b) b) with b rotating in the plane at omega_field."""
    h = np.array([h0, 0.0])
    out = np.empty(int(t_end / dt))
    for i in range(len(out)):
        t = i * dt

        def f(tt, hh):
            bb = np.array([math.cos(omega_field * tt), math.sin(omega_field * tt)])
            return -k * (hh - (hh @ bb) * bb)
        k1 = f(t, h)
        k2 = f(t + dt / 2, h + dt / 2 * k1)
        k3 = f(t + dt / 2, h + dt / 2 * k2)
        k4 = f(t + dt, h + dt * k3)
        h = h + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        out[i] = np.linalg.norm(h)
    return out


def time_to(series: np.ndarray, level: float, dt: float = 1.0) -> float | None:
    idx = np.nonzero(series <= level)[0]
    return None if len(idx) == 0 else float((idx[0] + 1) * dt)


# ------------------------------------------------------------------ wheels
def allocation_matrix(axes: np.ndarray) -> np.ndarray:
    """Minimum-norm wheel torques for a body torque: pseudo-inverse of the 3 x N axis matrix."""
    return np.linalg.pinv(np.asarray(axes, float))


def acquisition_time(angle: float, rate_cap: float, omega_n: float, zeta: float,
                     to: float = 0.1 * DEG) -> float:
    """Rate-limited large-angle acquisition (linear model): coast at the cap, then the PD
    transient from the saturation error to ``to``. Returns the total time, s."""
    e_sat = rate_cap * zeta / omega_n
    coast = max(0.0, angle - e_sat) / rate_cap
    we, ze = math.sqrt(2.0) * omega_n, zeta / math.sqrt(2.0)

    def env(t):
        return min(angle, e_sat) * math.exp(-ze * we * t) / math.sqrt(1 - ze * ze) - to
    t2 = brentq(env, 0.0, 1e5) if env(0.0) > 0 else 0.0
    return coast + t2
