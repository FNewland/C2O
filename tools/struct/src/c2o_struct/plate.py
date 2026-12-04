"""Rectangular plates: rigidity, sandwich rigidity, natural frequencies (TOOL_MAP T3 ``plate``).

* D = E h^3 / (12 (1 - nu^2)); sandwich D = E_f t_f d^2 / (2 (1 - nu_f^2)), d = t_c + t_f
  (thin equal faces, core carries shear only)
* simply supported on four edges (SSSS), Navier closed form
  f_mn = (pi/2) [(m/a)^2 + (n/b)^2] sqrt(D / (rho h))
* SSSS and clamped (CCCC) by a finite-difference eigen-solve of D lap^2 w = rho h omega^2 w
  on three grids with Richardson extrapolation (second-order scheme): the numerical route for
  edges without a closed form and the independent check of the closed form.
"""
from __future__ import annotations

import math

import numpy as np
from scipy.sparse import diags, identity, kron
from scipy.sparse.linalg import eigsh


def rigidity(E: float, h: float, nu: float) -> float:
    return E * h ** 3 / (12.0 * (1.0 - nu ** 2))


def sandwich_rigidity(E_f: float, nu_f: float, t_f: float, t_c: float) -> float:
    """Bending rigidity of a sandwich with two equal thin faces (faces' own bending neglected)."""
    d = t_c + t_f
    return E_f * t_f * d ** 2 / (2.0 * (1.0 - nu_f ** 2))


def sandwich_shear_stiffness(G_c: float, t_f: float, t_c: float) -> float:
    """Transverse shear stiffness per unit width S = G_c d^2 / t_c (N/m), d = t_c + t_f."""
    return G_c * (t_c + t_f) ** 2 / t_c


def ssss_frequency_with_shear(a: float, b: float, D: float, S: float, rho_h: float, m: int = 1,
                              n: int = 1) -> float:
    """SSSS sandwich with core shear: 1/f^2 = 1/f_bending^2 + 1/f_shear^2,
    f_shear = (1/2pi) sqrt(S pi^2 ((m/a)^2 + (n/b)^2) / (rho h)) (exact for this mode shape
    when the faces' own bending is neglected)."""
    fb = ssss_frequency(a, b, D, rho_h, m, n)
    fs = math.sqrt(S * math.pi ** 2 * ((m / a) ** 2 + (n / b) ** 2) / rho_h) / (2 * math.pi)
    return 1.0 / math.sqrt(1.0 / fb ** 2 + 1.0 / fs ** 2)


def ssss_frequency(a: float, b: float, D: float, rho_h: float, m: int = 1, n: int = 1) -> float:
    return math.pi / 2.0 * ((m / a) ** 2 + (n / b) ** 2) * math.sqrt(D / rho_h)


def frequency_parameter(f: float, a: float, D: float, rho_h: float) -> float:
    """Leissa's lambda = omega a^2 sqrt(rho h / D)."""
    return 2.0 * math.pi * f * a ** 2 * math.sqrt(rho_h / D)


def _d2(m: int, h: float):
    return diags([1.0, -2.0, 1.0], [-1, 0, 1], shape=(m, m)) / h ** 2


def _d4(m: int, h: float, clamped: bool):
    main = 6.0 * np.ones(m)
    main[0] = main[-1] = 7.0 if clamped else 5.0      # ghost node w_-1 = +w_1 (clamped) or -w_1 (SS)
    return diags([np.ones(m - 2), -4 * np.ones(m - 1), main, -4 * np.ones(m - 1), np.ones(m - 2)],
                 [-2, -1, 0, 1, 2], shape=(m, m)) / h ** 4


def fd_frequency(a: float, b: float, D: float, rho_h: float, n: int = 40, bc: str = "SSSS",
                 k: int = 1) -> np.ndarray:
    """Lowest ``k`` frequencies (Hz) on an n x round(n b/a) interior grid."""
    if bc not in ("SSSS", "CCCC"):
        raise ValueError("fd_frequency handles SSSS and CCCC")
    nx, ny = n, max(3, int(round(n * b / a)))
    hx, hy = a / (nx + 1), b / (ny + 1)
    cl = bc == "CCCC"
    A = (kron(identity(ny), _d4(nx, hx, cl)) + 2 * kron(_d2(ny, hy), _d2(nx, hx))
         + kron(_d4(ny, hy, cl), identity(nx))).tocsc()
    lam = np.sort(eigsh(A, k=k, sigma=0, which="LM", return_eigenvectors=False))
    return np.sqrt(D / rho_h * lam) / (2.0 * math.pi)


def fd_study(a: float, b: float, D: float, rho_h: float, bc: str = "SSSS",
             grids: tuple[int, int, int] = (20, 40, 80)) -> dict:
    """Three grids (each twice the last) and the Richardson value (4 f_fine - f_mid) / 3."""
    f = [float(fd_frequency(a, b, D, rho_h, n, bc)[0]) for n in grids]
    return dict(grids=list(grids), f=f, richardson=(4.0 * f[2] - f[1]) / 3.0)


def bench_frequency_parameter(bc: str, aspect: float = 1.0, grids: tuple = (20, 40, 80)) -> float:
    """Benchmark wrapper: Leissa's lambda of the fundamental mode, by the FD route."""
    a, D, rho_h = 1.0, 1.0, 1.0
    f = fd_study(a, a / aspect, D, rho_h, bc, tuple(grids))["richardson"]
    return frequency_parameter(f, a, D, rho_h)


def bench_panel_fd(a: float, b: float, E: float, h: float, nu: float, mass: float) -> float:
    """Benchmark wrapper: SSSS panel by the FD route (Richardson value, Hz)."""
    return fd_study(a, b, rigidity(E, h, nu), mass / (a * b))["richardson"]
