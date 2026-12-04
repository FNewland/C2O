"""Heater sizing and thermostat performance.

* authority P/G and time constant C/G of a heated node (conduction, optionally
  with the linearised internal radiation 4 sigma (eps A) T^3)
* required power for a target temperature: hand form G (T_target - T_sink) with
  the conductance-weighted sink, and the network form (node held at the target in
  the orbit-average steady state; the heat the held node needs)
* installed power for a duty limit (the 70 % rule: P_installed = P_req / 0.7)
* duty, cycles and min/max from a periodic thermostat run
"""
from __future__ import annotations

import math
from typing import Mapping

import numpy as np

from .network import SIGMA, Network
from .solver import PeriodicResult, steady


def authority(net: Network, node: str, power: float, T_ref: float = 288.15,
              radiation: bool = True) -> dict:
    """Heater authority P/G (K) and time constant C/G (s) of ``node``."""
    i = net.idx[node]
    g_c = float(net.G[i].sum())
    g_r = float(4 * SIGMA * T_ref ** 3 * net.R[i].sum()) if radiation else 0.0
    g = g_c + g_r
    return {"node": node, "power_W": power, "G_cond_W_per_K": g_c, "G_rad_lin_W_per_K": g_r,
            "G_W_per_K": g, "authority_K": power / g, "authority_cond_only_K": power / g_c if g_c else math.inf,
            "C_J_per_K": float(net.C[i]), "tau_s": float(net.C[i]) / g, "T_ref_K": T_ref}


def sink_temperature(net: Network, T: np.ndarray, node: str) -> float:
    """Conductance-weighted temperature of the neighbours of ``node`` (K)."""
    i = net.idx[node]
    g = net.G[i]
    return float(np.sum(g * T) / g.sum())


def required_power_hand(G: float, T_target: float, T_sink: float) -> float:
    """P = G (T_target - T_sink), never negative (W)."""
    return max(0.0, G * (T_target - T_sink))


def installed_power(p_required: float, duty_limit: float = 0.7) -> float:
    """Installed heater power so that the required power is met at ``duty_limit``."""
    if not 0 < duty_limit <= 1:
        raise ValueError("duty_limit in (0, 1]")
    return p_required / duty_limit


def required_power_network(net: Network, q_ext: np.ndarray, P: np.ndarray, node: str, T_target: float,
                           fixed: Mapping[str, float] | None = None) -> dict:
    """Orbit-average power that holds ``node`` at ``T_target`` with the rest of the network free.

    Returns the required power (0 if the node is already warmer), the free (unheated)
    temperature of the node and the network temperatures with the node held.
    """
    free = steady(net, q_ext, P, fixed=fixed)
    held = steady(net, q_ext, P, fixed={**(fixed or {}), node: T_target})
    p = held.held_power[node]
    return {"node": node, "T_target_K": T_target, "T_free_K": float(free.T[net.idx[node]]),
            "P_required_W": max(0.0, p), "P_balance_W": p, "T_held_K": held.T, "T_free_all_K": free.T}


def network_rise(net: Network, q_ext: np.ndarray, P: np.ndarray, node: str, power: float) -> dict:
    """Steady rise of ``node`` (and the others) when ``power`` is added to it (network authority)."""
    base = steady(net, q_ext, P)
    extra = np.zeros(net.n)
    extra[net.idx[node]] = power
    hot = steady(net, q_ext, np.asarray(P, float) + extra)
    d = hot.T - base.T
    return {"node": node, "power_W": power, "rise_K": float(d[net.idx[node]]),
            "rise_all_K": {nm: float(d[i]) for i, nm in enumerate(net.names)},
            "slope_K_per_W": float(d[net.idx[node]]) / power}


def thermostat_summary(res: PeriodicResult, heater: str, node: str) -> dict:
    """Duty, energy per orbit and node extremes of a periodic thermostat run."""
    T = res.node(node)
    return {"heater": heater, "duty": res.duty.get(heater, 0.0),
            "energy_per_orbit_Wh": res.heater_energy_J.get(heater, 0.0) / 3600.0,
            "T_min_C": float(T.min() - 273.15), "T_max_C": float(T.max() - 273.15),
            "T_mean_C": float(T.mean() - 273.15)}


__all__ = ["authority", "sink_temperature", "required_power_hand", "installed_power",
           "required_power_network", "network_rise", "thermostat_summary"]
