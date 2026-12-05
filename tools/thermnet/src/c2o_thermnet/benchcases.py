"""Benchmark entry points: each builds a small case, runs the tool's own solver and
returns one number, so ``benchmarks/*.yaml`` (``c2o.benchmark/1``) can compare it
with a closed form, a published value or a number another C2O volume prints.
Inputs are SI keyword arguments (``c2o_core.bench`` parses the units).
"""
from __future__ import annotations

import math

import numpy as np

from . import analytic
from .environment import ArrayModel, Environment, Orbit, orbit_from_eosat1, orbit_loads, preset
from .network import K0, Link, Network, Surface, s2_network
from .solver import integrate, periodic, steady


# ---------------------------------------------------------------------- solver vs closed forms
def two_node_network(C1: float, C2: float, G: float, T1_0: float, T2_0: float, t: float,
                     method: str = "implicit", dt: float = 1.0) -> float:
    """T1 (K) at time t of two nodes joined by G, integrated by the network solver."""
    net = Network(["a", "b"], np.array([C1, C2]), [Link("a", "b", G)])
    r = integrate(net, np.array([T1_0, T2_0]), t, dt, method=method)
    return float(r.T[-1, 0])


def radiative_cooling_network(C: float, epsA: float, T0: float, t: float, method: str = "implicit",
                              dt: float = 1.0) -> float:
    """T (K) at time t of one node radiating to 0 K from T0, integrated by the network solver."""
    net = Network(["n"], np.array([C]), [], surfaces=[Surface("n", epsA, 0.0, 1.0, (0.0, 0.0, 1.0))])
    r = integrate(net, T0, t, dt, method=method)
    return float(r.T[-1, 0])


def radiative_heating_time_network(C: float, epsA: float, Q: float, T0: float, T1: float,
                                   dt: float = 0.5) -> float:
    """Time (s) for one node with input Q to warm from T0 to T1 (network solver, linear
    interpolation between steps); the closed form is :func:`analytic.radiative_time`."""
    net = Network(["n"], np.array([C]), [], surfaces=[Surface("n", epsA, 0.0, 1.0, (0.0, 0.0, 1.0))])
    t_end = 10 * C / (4 * 5.670374419e-8 * epsA * T1 ** 3)
    for _ in range(8):
        r = integrate(net, T0, t_end, dt, q_ext=np.array([Q]), method="bdf")
        T = r.T[:, 0]
        if T[-1] >= T1:
            break
        t_end *= 2
    k = int(np.argmax(T >= T1))
    return float(r.t[k - 1] + (T1 - T[k - 1]) / (T[k] - T[k - 1]) * dt)


def single_node_steady(Q: float, epsA: float) -> float:
    """Steady temperature (K) of one radiating node with input Q (Newton solver)."""
    net = Network(["n"], np.array([1.0]), [], surfaces=[Surface("n", epsA, 0.0, 1.0, (0.0, 0.0, 1.0))])
    return float(steady(net, np.array([Q])).T[0])


def slab_network_theta(k: int, fo: float, method: str = "bdf") -> float:
    """theta of node 1 of a k-node slab at Fourier number fo, integrated by the network solver.

    The held face is a node of capacitance 1e12 at theta = 0; temperatures carry a 300 K
    offset (the solver works in kelvin)."""
    net, g_face = analytic.slab_network(int(k))
    names = net.names + ["face"]
    links = list(net.conductors) + [Link(names[int(k) - 1], "face", g_face)]
    full = Network(names, np.append(net.C, 1e12), links)
    T0 = np.append(np.full(int(k), 301.0), 300.0)
    r = integrate(full, T0, fo, fo / 2000.0, method=method, rtol=1e-10, atol=1e-10)
    return float(r.T[-1, 0] - 300.0)


def heater_rise_fixed_neighbours(G1: float, G2: float, P: float) -> float:
    """Steady rise (K) of a heated node whose neighbours are held: equals P/(G1+G2)."""
    net = Network(["h", "a", "b"], np.ones(3), [Link("h", "a", G1), Link("h", "b", G2)])
    off = steady(net, np.zeros(3), np.zeros(3), fixed={"a": 263.15, "b": 273.15})
    on = steady(net, np.zeros(3), np.array([P, 0, 0]), fixed={"a": 263.15, "b": 273.15})
    return float(on.T[0] - off.T[0])


# ---------------------------------------------------------------------- heat loads vs closed forms
def _plate(normal, alpha: float, eps: float, area: float) -> Network:
    return Network(["p"], np.array([1000.0]), [], surfaces=[Surface("p", area, alpha, eps, tuple(normal))])


