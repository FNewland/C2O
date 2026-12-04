#!/usr/bin/env python3
"""Run helper for the Chapter 6 and 8 simulator cases (not a result script).

Drives the EOSAT-1 AOCS model (AOCSBasicModel, sim/packages/smo-simulator)
stand-alone, configured from sim/configs/eosat1/subsystems/aocs.yaml as the
engine does, with the ECI orbit, Sun and eclipse of analysis/ch05_env.py
(circular 513 km, 97.39 deg, configured TLE epoch and RAAN). The simulator is
imported as a program under test; nothing from it is copied into the book.
"""
from __future__ import annotations

import math
import random
from types import SimpleNamespace

import numpy as np

import ch05_env as E
from smo_simulator.models.aocs_basic import AOCSBasicModel


def orbit_ns(t: float, day: float = 94.0):
    """Orbit stub for AOCSBasicModel.tick at t s after the start of `day`
    (day 94 = minimum |beta|, longest eclipse)."""
    e = E.env(day * 86400.0 + t)
    r, v = e["r"], e["v"]
    alpha = math.atan2(r[1], r[0])
    lon = math.degrees((alpha - E.gmst(e["jd"]) + math.pi) % (2 * math.pi) - math.pi)
    lat = math.degrees(math.asin(r[2] / np.linalg.norm(r)))
    return SimpleNamespace(
        pos_eci=(r / 1e3).tolist(), vel_eci=(v / 1e3).tolist(),
        sun_eci=e["sun"].tolist(), in_eclipse=bool(e["eclipse"]),
        solar_beta_deg=math.degrees(e["beta"]), lat_deg=lat, lon_deg=lon,
        alt_km=E.H_KM, vel_x=0.0, vel_y=7.6, vel_z=0.0, in_contact=False)


def make_model(seed: int = 1) -> AOCSBasicModel:
    m = AOCSBasicModel()
    m.configure(dict(E.AOCS))
    m.rng = random.Random(seed)
    return m


def settle_nominal(m, t0: float = 0.0, n: int = 1200, day: float = 94.0):
    m.handle_command({"command": "st_power", "unit": 1, "on": True})
    m.handle_command({"command": "set_mode", "mode": 4})
    p: dict = {}
    for k in range(n):
        m.tick(1.0, orbit_ns(t0 + k, day), p)
    return t0 + n, p
