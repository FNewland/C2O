"""Copper heat spreading on a board in vacuum: hot-part temperature estimates.

A board in a spacecraft box loses its heat by conduction through its copper to the clamped
edges (card rails, wedge locks, bolted corners) and, weakly, by radiation from its faces. The
copper layers carry almost all of the lateral heat: a board's in-plane conductance is
G_s = sum(k_i t_i) over its layers (W/K per square, ``Stackup.in_plane_conductance``).

Closed forms
  ``radial``     a disc source of radius r_s in a plate clamped on a circle r_o:
                 dT = P ln(r_o/r_s) / (2 pi G_s).
  ``radial_fin`` the same with face loss h (W/m^2/K, both faces together), modified Bessel
                 solution; h = 4 eps sigma T^3 per face linearises radiation.
  ``strip``      a board clamped on two opposite edges L apart, width W:
                 central line source dT = P L / (4 G_s W); uniform load dT = P L / (8 G_s W).
  ``via_field``  N plated vias under a part in parallel with the board's own through-thickness
                 path: R = 1 / (N / R_via + k_z A / L).

Numerical route: ``plate_fd`` solves the plate equation div(G_s grad T) - h (T - T_sink) + q = 0
on a rectangle by finite volumes (scipy.sparse), with any edges clamped and rectangular
sources. It checks the closed forms in the tests and handles real board outlines and source
placements.

Status: engineering estimate. No open published case has been reproduced yet (VALIDATION.md);
the numbers rank layouts and size via fields but cannot close a verification item.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from scipy.special import i0, i1, k0, k1

from .copper import K_COPPER, via_thermal_resistance

SIGMA = 5.670374419e-8


def h_radiation(emissivity: float, t_k: float, faces: int = 2) -> float:
    """Linearised radiation coefficient 4 eps sigma T^3 per face, times the number of faces."""
    return faces * 4.0 * emissivity * SIGMA * t_k ** 3


# rise inside a uniformly heated disc source above its rim: centre P/(4 pi G), mean P/(8 pi G)
_INSIDE = {"rim": 0.0, "mean": 1.0 / (8.0 * math.pi), "centre": 1.0 / (4.0 * math.pi)}


def radial(power_w: float, g_s: float, r_source: float, r_sink: float, at: str = "rim") -> float:
    """Rise of a disc source (radius r_source, power spread uniformly over it) in a plate
    clamped on the circle r_sink: at its rim, footprint mean or centre."""
    if not 0 < r_source < r_sink:
        raise ValueError("need 0 < r_source < r_sink")
    return power_w * (math.log(r_sink / r_source) / (2.0 * math.pi) + _INSIDE[at]) / g_s


def radial_fin(power_w: float, g_s: float, r_source: float, r_out: float, h: float,
               edge: str = "clamped", at: str = "rim") -> float:
    """Rise of a disc source in an annular plate with face loss h, edge clamped (T = T_sink) or
    adiabatic at r_out; the plate also loses heat to the sink through its faces. The term
    inside the source (``at`` mean or centre) neglects face loss over the footprint."""
    inside = power_w * _INSIDE[at] / g_s
    if h <= 0:
        if edge != "clamped":
            raise ValueError("an adiabatic edge needs h > 0")
        return radial(power_w, g_s, r_source, r_out, at)
    m = math.sqrt(h / g_s)
    a, b = m * r_source, m * r_out
    # theta = A I0(mr) + B K0(mr); -2 pi r_s g_s theta'(r_s) = P
    if edge == "clamped":
        # theta(b) = 0  ->  A I0(b) + B K0(b) = 0
        A_over_B = -k0(b) / i0(b)
    elif edge == "adiabatic":
        # theta'(b) = 0 -> A I1(b) - B K1(b) = 0
        A_over_B = k1(b) / i1(b)
    else:
        raise ValueError("edge must be clamped or adiabatic")
    # theta'(r) = m (A I1(mr) - B K1(mr))
    B = -power_w / (2.0 * math.pi * r_source * g_s * m * (A_over_B * i1(a) - k1(a)))
    A = A_over_B * B
    return float(A * i0(a) + B * k0(a)) + inside


def strip_line_source(power_w: float, g_s: float, length: float, width: float) -> float:
    """Board clamped on two edges ``length`` apart; full-width line source half-way."""
    return power_w * length / (4.0 * g_s * width)


def strip_uniform(power_w: float, g_s: float, length: float, width: float) -> float:
    """Board clamped on two edges ``length`` apart; power spread uniformly; peak at the centre."""
    return power_w * length / (8.0 * g_s * width)


def via_field(n: int, hole: float, plating: float, board_t: float, pad_area: float,
              k_z_board: float = 0.3, fill_k: float = 0.0, k_cu: float = K_COPPER) -> float:
    """Through-board resistance (K/W) of a pad with ``n`` plated vias."""
    r_via = via_thermal_resistance(hole, plating, board_t, k_cu, fill_k)
    a_holes = n * math.pi * (hole / 2 + plating) ** 2
    g_board = k_z_board * max(pad_area - a_holes, 0.0) / board_t
    return 1.0 / (n / r_via + g_board)


def vias_for(theta_target: float, hole: float, plating: float, board_t: float, pad_area: float,
             k_z_board: float = 0.3, fill_k: float = 0.0, n_max: int = 2000) -> int | None:
    for n in range(1, n_max + 1):
        if via_field(n, hole, plating, board_t, pad_area, k_z_board, fill_k) <= theta_target:
            return n
    return None


# ---------------------------------------------------------------- numerical plate
@dataclass
class Source:
    name: str
    power_w: float
    x: float          # centre, m from the lower-left corner
    y: float
    w: float          # footprint, m
    h: float


@dataclass
class PlateResult:
    t_max_k: float
    rise_k: dict[str, float]          # source -> mean rise over its footprint
    peak_k: dict[str, float]          # source -> peak rise in its footprint
    grid: tuple[int, int]
    field: np.ndarray = field(repr=False, default=None)


def plate_fd(length: float, width: float, g_s: float, sources: list[Source],
             clamped: tuple[str, ...] = ("left", "right"), h: float = 0.0,
             cell: float | None = None, uniform_w: float = 0.0) -> PlateResult:
    """Rise above the clamp temperature on a rectangular plate (finite volumes).

    ``clamped``: edges held at the sink temperature (``left`` x = 0, ``right`` x = length,
    ``bottom`` y = 0, ``top`` y = width); the others are adiabatic. ``h``: face loss to the
    same sink (W/m^2/K, both faces). ``uniform_w``: extra power spread over the whole plate.
    """
    cell = cell or min(length, width) / 120.0
    nx, ny = max(3, round(length / cell)), max(3, round(width / cell))
    dx, dy = length / nx, width / ny
    xc = (np.arange(nx) + 0.5) * dx
    yc = (np.arange(ny) + 0.5) * dy
    q = np.full((nx, ny), uniform_w / (nx * ny))
    masks = {}
    for s in sources:
        m = (np.abs(xc[:, None] - s.x) <= s.w / 2 + 1e-12) & (np.abs(yc[None, :] - s.y) <= s.h / 2 + 1e-12)
        if not m.any():
            i = int(np.clip(s.x // dx, 0, nx - 1)); j = int(np.clip(s.y // dy, 0, ny - 1))
            m = np.zeros((nx, ny), bool); m[i, j] = True
        q[m] += s.power_w / m.sum()
        masks[s.name] = m
    n = nx * ny
    idx = np.arange(n).reshape(nx, ny)
    gx, gy = g_s * dy / dx, g_s * dx / dy
    diag = np.full((nx, ny), h * dx * dy)
    rows, cols, data = [], [], []
    # interior faces
    a, b = idx[:-1, :].ravel(), idx[1:, :].ravel()
    rows += [a, b]; cols += [b, a]; data += [np.full(a.size, -gx)] * 2
    diag[:-1, :] += gx; diag[1:, :] += gx
    a, b = idx[:, :-1].ravel(), idx[:, 1:].ravel()
    rows += [a, b]; cols += [b, a]; data += [np.full(a.size, -gy)] * 2
    diag[:, :-1] += gy; diag[:, 1:] += gy
    # clamped edges: half-cell conductance to the boundary at 0
    if "left" in clamped:
        diag[0, :] += 2 * gx
    if "right" in clamped:
        diag[-1, :] += 2 * gx
    if "bottom" in clamped:
        diag[:, 0] += 2 * gy
    if "top" in clamped:
        diag[:, -1] += 2 * gy
    if not clamped and h <= 0:
        raise ValueError("a plate with no clamped edge and no face loss has no steady state")
    rows.append(idx.ravel()); cols.append(idx.ravel()); data.append(diag.ravel())
    A = coo_matrix((np.concatenate(data), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n)).tocsr()
    T = spsolve(A, q.ravel()).reshape(nx, ny)
    return PlateResult(float(T.max()), {k: float(T[m].mean()) for k, m in masks.items()},
                       {k: float(T[m].max()) for k, m in masks.items()}, (nx, ny), T)


def junction(t_edge_k: float, board_rise_k: float, power_w: float, theta_cb: float,
             theta_jc: float) -> float:
    """T_j = T_edge + board rise at the part + P (theta_cb + theta_jc) (S6 Ch. 13 network)."""
    return t_edge_k + board_rise_k + power_w * (theta_cb + theta_jc)
