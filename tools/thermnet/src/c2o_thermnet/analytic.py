"""Closed forms used as benchmarks and hand checks for the network solver.

* single isothermal node: radiative equilibrium and the exact heating/cooling time
* two nodes coupled by a conductance (no sink): exponential approach to the mean
* one-dimensional slab, adiabatic at x = 0, face x = L stepped to 0 at t = 0:
  the series solution (Carslaw & Jaeger) and its k-node lumped model
* heater authority, linearised radiative conductance
"""
from __future__ import annotations

import math

import numpy as np

from .network import SIGMA


def equilibrium_temperature(Q: float, epsA: float) -> float:
    """T with Q = eps A sigma T^4 (K)."""
    if Q <= 0 or epsA <= 0:
        raise ValueError("Q and eps A must be > 0")
    return (Q / (epsA * SIGMA)) ** 0.25


def _F(T: float, Te: float) -> float:
    # integral of dT / (Te^4 - T^4) = [ln|(Te+T)/(Te-T)|/4 + atan(T/Te)/2] / Te^3
    return (0.25 * math.log(abs((Te + T) / (Te - T))) + 0.5 * math.atan(T / Te)) / Te ** 3


def radiative_time(C: float, epsA: float, T0: float, T1: float, Q: float = 0.0) -> float:
    """Time (s) for a single node C dT/dt = Q - eps A sigma T^4 to go from T0 to T1.

    Q = 0: t = C/(3 sigma eps A) (1/T1^3 - 1/T0^3). Q > 0: exact integral with
    Te = (Q/(sigma eps A))^(1/4); T1 must lie between T0 and Te.
    """
    if Q == 0.0:
        return C / (3 * SIGMA * epsA) * (T1 ** -3 - T0 ** -3)
    Te = equilibrium_temperature(Q, epsA)
    if not (min(T0, Te) <= T1 <= max(T0, Te)) or T1 == Te:
        raise ValueError("T1 must lie between T0 and the equilibrium temperature")
    return C / (SIGMA * epsA) * (_F(T1, Te) - _F(T0, Te))


def radiative_cooling_temperature(C: float, epsA: float, T0: float, t: float) -> float:
    """T(t) of a node radiating to 0 K with no input: (T0^-3 + 3 sigma eps A t / C)^(-1/3)."""
    return (T0 ** -3 + 3 * SIGMA * epsA * t / C) ** (-1.0 / 3.0)


def two_node(C1: float, C2: float, G: float, T1_0: float, T2_0: float, t: float) -> tuple[float, float]:
    """Two nodes joined by G (no other path): T_i = T_m +- dT0 C_j/(C1+C2) exp(-t/tau),
    T_m = (C1 T1 + C2 T2)/(C1 + C2), tau = C1 C2 / (G (C1 + C2))."""
    Tm = (C1 * T1_0 + C2 * T2_0) / (C1 + C2)
    tau = C1 * C2 / (G * (C1 + C2))
    d = (T1_0 - T2_0) * math.exp(-t / tau)
    return Tm + d * C2 / (C1 + C2), Tm - d * C1 / (C1 + C2)


def slab_exact(xi: float, fo, n_terms: int = 200):
    """theta(x/L, Fo) of a slab, adiabatic at x = 0, face x = L held at 0, theta(0) = 1.

    theta = sum 2 (-1)^n / l_n cos(l_n xi) exp(-l_n^2 Fo), l_n = (2n+1) pi/2.
    """
    fo = np.asarray(fo, float)
    s = np.zeros_like(fo)
    for n in range(n_terms):
        lam = (2 * n + 1) * math.pi / 2
        s = s + 2 * (-1) ** n / lam * math.cos(lam * xi) * np.exp(-lam * lam * fo)
    return s


def slab_network(k: int):
    """The k-node lumped model of the same slab as a :class:`Network` (L = 1, a = 1, rho c A = 1),
    plus the boundary conductance from the last node to the held face."""
    from .network import Link, Network
    dx = 1.0 / k
    names = [f"n{i}" for i in range(k)]
    links = [Link(names[i], names[i + 1], 1.0 / dx) for i in range(k - 1)]
    return Network(names, np.full(k, dx), links), 1.0 / (dx / 2)


def slab_lumped(k: int, fo) -> np.ndarray:
    """theta of node 1 (next to the adiabatic face) for the k-node model, by matrix exponential."""
    from scipy.linalg import expm
    net, g_face = slab_network(k)
    A = net.jacobian(np.ones(k))
    A[k - 1, k - 1] -= g_face
    M = A / net.C[:, None]
    x0 = np.ones(k)
    return np.array([(expm(M * f) @ x0)[0] for f in np.atleast_1d(fo)])


def slab_node1_error(k: int, fo_lo: float = 0.05, fo_hi: float = 1.5, n: int = 300) -> float:
    """max |theta_model(node 1) - theta_exact(x_1)| over fo_lo <= Fo <= fo_hi (books/S2 ch06)."""
    fo = np.linspace(fo_lo, fo_hi, n)
    return float(np.max(np.abs(slab_lumped(k, fo) - slab_exact(0.5 / k, fo))))


def linear_radiative_conductance(epsA: float, T: float) -> float:
    """4 sigma (eps A) T^3 (W/K)."""
    return 4 * SIGMA * epsA * T ** 3


def secant_radiative_conductance(epsA: float, T1: float, T2: float) -> float:
    """Exact sigma (eps A)(T1^2 + T2^2)(T1 + T2) (W/K)."""
    return SIGMA * epsA * (T1 * T1 + T2 * T2) * (T1 + T2)


__all__ = ["equilibrium_temperature", "radiative_time", "radiative_cooling_temperature", "two_node",
           "slab_exact", "slab_network", "slab_lumped", "slab_node1_error", "linear_radiative_conductance",
           "secant_radiative_conductance"]
