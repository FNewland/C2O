"""Two-dimensional finite-volume field solver for quasi-TEM board lines.

The independent route for every impedance the closed forms give. The cross-section is a
rectangular box on a rectilinear grid whose lines fall on every dielectric interface and
every strip edge, fine near the strips and growing geometrically towards the walls. Ground
planes are fixed at 0 V, strip conductors (with their thickness) at +1 V, or +1 V / -1 V for
the odd mode of a pair; the box sides (and, for a microstrip, a lid far above) are grounded.
Laplace's equation div(eps grad phi) = 0 is discretised by finite volumes (edge coefficient =
permittivity-weighted dual length / edge length) and solved with scipy.sparse. The
capacitance per unit length is the field energy, C = 2 W / sum V_i^2, computed once with the
dielectrics and once in air:

    Z0 = 1 / (c sqrt(C C_air)),   er_eff = C / C_air,   Z_diff = 2 Z_odd.

Agreement with Cohn's exact stripline is better than 0.5 % at the default resolution
(8 cells across the thinner dielectric, then 16 and 32, extrapolated).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve

EPS0 = 8.8541878128e-12
C0 = 299792458.0


@dataclass
class Section:
    """``layers``: (thickness m, er) from the bottom plane (y = 0) upwards. ``strips``:
    (x_left, width, y_bottom, thickness, volts). ``top_plane``: a plane on the last layer
    (stripline); otherwise air of height ``air_above`` and a grounded lid."""
    layers: list[tuple[float, float]]
    strips: list[tuple[float, float, float, float, float]]
    top_plane: bool
    width: float
    air_above: float = 0.0


def _axis(breaks: list[float], fine: float, fine_lo: float, fine_hi: float,
          growth: float = 1.2) -> np.ndarray:
    """Grid lines through every break point; step ``fine`` inside [fine_lo, fine_hi], growing by
    ``growth`` per cell away from that band, never larger than the interval allows."""
    b = sorted(set(round(x, 15) for x in breaks))
    out = [b[0]]
    for a, c in zip(b[:-1], b[1:]):
        x = a
        while c - x > 1e-15:
            if x >= fine_lo - 1e-15 and x < fine_hi - 1e-15:
                step = fine
            else:
                d = (fine_lo - x) if x < fine_lo else (x - fine_hi)
                step = max(fine, (growth - 1.0) * d)
            step = min(step, c - x)
            n_left = (c - x) / step
            if n_left < 1.5:
                step = c - x if n_left < 1.05 else (c - x) / 2
            x = x + step
            out.append(x)
        out[-1] = c
    return np.array(out)


def _energy(sec: Section, xs: np.ndarray, ys: np.ndarray, with_dielectric: bool) -> float:
    nx, ny = len(xs), len(ys)
    dxs, dys = np.diff(xs), np.diff(ys)
    yc = 0.5 * (ys[:-1] + ys[1:])
    eps_y = np.ones(ny - 1)
    if with_dielectric:
        y0 = 0.0
        for t, er in sec.layers:
            eps_y[(yc > y0) & (yc < y0 + t)] = er
            y0 += t
    eps = np.tile(eps_y, (nx - 1, 1))                         # (nx-1, ny-1)
    fixed = np.zeros((nx, ny), dtype=bool)
    val = np.zeros((nx, ny))
    fixed[0, :] = fixed[-1, :] = fixed[:, 0] = fixed[:, -1] = True
    tol = 1e-12
    for x0, w, y0, t, v in sec.strips:
        ix = (xs >= x0 - tol) & (xs <= x0 + w + tol)
        iy = (ys >= y0 - tol) & (ys <= y0 + t + tol)
        m = np.outer(ix, iy)
        fixed |= m
        val[m] = v
    # horizontal edges (i,j)-(i+1,j): dual height = half of the cells below and above
    epad = np.pad(eps * dys[None, :], ((0, 0), (1, 1)))       # (nx-1, ny+1), eps*dy, zero outside
    cx = 0.5 * (epad[:, :-1] + epad[:, 1:]) / dxs[:, None]    # (nx-1, ny)
    epad = np.pad(eps * dxs[:, None], ((1, 1), (0, 0)))       # (nx+1, ny-1)
    cy = 0.5 * (epad[:-1, :] + epad[1:, :]) / dys[None, :]    # (nx, ny-1)
    idx = -np.ones((nx, ny), dtype=np.int64)
    free = ~fixed
    n = int(free.sum())
    idx[free] = np.arange(n)
    rows, cols, data = [], [], []
    rhs = np.zeros(n)
    diag = np.zeros(n)

    def couple(ai, aj, bi, bj, c):
        ia, ib = idx[ai, aj], idx[bi, bj]
        m = ia >= 0
        np.add.at(diag, ia[m], c[m])
        mb = m & (ib >= 0)
        rows.append(ia[mb]); cols.append(ib[mb]); data.append(-c[mb])
        mf = m & (ib < 0)
        np.add.at(rhs, ia[mf], c[mf] * val[bi[mf], bj[mf]])

    I, J = np.meshgrid(np.arange(nx - 1), np.arange(ny), indexing="ij")
    couple(I, J, I + 1, J, cx); couple(I + 1, J, I, J, cx)
    I, J = np.meshgrid(np.arange(nx), np.arange(ny - 1), indexing="ij")
    couple(I, J, I, J + 1, cy); couple(I, J + 1, I, J, cy)
    rows.append(np.arange(n)); cols.append(np.arange(n)); data.append(diag)
    A = coo_matrix((np.concatenate(data), (np.concatenate(rows), np.concatenate(cols))),
                   shape=(n, n)).tocsr()
    phi = val.copy()
    phi[free] = spsolve(A, rhs)
    return 0.5 * EPS0 * (np.sum(cx * np.diff(phi, axis=0) ** 2) + np.sum(cy * np.diff(phi, axis=1) ** 2))


def _grid(sec: Section, fine: float) -> tuple[np.ndarray, np.ndarray]:
    xb = [0.0, sec.width]
    yb = [0.0]
    for x0, w, y0, t, _ in sec.strips:
        xb += [x0, x0 + w]
        yb += [y0, y0 + t]
    y = 0.0
    for t, _ in sec.layers:
        y += t
        yb.append(y)
    top = y + (0.0 if sec.top_plane else sec.air_above)
    yb.append(top)
    lo = min(s[0] for s in sec.strips) - 2 * fine
    hi = max(s[0] + s[1] for s in sec.strips) + 2 * fine
    xs = _axis(xb, fine, lo, hi)
    ys = _axis(yb, fine, 0.0, y if sec.top_plane else y + max(s[3] for s in sec.strips) + 4 * fine)
    return xs, ys


@dataclass
class FieldResult:
    z0: float
    eeff: float
    c_per_m: float
    cells: int

    def to_dict(self) -> dict:
        return {"z_ohm": float(self.z0), "er_eff": float(self.eeff),
                "c_pF_per_m": float(self.c_per_m * 1e12), "cells": self.cells}


@lru_cache(maxsize=256)
def solve_line(kind: str, w: float, er: float, t: float = 0.0, h: float | None = None,
               h1: float | None = None, h2: float | None = None, s: float | None = None,
               cover: float = 0.0, cells_per_h: int = 8, walls: float = 10.0,
               extrapolate: bool = True) -> FieldResult:
    """Z and er_eff of a line kind (as :func:`c2o_pcb.impedance.line_z0`) by finite volumes.
    For a pair the result is the differential impedance, twice the odd-mode impedance.
    Results are cached per argument set (the solver is deterministic).

    With ``extrapolate`` (default) the line is solved at ``cells_per_h``, twice and four times
    that resolution, and the capacitances are extrapolated to zero cell size (Richardson,
    with the convergence order estimated from the three solutions; the strip edge makes the
    order less than one). Without it, one solve at ``cells_per_h``."""
    if not extrapolate:
        return _solve_once(kind, w, er, t, h, h1, h2, s, cover, cells_per_h, walls)
    r = [_solve_once(kind, w, er, t, h, h1, h2, s, cover, cells_per_h * m, walls) for m in (1, 2, 4)]

    def rich(a, b, c):
        d1, d2 = b - a, c - b
        if d1 == 0 or d2 == 0 or d1 * d2 < 0:
            return c
        q = d1 / d2
        return c + d2 / (q - 1.0) if q > 1.0 else c
    c = rich(*(x.c_per_m for x in r))
    ca = rich(*(x.c_per_m / x.eeff for x in r))
    z = 1.0 / (C0 * math.sqrt(c * ca))
    pair = kind.startswith("diff_")
    return FieldResult(2.0 * z if pair else z, c / ca, c, r[-1].cells)


def _solve_once(kind, w, er, t, h, h1, h2, s, cover, cells_per_h, walls) -> FieldResult:
    pair = kind.startswith("diff_")
    base = kind[5:] if pair else kind
    s = s or 0.0
    if base in ("microstrip", "embedded_microstrip"):
        hh = h
        layers = [(h, er)] + ([(cover, er)] if cover > 0 else [])
        top, y_strip = False, h
        air = max(10.0 * h, 5.0 * (2 * w + s))
    elif base in ("stripline", "stripline_asym"):
        if h1 is None or h2 is None:
            raise ValueError("a stripline needs h1 and h2")
        hh = min(h1, h2)
        layers = [(h1, er), (t, er), (h2, er)] if t > 0 else [(h1, er), (h2, er)]
        top, y_strip, air = True, h1, 0.0
    else:
        raise ValueError(f"unknown line kind {kind!r}")
    fine = min(hh, w) / cells_per_h        # the strip's top and bottom are grid lines whatever t is
    span = (2 * w + s) if pair else w
    width = span + 2 * walls * hh + (0.0 if top else 2 * air)
    x0 = (width - span) / 2.0
    strips = ([(x0, w, y_strip, t, 1.0), (x0 + w + s, w, y_strip, t, -1.0)] if pair
              else [(x0, w, y_strip, t, 1.0)])
    sec = Section(layers, strips, top, width, air)
    xs, ys = _grid(sec, fine)
    v2 = sum(st[4] ** 2 for st in strips)
    c = 2.0 * _energy(sec, xs, ys, True) / v2
    ca = 2.0 * _energy(sec, xs, ys, False) / v2
    z = 1.0 / (C0 * math.sqrt(c * ca))
    return FieldResult(2.0 * z if pair else z, c / ca, c, len(xs) * len(ys))