def zenith_plate_sun_average(alpha: float, area: float, S: float, beta: float, altitude: float,
                             r_earth: float, n_phase: int = 3600) -> float:
    """Orbit-average direct sun (W) on a zenith plate; closed form alpha S A cos(beta)/pi."""
    net = _plate((0, 0, 1), alpha, 0.0, area)
    L = orbit_loads(net, Orbit(altitude, r_earth, 5600.0, beta, n_phase), Environment(S, 0.0, 0.0))
    return float(L.mean[0])


def nadir_plate_ir(eps: float, area: float, olr: float, altitude: float, r_earth: float) -> float:
    """Earth IR (W) on a nadir plate; closed form eps A q (R/(R+h))^2."""
    net = _plate((0, 0, -1), 0.0, eps, area)
    L = orbit_loads(net, Orbit(altitude, r_earth, 5600.0, 0.0, 36), Environment(1361.0, 0.0, olr))
    return float(L.mean[0])


def sun_side_plate_average(alpha: float, area: float, S: float, beta: float, altitude: float,
                           r_earth: float, n_phase: int = 3600) -> float:
    """Orbit-average sun (W) on a plate facing the orbit normal (-Y for beta < 0):
    closed form alpha S A |sin beta| (1 - f_ecl) with the cylindrical eclipse fraction."""
    normal = (0, -1, 0) if beta < 0 else (0, 1, 0)
    net = _plate(normal, alpha, 0.0, area)
    L = orbit_loads(net, Orbit(altitude, r_earth, 5600.0, beta, n_phase), Environment(S, 0.0, 0.0))
    return float(L.mean[0])


# ---------------------------------------------------------------------- EOSAT-1 consistency
def _cfg():
    from c2o_core import eosat1
    return eosat1.load()


def eosat1_body_q_abs(beta: float, n_phase: int = 3600) -> float:
    """Orbit-average absorbed heat on the six body faces (W), nominal environment, nadir,
    cells extracting (books/S2 NUMBERS H3)."""
    cfg = _cfg()
    net = s2_network()      # the network S2 prints (former propulsion nodes)
    L = orbit_loads(net, orbit_from_eosat1(cfg, beta, n_phase), preset("nominal"),
                    array=ArrayModel.from_eosat1(cfg), wings=False)
    return float(L.mean.sum())


def eosat1_body_t_eq(beta: float, P_int: float, env: str = "nominal") -> float:
    """Single-node body orbit-average equilibrium (K), books/S2 NUMBERS H4."""
    cfg = _cfg()
    net = s2_network()      # the network S2 prints (former propulsion nodes)
    wings = [n for n in net.names if n.startswith("wing")]
    body = net.lump({"body": [n for n in net.names if n not in wings]}, drop=wings)
    L = orbit_loads(body, orbit_from_eosat1(cfg, beta, 3600), preset(env), array=ArrayModel.from_eosat1(cfg))
    return float(steady(body, L.mean, np.array([P_int])).T[0])


_WE63 = {"nominal": ({"obc": 3.0, "structure": 3.0, "ttc": 5.75, "aocs": 9.0, "payload": 2.4}, "nominal"),
         "hot": ({"obc": 3.0, "structure": 18.0, "ttc": 5.75, "aocs": 9.0, "payload": 5.5}, "hot")}


def eosat1_we63_mean(case_index: int, node_index: int) -> float:
    """books/S2 WE6.3 (ch06_network.py): periodic orbit-mean temperature (K) of a node.
    case_index 0 nominal (cooler off) / 1 hot; node_index into the tcs.yaml node list."""
    cfg = _cfg()
    net = s2_network()      # the network S2 prints (former propulsion nodes)
    P, env = _WE63[("nominal", "hot")[int(case_index)]]
    L = orbit_loads(net, orbit_from_eosat1(cfg, math.radians(-30.44), 720), preset(env),
                    array=ArrayModel.from_eosat1(cfg))
    r = periodic(net, L, net.vector(P))
    return float(r.T[:, int(node_index)].mean())


def eosat1_we73_battery_duty() -> float:
    """books/S2 WE7.3 configured case: battery heater duty, cold environment, tumbling,
    beta -30.44 deg, load shed (OBC line 6 W, receiver 1.5 W), battery and OBC thermostats."""
    cfg = _cfg()
    net = s2_network()      # the network S2 prints (former propulsion nodes)
    L = orbit_loads(net, orbit_from_eosat1(cfg, math.radians(-30.44), 720), preset("cold"),
                    attitude="tumble", array=ArrayModel.from_eosat1(cfg))
    r = periodic(net, L, net.vector({"obc": 3.0, "structure": 3.0, "ttc": 1.5}))
    return float(r.duty["battery"])





def eosat1_heater_authority(node: str, power: float) -> float:
    """Heater authority P/G (K) of an EOSAT-1 node, conduction plus linearised internal
    radiation at 15 C (books/S2 NUMBERS H5)."""
    from .heaters import authority
    return float(authority(s2_network(), node, power)["authority_K"])
