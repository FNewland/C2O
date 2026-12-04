"""S2 Chapter 14 -- the simulator's own thermal network used as the "test article".

Loads sim/packages/smo-simulator/src/smo_simulator/models/thermal_network.py by file path (the simulator
is run as a separate program's module, read-only; nothing in sim/ is modified) and wraps it so the
correlation scripts can obtain "measured" temperatures from code that is independent of the book's
model in ch13_netlib.py.
"""
from __future__ import annotations

import importlib.util
import sys
sys.dont_write_bytecode = True  # no __pycache__ outside the volume
import math
import sys

import numpy as np

import ch13_netlib as nl

_P = nl.REPO / "sim/packages/smo-simulator/src/smo_simulator/models/thermal_network.py"
_spec = importlib.util.spec_from_file_location("sim_thermal_network", _P)
tn = importlib.util.module_from_spec(_spec)
sys.modules["sim_thermal_network"] = tn
_spec.loader.exec_module(tn)


def build(stowed: bool):
    net, init = tn.build_network(nl.TCS["network"])
    names = net.names
    extra = []
    if stowed:
        g = float(nl.TCS["network"]["stowed_wing_contact_w_per_k"])
        for w, p in nl.TCS["network"]["wing_panels"].items():
            extra.append((net.index[w], net.index[p], g))
    ea = [0.0] * len(names)
    for s in net.surfaces:
        if stowed and s.wing is not None:
            continue
        ea[net.index[s.node]] += s.epsilon * s.area_m2
    return net, extra, ea


def steady(net, extra, ea, q_abs, power, fixed=None, T0=290.0):
    """Steady state of the simulator network by Newton on its own derivatives()."""
    from scipy.optimize import fsolve
    sol = tn.NetworkSolver(net, {n: T0 - nl.K0 for n in net.names})
    fixed = fixed or {}
    fi = {net.index[k]: v for k, v in fixed.items()}
    free = [k for k in range(len(net.names)) if k not in fi]

    def full(x):
        T = [T0] * len(net.names)
        for k, v in zip(free, x):
            T[k] = v
        for k, v in fi.items():
            T[k] = v
        return T

    def res(x):
        sol.T = full(x)
        d = sol.derivatives(list(q_abs), list(ea), list(power), extra)
        return [d[k] for k in free]

    x = fsolve(res, [T0] * len(free), xtol=1e-12, maxfev=20000)
    T = np.array(full(x))
    sol.T = list(T)
    resid = np.array(sol.derivatives(list(q_abs), list(ea), list(power), extra))
    return T, resid


def orbit_hk(beta_deg, env, power, n_orbits_settle=8, n_orbits_rec=3, dt=10.0, sample_s=60.0,
             heaters=None):
    """Transient of the simulator network in nadir attitude; returns samples every sample_s (K)."""
    net, extra, _ = build(stowed=False)
    sol = tn.NetworkSolver(net, {n: 15.0 for n in net.names},
                           nl.TCS["network"]["integration"]["stability_fraction"],
                           nl.TCS["network"]["integration"]["max_step_s"])
    S, alb, olr = env
    envd = {"solar_flux_w_m2": S, "albedo": alb, "earth_ir_w_m2": olr}
    heaters = heaters or []
    state = {h.node: False for h in heaters}
    b = math.radians(beta_deg)
    rec_t, rec_T = [], []
    t = 0.0
    T_total = (n_orbits_settle + n_orbits_rec) * nl.PERIOD_S
    next_sample = n_orbits_settle * nl.PERIOD_S
    while t < T_total:
        u = 2 * math.pi * ((t % nl.PERIOD_S) / nl.PERIOD_S)
        sun = (-math.cos(b) * math.sin(u), math.sin(b), math.cos(b) * math.cos(u))
        rd = math.cos(b) * math.cos(u)
        lit = not (rd < 0 and math.sqrt(1 - rd * rd) < 1 / nl.HRATIO)
        sada = math.degrees(math.atan2(sun[2], sun[0]))
        geo = tn.Geometry(sun_body=sun, nadir_body=(0.0, 0.0, -1.0), sun_fraction=1.0 if lit else 0.0,
                          albedo_cos=max(0.0, rd), h_ratio=nl.HRATIO, sada_angle_deg=sada)
        arr = {}
        if lit:
            for s in net.surfaces:
                if not s.array_face or s.side != "front":
                    continue
                n = tn.wing_normal(sada) if s.wing else s.normal
                c = max(0.0, sum(x * y for x, y in zip(n, sun)))
                arr[s.array_face] = nl.K_BOL * (S / 1361.0) * nl.CELL_AREA[s.array_face] * c
        q, ea = tn.absorbed_flux(net, geo, envd, arr)
        P = list(power)
        for h in heaters:
            i = net.index[h.node]
            Tc = sol.T[i] - nl.K0
            if Tc <= h.on_c:
                state[h.node] = True
            elif Tc >= h.off_c:
                state[h.node] = False
            if state[h.node]:
                P[i] += h.power
        sol.step(dt, q, ea, P)
        t += dt
        if t >= next_sample - 1e-9:
            rec_t.append(t - n_orbits_settle * nl.PERIOD_S)
            rec_T.append(list(sol.T))
            next_sample += sample_s
    return net.names, np.array(rec_t), np.array(rec_T)
