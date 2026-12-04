"""Steady-state and transient solutions of a :class:`~c2o_thermnet.network.Network`.

* :func:`steady` - Newton-Raphson on the nonlinear balance with the analytic
  Jacobian; nodes can be held at a temperature (``fixed``), and the heat each
  held node needs is returned (heater sizing).
* :func:`integrate` - transient from an initial state with constant or tabulated
  loads: ``"implicit"`` (backward Euler, Newton per step), ``"explicit"`` (the
  simulator's scheme: Euler sub-stepped to <= ``stability_fraction`` x the
  smallest node time constant and <= ``max_step``), ``"bdf"`` / ``"radau"``
  (``scipy.integrate.solve_ivp``, no thermostats).
* :func:`periodic` - orbit-to-orbit iteration to the periodic steady state with
  thermostat heaters, energy closure and heater duty.

Thermostats switch ON at or below ``on`` and OFF at or above ``off``, evaluated
at the start of each (sub-)step: the books/S2 and simulator convention.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Callable, Mapping

import numpy as np

from .environment import OrbitLoads
from .network import SIGMA, Heater, Network

METHODS = ("implicit", "explicit", "bdf", "radau")


class SolverError(RuntimeError):
    pass


# ---------------------------------------------------------------------- steady
@dataclass
class SteadyResult:
    T: np.ndarray
    iterations: int
    held_power: dict[str, float]          # W that must enter each held node
    names: list[str]

    def as_c(self) -> dict[str, float]:
        return {nm: float(self.T[i] - 273.15) for i, nm in enumerate(self.names)}


def steady(net: Network, q_ext: np.ndarray, P: np.ndarray | None = None, T0: float = 290.0,
           fixed: Mapping[str, float] | None = None, tol: float = 1e-9, max_iter: int = 80) -> SteadyResult:
    """Steady temperatures (K). ``fixed``: {node: T_K} held (their balance is not solved)."""
    n = net.n
    P = np.zeros(n) if P is None else np.asarray(P, float)
    fixed = dict(fixed or {})
    fi = {net.idx[k]: float(v) for k, v in fixed.items()}
    free = np.array([k for k in range(n) if k not in fi], int)
    T = np.full(n, float(T0))
    for k, v in fi.items():
        T[k] = v
    it = 0
    for it in range(1, max_iter + 1):
        f = net.net_flow(T, q_ext, P)[free]
        J = net.jacobian(T)[np.ix_(free, free)]
        dT = np.linalg.solve(J, -f)
        # damp very large first steps (cold start far from the solution)
        big = np.max(np.abs(dT)) if dT.size else 0.0
        if big > 100.0:
            dT *= 100.0 / big
        T[free] += dT
        if np.any(T[free] <= 0):
            raise SolverError("steady: Newton left the physical range (T <= 0 K)")
        if big < tol:
            break
    else:
        raise SolverError(f"steady: no convergence in {max_iter} iterations")
    held = {}
    if fi:
        f = net.net_flow(T, q_ext, P)
        held = {net.names[k]: float(-f[k]) for k in fi}
    return SteadyResult(T, it, held, list(net.names))


# ---------------------------------------------------------------------- stepping kernels
def _thermostats(heaters: Mapping[str, Heater], state: dict, T: np.ndarray, ix: dict,
                 stuck: Mapping[str, bool]) -> None:
    for k, h in heaters.items():
        tk = T[ix[h.node]]
        if stuck.get(k) is True:
            state[k] = True
        elif stuck.get(k) == "open":
            state[k] = False
        elif tk <= h.on:
            state[k] = True
        elif tk >= h.off:
            state[k] = False


def _implicit_step(net: Network, T: np.ndarray, dt: float, q: np.ndarray, P: np.ndarray) -> np.ndarray:
    Cdt = net.C / dt
    Tn = T.copy()
    for _ in range(30):
        r = Cdt * (Tn - T) - net.net_flow(Tn, q, P)
        Jm = np.diag(Cdt) - net.jacobian(Tn)
        d = np.linalg.solve(Jm, -r)
        Tn = Tn + d
        if np.max(np.abs(d)) < 1e-10:
            return Tn
    raise SolverError("implicit step: Newton did not converge (reduce the step)")


def explicit_substeps(net: Network, dt: float, stability_fraction: float = 0.4, max_step: float = 20.0,
                      T_ref: float = 300.0) -> int:
    """Number of explicit sub-steps for a step ``dt`` (the simulator's rule)."""
    tau_min = float(np.min(net.C / (-np.diag(net.jacobian(np.full(net.n, T_ref))))))
    return max(1, int(math.ceil(dt / min(max_step, stability_fraction * tau_min))))


# ---------------------------------------------------------------------- transient
@dataclass
class TransientResult:
    t: np.ndarray
    T: np.ndarray                 # len(t) x n, K
    names: list[str]
    on: np.ndarray | None = None  # len(t) x n_heaters, heater state over the step ending at t
    heater_names: list[str] = field(default_factory=list)
    method: str = ""

    def node(self, name: str) -> np.ndarray:
        return self.T[:, self.names.index(name)]


def integrate(net: Network, T0, t_end: float, dt: float, q_ext=None, P=None,
              method: str = "implicit", heaters: Mapping[str, Heater] | None = None,
              stuck: Mapping[str, bool] | None = None, stability_fraction: float = 0.4,
              max_step: float = 20.0, rtol: float = 1e-8, atol: float = 1e-6) -> TransientResult:
    """Transient from ``T0`` (K, scalar or vector) to ``t_end`` with output every ``dt``.

    ``q_ext`` and ``P``: None, a constant node vector, or a callable ``f(t) -> vector``.
    """
    if method not in METHODS:
        raise ValueError(f"method must be one of {METHODS}")
    n = net.n
    T = np.full(n, float(T0)) if np.isscalar(T0) else np.array(T0, float)
    zero = np.zeros(n)

    def as_fn(x):
        if x is None:
            return lambda t: zero
        if callable(x):
            return x
        v = np.asarray(x, float)
        return lambda t: v

    qf, pf = as_fn(q_ext), as_fn(P)
    heaters = dict(net.heaters if heaters is None else heaters)
    stuck = dict(stuck or {})
    nsteps = int(round(t_end / dt))
    times = np.arange(nsteps + 1) * dt
    if method in ("bdf", "radau"):
        if heaters:
            raise SolverError(f"{method}: thermostat heaters need the implicit or explicit method")
        from scipy.integrate import solve_ivp
        sol = solve_ivp(lambda t, x: net.net_flow(x, qf(t), pf(t)) / net.C, (0.0, times[-1]), T,
                        method=method.upper() if method == "bdf" else "Radau", t_eval=times,
                        jac=lambda t, x: net.jacobian(x) / net.C[:, None], rtol=rtol, atol=atol)
        if not sol.success:
            raise SolverError(sol.message)
        return TransientResult(sol.t, sol.y.T, list(net.names), method=method)
    ix = net.idx
    state = {k: False for k in heaters}
    rec, on_rec = [T.copy()], [[False] * len(heaters)]
    nsub = explicit_substeps(net, dt, stability_fraction, max_step) if method == "explicit" else 1
    h = dt / nsub
    for k in range(nsteps):
        t0 = times[k]
        on_any = {kk: False for kk in heaters}
        for s in range(nsub):
            t = t0 + s * h
            Ph = pf(t).copy()
            _thermostats(heaters, state, T, ix, stuck)
            for kk, ht in heaters.items():
                if state[kk]:
                    Ph[ix[ht.node]] += ht.power
                    on_any[kk] = True
            if method == "implicit":
                T = _implicit_step(net, T, h, qf(t + h), Ph)
            else:
                T = T + h * net.net_flow(T, qf(t), Ph) / net.C
        rec.append(T.copy())
        on_rec.append([on_any[kk] for kk in heaters])
    return TransientResult(times, np.array(rec), list(net.names), np.array(on_rec), list(heaters), method)


# ---------------------------------------------------------------------- periodic
@dataclass
class PeriodicResult:
    t: np.ndarray                 # s, end of each step of the last orbit
    T: np.ndarray                 # n_phase x n, K, last orbit
    names: list[str]
    orbits: int
    converged: bool
    duty: dict[str, float]
    heater_energy_J: dict[str, float]
    energy_closure_J: float
    throughput_J: float
    method: str
    substeps: int = 1
    P: np.ndarray | None = None
    duty_history: dict[str, list[float]] = field(default_factory=dict)   # per orbit, all orbits run
    mean_history: list[np.ndarray] = field(default_factory=list)          # orbit-mean T per orbit (K)

    def duty_average(self, n_orbits: int) -> dict[str, float]:
        """Heater duty averaged over the last ``n_orbits`` orbits run (a thermostat whose
        cycle does not lock to the orbit gives a different duty every orbit)."""
        return {k: float(np.mean(v[-n_orbits:])) for k, v in self.duty_history.items()}

    def mean_average_c(self, n_orbits: int) -> dict[str, float]:
        m = np.mean(self.mean_history[-n_orbits:], axis=0) - 273.15
        return {nm: float(m[i]) for i, nm in enumerate(self.names)}

    def stats_c(self) -> dict[str, dict[str, float]]:
        return {nm: {"mean": float(self.T[:, i].mean() - 273.15), "min": float(self.T[:, i].min() - 273.15),
                     "max": float(self.T[:, i].max() - 273.15)} for i, nm in enumerate(self.names)}

    def node(self, name: str) -> np.ndarray:
        return self.T[:, self.names.index(name)]


def periodic(net: Network, loads: OrbitLoads, P=None, method: str = "implicit",
             heaters: Mapping[str, Heater] | None = None, stuck: Mapping[str, bool] | None = None,
             tol: float = 1e-3, max_orbits: int = 80, min_orbits: int = 1, T_init=None,
             stability_fraction: float = 0.4, max_step: float = 20.0) -> PeriodicResult:
    """Iterate orbits until the node temperatures repeat within ``tol`` K.

    ``P``: dissipation, a node vector or an n_phase x n table. Start: ``T_init`` or
    the orbit-average steady state. Heater duty, heater energy and the energy closure
    (stored energy change minus (absorbed + dissipated - radiated)) are for the last orbit.
    """
    if method not in ("implicit", "explicit"):
        raise ValueError("periodic: method must be 'implicit' or 'explicit'")
    q = loads.q_abs
    N, n = q.shape
    Ptab = np.zeros((N, n)) if P is None else np.asarray(P, float)
    if Ptab.ndim == 1:
        Ptab = np.tile(Ptab, (N, 1))
    heaters = dict(net.heaters if heaters is None else heaters)
    stuck = dict(stuck or {})
    period = loads.orbit.period
    dt = period / N
    if T_init is None:
        T = steady(net, q.mean(0), Ptab.mean(0)).T
    else:
        T = np.full(n, float(T_init)) if np.isscalar(T_init) else np.array(T_init, float)
    ix = net.idx
    state = {k: False for k in heaters}
    nsub = explicit_substeps(net, dt, stability_fraction, max_step) if method == "explicit" else 1
    h = dt / nsub
    hist = np.zeros((N, n))
    converged = False
    orb = 0
    duty_hist: dict[str, list[float]] = {k: [] for k in heaters}
    mean_hist: list[np.ndarray] = []
    for orb in range(1, max_orbits + 1):
        T_start = T.copy()
        E0 = float(np.sum(net.C * T))
        on_time = {k: 0.0 for k in heaters}
        E_in = E_rad = 0.0
        for k in range(N):
            for _ in range(nsub):
                Ph = Ptab[k].copy()
                _thermostats(heaters, state, T, ix, stuck)
                for kk, ht in heaters.items():
                    if state[kk]:
                        Ph[ix[ht.node]] += ht.power
                        on_time[kk] += h
                if method == "implicit":
                    Tn = _implicit_step(net, T, h, q[k], Ph)
                    E_rad += float(np.sum(net.emit * SIGMA * Tn ** 4)) * h
                else:
                    E_rad += float(np.sum(net.emit * SIGMA * T ** 4)) * h
                    Tn = T + h * net.net_flow(T, q[k], Ph) / net.C
                E_in += float(np.sum(q[k] + Ph)) * h
                T = Tn
            hist[k] = T
        for kk in heaters:
            duty_hist[kk].append(on_time[kk] / period)
        mean_hist.append(hist.mean(0))
        if orb >= min_orbits and np.max(np.abs(T - T_start)) < tol:
            converged = True
            break
    E1 = float(np.sum(net.C * T))
    duty = {k: v / period for k, v in on_time.items()}
    return PeriodicResult(np.arange(1, N + 1) * dt, hist.copy(), list(net.names), orb, converged, duty,
                          {k: heaters[k].power * v for k, v in on_time.items()},
                          (E1 - E0) - (E_in - E_rad), E_in, method, nsub, Ptab.mean(0), duty_hist, mean_hist)


__all__ = ["METHODS", "SolverError", "SteadyResult", "steady", "integrate", "explicit_substeps",
           "TransientResult", "periodic", "PeriodicResult"]
