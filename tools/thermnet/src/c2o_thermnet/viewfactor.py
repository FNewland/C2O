"""Closed-form configuration factors and grey-body exchange.

Catalogue cases (Howell, *A Catalog of Radiation Heat Transfer Configuration
Factors*, thermalradiation.net; formulas as listed in Yovanovich's ME 353 notes):

* C-11 identical parallel, directly opposed rectangles (a x b, separation c)
* C-14 two rectangles with a common edge at 90 deg (common edge l, widths w and h)
* C-41 parallel coaxial discs of radii r1, r2 at separation a
* plate to a sphere (the Earth view factor), from ``c2o_core.orbit``

Exchange:

* parallel grey plates: (eps A)_eff = A / (1/e1 + 1/e2 - 1)
* ideal N-shield multilayer insulation: eps* = 1 / ((N+1)(2/e - 1)) and the form
  with different boundary emittances
* Lockheed layer-density MLI correlation (NASA-CR-134477 Eq. 4-14), an
  engineering estimate (no benchmark with a published value is run)
* Gebhart factors of a grey diffuse enclosure from a view-factor matrix, with
  (eps A)_ij = eps_i A_i B_ij for the network's ``radiative:`` block

Ray-cast factors for arbitrary geometry (TOOL_MAP: optional ``pyviewfactor``)
are not built yet.
"""
from __future__ import annotations

import math

import numpy as np

from ._core import c2o_core  # noqa: F401
from c2o_core.orbit import albedo_view_factor_plate, earth_view_factor_tumbling

from .environment import constants
from .network import SIGMA


def parallel_rectangles(a: float, b: float, c: float) -> float:
    """F from one a x b rectangle to an identical, directly opposed one at distance c (Howell C-11)."""
    if min(a, b, c) <= 0:
        raise ValueError("dimensions must be > 0")
    X, Y = a / c, b / c
    t1 = math.log(math.sqrt((1 + X * X) * (1 + Y * Y) / (1 + X * X + Y * Y)))
    t2 = X * math.sqrt(1 + Y * Y) * math.atan(X / math.sqrt(1 + Y * Y))
    t3 = Y * math.sqrt(1 + X * X) * math.atan(Y / math.sqrt(1 + X * X))
    return 2 / (math.pi * X * Y) * (t1 + t2 + t3 - X * math.atan(X) - Y * math.atan(Y))


def perpendicular_rectangles(l: float, w: float, h: float) -> float:
    """F from rectangle l x w to rectangle l x h, common edge l, at 90 deg (Howell C-14)."""
    if min(l, w, h) <= 0:
        raise ValueError("dimensions must be > 0")
    W, H = w / l, h / l
    a = (W * math.atan(1 / W) + H * math.atan(1 / H)
         - math.sqrt(H * H + W * W) * math.atan(1 / math.sqrt(H * H + W * W)))
    q1 = (1 + W * W) * (1 + H * H) / (1 + W * W + H * H)
    q2 = (W * W * (1 + W * W + H * H) / ((1 + W * W) * (W * W + H * H))) ** (W * W)
    q3 = (H * H * (1 + H * H + W * W) / ((1 + H * H) * (H * H + W * W))) ** (H * H)
    return (a + 0.25 * math.log(q1 * q2 * q3)) / (math.pi * W)


def coaxial_discs(r1: float, r2: float, a: float) -> float:
    """F from disc r1 to a parallel coaxial disc r2 at distance a (Howell C-41)."""
    if min(r1, r2, a) <= 0:
        raise ValueError("dimensions must be > 0")
    R1, R2 = r1 / a, r2 / a
    X = 1 + (1 + R2 * R2) / (R1 * R1)
    return 0.5 * (X - math.sqrt(X * X - 4 * (R2 / R1) ** 2))


def plate_to_sphere(theta: float, h_ratio: float) -> float:
    """Differential plate to a sphere: normal at ``theta`` (rad) from the sphere centre;
    ``h_ratio`` = R/(R+h). Same closed form as the simulator (``c2o_core.orbit``)."""
    return albedo_view_factor_plate(math.cos(theta), h_ratio)


def plate_to_sphere_average(h_ratio: float) -> float:
    """Orientation average (1 - cos rho)/2."""
    return earth_view_factor_tumbling(h_ratio)


def plate_to_sphere_numeric(theta: float, h_ratio: float, n: int = 1500) -> float:
    """Quadrature over the sphere's disc of directions (second route for :func:`plate_to_sphere`)."""
    rho = math.asin(h_ratio)
    a = (np.arange(n)[:, None] + 0.5) * rho / n
    p = np.linspace(0, 2 * math.pi, 2 * n, endpoint=False)[None, :]
    da, dp = rho / n, math.pi / n
    dx, dz = np.sin(a) * np.cos(p), -np.cos(a)
    nx, nz = math.sin(theta), -math.cos(theta)
    cosg = np.clip(dx * nx + dz * nz, 0, None)
    return float(np.sum(cosg * np.sin(a)) * da * dp / math.pi)


