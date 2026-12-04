"""Receiver noise: noise figure and temperature, Friis cascade, system temperature, G/T,
sensitivity, and the antenna temperature of a pattern looking at the Earth and the sky.

Reference temperature T0 = 290 K (IEEE definition of noise figure).

System temperature with a passive feed of loss L (linear, at T0) ahead of a
receiver of noise temperature T_rx, referred to two planes::

    receiver input:  T_in   = T_A / L + T0 (1 - 1/L) + T_rx
    antenna port:    T_port = T_A + T0 (L - 1) + L T_rx      (= L T_in)

G/T is the same at either plane when the gain is taken at that plane
(G - L at the receiver input). ``sensitivity_dbm`` is the carrier power that
gives the required Eb/N0: S = k T R_b (Eb/N0)_req.
"""
from __future__ import annotations

import math
from typing import Callable, Sequence

import numpy as np

from .budget import K_DBW

T0 = 290.0


def nf_to_temp(nf_db: float, t0: float = T0) -> float:
    return t0 * (10 ** (nf_db / 10) - 1)


def temp_to_nf(t_k: float, t0: float = T0) -> float:
    return 10 * math.log10(1 + t_k / t0)


def loss_noise_temp(loss_db: float, t_phys: float = T0) -> float:
    """Noise temperature of a matched passive loss at physical temperature ``t_phys``, input-referred."""
    return t_phys * (10 ** (loss_db / 10) - 1)


def friis(stages: Sequence[tuple[float, float]]) -> float:
    """Cascade noise temperature (K) of stages given as (gain_db, noise_temp_k)."""
    t, g = 0.0, 1.0
    for gain_db, te in stages:
        t += te / g
        g *= 10 ** (gain_db / 10)
    return t


def tsys(t_ant_k: float, feed_loss_db: float, nf_db: float, plane: str = "input", t0: float = T0) -> float:
    """System noise temperature at the receiver input or the antenna port."""
    lin = 10 ** (feed_loss_db / 10)
    trx = nf_to_temp(nf_db, t0)
    t_in = t_ant_k / lin + t0 * (1 - 1 / lin) + trx
    if plane == "input":
        return t_in
    if plane == "port":
        return t_ant_k + t0 * (lin - 1) + lin * trx
    raise ValueError("plane is 'input' or 'port'")


def gt_dbk(gain_dbi: float, tsys_k: float) -> float:
    return gain_dbi - 10 * math.log10(tsys_k)


def noise_density_dbm_hz(tsys_k: float) -> float:
    return K_DBW + 10 * math.log10(tsys_k) + 30.0


def sensitivity_dbm(tsys_k: float, rate_bps: float, ebn0_req_db: float) -> float:
    return K_DBW + 10 * math.log10(tsys_k) + 10 * math.log10(rate_bps) + ebn0_req_db + 30.0


def antenna_temperature(pattern_lin: Callable[[np.ndarray], np.ndarray], alt_m: float, r_earth_m: float,
                        boresight: str = "nadir", t_earth_k: float = 290.0, t_sky_k: float = 10.0,
                        n: int = 2001) -> dict:
    """Antenna temperature of an axisymmetric pattern G(theta from boresight) on a spacecraft
    whose boresight points at nadir or zenith; the Earth disc is at ``t_earth_k`` and the
    rest of the sky at ``t_sky_k``. Trapezoid integration on ``n`` theta points.
    Returns T_A, the fraction of the pattern on the Earth, and the pattern integral / 4 pi."""
    rho = math.asin(r_earth_m / (r_earth_m + alt_m))
    th = np.linspace(0, np.pi, n)
    w = np.sin(th)
    g = pattern_lin(th)
    ang_nadir = th if boresight == "nadir" else np.pi - th
    earth = ang_nadir <= rho
    tb = np.where(earth, t_earth_k, t_sky_k)
    norm = np.trapezoid(g * w, th)
    return {"t_ant_k": float(np.trapezoid(g * tb * w, th) / norm),
            "earth_fraction": float(np.trapezoid(g * earth * w, th) / norm),
            "pattern_integral_over_4pi": float(norm / 2), "earth_angular_radius_rad": rho}
