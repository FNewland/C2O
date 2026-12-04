"""Thin wrappers that give the benchmark files (``benchmarks/*.yaml``) one number each.

Each takes keyword arguments in SI (``c2o_core.bench`` parses units declared in
``input_dims``) and returns a float.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

from . import control as C
from . import manoeuvre as MN
from . import mekf as M
from . import od as OD
from . import wahba as W

DATA = Path(__file__).resolve().parent / "data"
ARCSEC = math.pi / 180.0 / 3600.0


# ------------------------------------------------------------------ attitude determination
def star_tracker_covariance(c: float, s: float, sigma: float, axis: int) -> float:
    """Markley and Mortari (2000) first scenario: five stars at [1,0,0], [c,+-s,0], [c,0,+-s];
    returns the covariance diagonal element in rad^2 (bench output unit arcsec2)."""
    b = [[1, 0, 0], [c, s, 0], [c, 0, s], [c, -s, 0], [c, 0, -s]]
    return float(np.diag(W.covariance(b, sigma))[int(axis)]) / ARCSEC ** 2


def triad_rss(separation: float, sigma1: float, sigma2: float) -> float:
    b1, b2 = np.array([1.0, 0, 0]), np.array([math.cos(separation), math.sin(separation), 0.0])
    return math.sqrt(np.trace(W.triad_covariance(b1, b2, sigma1, sigma2)))


def fused_tracker_sigma(nea_cross: float, nea_roll: float, cant: float, axis: int) -> float:
    covs = [M.tracker_covariance([0, 0, 1], nea_cross, nea_roll),
            M.tracker_covariance([0, math.sin(cant), math.cos(cant)], nea_cross, nea_roll)]
    return math.sqrt(M.fuse_trackers(covs)[int(axis), int(axis)])


# ------------------------------------------------------------------ estimator
def rw_bias_sigma(sigma_v: float, sigma_u: float, sigma_meas: float, dt: float) -> float:
    """Post-update bias sigma of the random-walk-bias single-axis filter, rad/s."""
    return M.steady_state_axis(sigma_v, sigma_meas, dt, sigma_u=sigma_u, exact_q=True).post_bias


def gm_prior_angle(arw: float, bias_sigma: float, tau: float, nea: float, n_average: int,
                   floor: float, dt: float = 1.0) -> float:
    sm = M.measurement_sigma(nea, int(n_average), floor)
    return M.steady_state_axis(arw, sm, dt, sigma_b=bias_sigma, tau=tau).prior_angle


def gm_post_angle(arw: float, bias_sigma: float, tau: float, nea: float, n_average: int,
                  floor: float, dt: float = 1.0) -> float:
    sm = M.measurement_sigma(nea, int(n_average), floor)
    return M.steady_state_axis(arw, sm, dt, sigma_b=bias_sigma, tau=tau).post_angle


def gm_knowledge_3sigma(arw: float, bias_sigma: float, tau: float, nea_cross: float, nea_roll: float,
                        n_average: int, floor: float, dt: float = 1.0) -> float:
    c = M.steady_state_axis(arw, M.measurement_sigma(nea_cross, int(n_average), floor), dt,
                            sigma_b=bias_sigma, tau=tau).prior_angle
    r = M.steady_state_axis(arw, M.measurement_sigma(nea_roll, int(n_average), floor), dt,
                            sigma_b=bias_sigma, tau=tau).prior_angle
    return 3.0 * math.sqrt(2 * c * c + r * r)


def gm_bias_sigma(arw: float, bias_sigma: float, tau: float, nea: float, n_average: int,
                  floor: float, dt: float = 1.0) -> float:
    sm = M.measurement_sigma(nea, int(n_average), floor)
    return M.steady_state_axis(arw, sm, dt, sigma_b=bias_sigma, tau=tau).post_bias


def chi2_band_edge(dof: int, runs: int, edge: int, confidence: float = 0.95) -> float:
    return M.chi2_band(int(dof), int(runs), confidence)[int(edge)]


# ------------------------------------------------------------------ control
def loop_value(inertia: float, omega_n: float, zeta: float, field: str, delay: float = 0.0,
               disturbance: float | None = None, orbit_rate: float | None = None) -> float:
    a = C.loop_axis("Y", inertia, omega_n, zeta, delay, disturbance, orbit_rate)
    return float(getattr(a, field))


def bdot_closed_form_total(i_max: float, k: float, m_max: float, field: float, omega0: float,
                           omega_exit: float) -> float:
    return C.bdot_closed_form([i_max], k, m_max, field, omega0, omega_exit)["t_total_s"]


def bdot_rigid_body_exit(case: str = "eosat1_control.yaml") -> float:
    """Detumble exit time of the EOSAT-1 control example (RK4, ideal B-dot), s."""
    from .cases import run_case
    ex = Path(__file__).resolve().parents[2] / "examples" / "eosat1" / case
    return float(run_case(ex).data["bdot"]["simulated_exit_s"])


def bdot_gain_optimum(inertia: float, b_rms: float, omega_b: float) -> float:
    return C.bdot_gain_optimum(inertia, b_rms, omega_b)


def desat_planar_time(k: float, h0: float, h1: float) -> float:
    return C.desat_planar(k, h0, h1)["time_s"]


# ------------------------------------------------------------------ orbit determination
def _misra1a():
    d = np.loadtxt(DATA / "nist_misra1a.dat", comments="#")
    return d[:, 1], d[:, 0]          # x, y


def misra1a(start: int, output: str) -> float:
    """NIST StRD Misra1a (y = b1 (1 - exp(-b2 x))) by gauss_newton from NIST start 1 or 2."""
    x, y = _misra1a()
    x0 = {1: [500.0, 1e-4], 2: [250.0, 5e-4]}[int(start)]

    def f(b):
        return b[0] * (1 - np.exp(-b[1] * x))

    def J(b):
        e = np.exp(-b[1] * x)
        return np.column_stack([1 - e, b[0] * x * e])
    r = OD.gauss_newton(f, J, x0, y)
    sd = np.sqrt(np.diag(r["cov_scaled"]))
    return {"b1": r["x"][0], "b2": r["x"][1], "sd_b1": sd[0], "sd_b2": sd[1], "rss": r["rss"],
            "residual_sd": r["residual_sd"]}[output]


def da_for_dv(a: float, dv: float) -> float:
    return MN.da_for_dv(a, dv)


def mean_minus_osculating_a(altitude: float, inclination: float) -> float:
    """Mean (orbit-averaged, J2) minus osculating a for a circular state at the node, m."""
    x0 = OD.circular_state(altitude, inclination)
    return OD.mean_semi_major_axis(x0) - OD.semi_major_axis(x0)