# ---------------------------------------------------------------------- exchange
def parallel_plates_eps_eff(e1: float, e2: float) -> float:
    """Effective emittance of two infinite parallel grey plates: 1/(1/e1 + 1/e2 - 1)."""
    return 1.0 / (1.0 / e1 + 1.0 / e2 - 1.0)


def mli_ideal(n_shields: int, eps: float, eps_in: float | None = None, eps_out: float | None = None) -> float:
    """Ideal N-shield effective emittance (radiation only, no conduction).

    Same emittance everywhere: 1/((N+1)(2/eps - 1)); N = 0 gives the parallel-plate value.
    With boundary emittances: 1 / (sum of the gap resistances 1/e_a + 1/e_b - 1).
    """
    if n_shields < 0:
        raise ValueError("n_shields >= 0")
    if eps_in is None and eps_out is None:
        return 1.0 / ((n_shields + 1) * (2.0 / eps - 1.0))
    ei = eps if eps_in is None else eps_in
    eo = eps if eps_out is None else eps_out
    if n_shields == 0:
        return parallel_plates_eps_eff(ei, eo)
    R = (1 / ei + 1 / eps - 1) + (n_shields - 1) * (2 / eps - 1) + (1 / eps + 1 / eo - 1)
    return 1.0 / R


def mli_lockheed(n_shields: int, layer_density_per_cm: float, T_hot: float, T_cold: float) -> dict:
    """Lockheed layer-density correlation, NASA-CR-134477 Eq. (4-14). Engineering estimate.

    q = C_s Nbar^2.56 T_m (T_H - T_C)/(N_s + 1) + C_r eps_TR (T_H^4.67 - T_C^4.67)/N_s, W/m^2,
    T_m taken as the mean boundary temperature. Returns q, the solid and radiative
    parts and eps* = q / (sigma (T_H^4 - T_C^4)).
    """
    c = constants()["mli_lockheed"]
    Tm = 0.5 * (T_hot + T_cold)
    q_s = c["c_s"] * layer_density_per_cm ** c["n_exponent"] * Tm * (T_hot - T_cold) / (n_shields + 1)
    q_r = c["c_r"] * c["eps_tr"] * (T_hot ** c["t_exponent"] - T_cold ** c["t_exponent"]) / n_shields
    q = q_s + q_r
    d = SIGMA * (T_hot ** 4 - T_cold ** 4)
    return {"q_w_m2": q, "q_solid_w_m2": q_s, "q_rad_w_m2": q_r, "solid_share": q_s / q, "eps_eff": q / d,
            "eps_eff_rad_only": q_r / d, "status": "engineering estimate"}


def gebhart(F: np.ndarray, eps: np.ndarray) -> np.ndarray:
    """Gebhart factors B_ij of a grey diffuse enclosure: B = (I - F rho)^-1 F eps.

    ``F``: view-factor matrix (rows sum to 1 for a closed enclosure); ``eps``: emittances.
    Each row of B sums to 1 in a closed enclosure; eps_i A_i B_ij is symmetric.
    """
    F = np.asarray(F, float)
    e = np.asarray(eps, float)
    rho = 1.0 - e
    return np.linalg.solve(np.eye(len(e)) - F * rho[None, :], F * e[None, :])


def radiative_couplings(F: np.ndarray, eps: np.ndarray, areas: np.ndarray) -> np.ndarray:
    """(eps A)_ij = eps_i A_i B_ij in m^2: the network's ``radiative:`` values."""
    B = gebhart(F, eps)
    return (np.asarray(eps, float) * np.asarray(areas, float))[:, None] * B


def reciprocity_error(F: np.ndarray, areas: np.ndarray) -> float:
    A = np.asarray(areas, float)[:, None]
    M = A * np.asarray(F, float)
    return float(np.max(np.abs(M - M.T)))


def cube_enclosure() -> np.ndarray:
    """View-factor matrix of the six faces of a unit cube (opposite C-11, adjacent C-14)."""
    fo = parallel_rectangles(1, 1, 1)
    fa = perpendicular_rectangles(1, 1, 1)
    F = np.full((6, 6), fa)
    for i in range(6):
        F[i, i] = 0.0
        F[i, i ^ 1] = fo          # faces (0,1), (2,3), (4,5) are opposite
    return F


__all__ = ["parallel_rectangles", "perpendicular_rectangles", "coaxial_discs", "plate_to_sphere",
           "plate_to_sphere_average", "plate_to_sphere_numeric", "parallel_plates_eps_eff", "mli_ideal",
           "mli_lockheed", "gebhart", "radiative_couplings", "reciprocity_error", "cube_enclosure"]
