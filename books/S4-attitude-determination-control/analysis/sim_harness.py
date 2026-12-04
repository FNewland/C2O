#!/usr/bin/env python3
"""Shared harness for the S4 Chapter 9-12 simulator runs.

Drives the EOSAT-1 AOCS model (sim/packages/smo-simulator, AOCSBasicModel)
stand-alone, as the simulator's own unit tests do, but with an explicit ECI
orbit state so the geometry is that of EOSAT-1 rather than the tests' stub:

  * circular orbit, radius R_E + 513 km [orbit.yaml altitude_km], inclination
    97.39 deg [orbit.yaml TLE], orbit rate n = sqrt(mu/r^3);
  * Sun direction fixed for the run with the stated beta angle (O1 range
    -20.8 to -31.2 deg; negative beta puts the Sun on the -Y side);
  * Earth rotation through the longitude passed to the model, so the
    model's tilted dipole (smo_common.attitude.igrf_dipole_eci) turns with
    the Earth at 7.292e-5 rad/s;
  * cylindrical Earth shadow for in_eclipse.

The model is configured from sim/configs/eosat1/subsystems/aocs.yaml exactly
as the engine does (AOCSBasicModel.configure(dict)). The simulator is GPL-3.0
and is imported here only as a program under test: nothing from it is copied
into the book. The book's analysis scripts that use this harness are
labelled sim_*.py.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
for p in ("sim/packages/smo-simulator/src", "sim/packages/smo-common/src"):
    sys.path.insert(0, str(REPO / p))

from smo_common import attitude as att                      # noqa: E402
from smo_simulator.models import aocs_basic                  # noqa: E402
from smo_simulator.models.aocs_basic import AOCSBasicModel   # noqa: E402

MU = 3.986004418e14
RE_KM = 6378.137
WE = 7.2921159e-5
DEG = math.pi / 180.0


def load_cfg(rel: str = "subsystems/aocs.yaml") -> dict:
    with open(CFG / rel, encoding="utf-8") as f:
        return yaml.safe_load(f)


class Orbit:
    """Circular EOSAT-1 orbit with a fixed Sun at angle beta."""

    def __init__(self, alt_km: float = 513.0, inc_deg: float = 97.39,
                 beta_deg: float = -20.8, phase0_deg: float = 0.0,
                 gmst0_deg: float = 0.0, sun_phase_deg: float = 0.0):
        self.r_km = RE_KM + alt_km
        self.n = math.sqrt(MU / (self.r_km * 1e3) ** 3)
        self.v_kms = math.sqrt(MU / (self.r_km * 1e3)) / 1e3
        inc = inc_deg * DEG
        self.x = np.array([1.0, 0.0, 0.0])
        self.j = np.array([0.0, math.cos(inc), math.sin(inc)])
        self.nrm = np.cross(self.x, self.j)
        b = beta_deg * DEG
        ps = sun_phase_deg * DEG
        self.sun = (math.cos(b) * (math.cos(ps) * self.x + math.sin(ps) * self.j)
                    + math.sin(b) * self.nrm)
        self.phase0 = phase0_deg * DEG
        self.gmst0 = gmst0_deg * DEG
        self.beta = beta_deg

    def state(self, t: float) -> SimpleNamespace:
        ph = self.phase0 + self.n * t
        r = self.r_km * (math.cos(ph) * self.x + math.sin(ph) * self.j)
        v = self.v_kms * (-math.sin(ph) * self.x + math.cos(ph) * self.j)
        gmst = self.gmst0 + WE * t
        lon = math.degrees(math.atan2(r[1], r[0]) - gmst)
        lon = (lon + 180.0) % 360.0 - 180.0
        lat = math.degrees(math.asin(r[2] / self.r_km))
        rs = float(r @ self.sun)
        perp = np.linalg.norm(r - rs * self.sun)
        ecl = (rs < 0.0) and (perp < RE_KM)
        return SimpleNamespace(
            pos_eci=r, vel_eci=v, sun_eci=self.sun, in_eclipse=ecl,
            solar_beta_deg=self.beta, lat_deg=lat, lon_deg=lon,
            alt_km=self.r_km - RE_KM, vel_x=v[0], vel_y=v[1], vel_z=v[2],
            in_contact=False)

    def nadir_quat(self, t: float) -> np.ndarray:
        st = self.state(t)
        C = aocs_basic.nominal_body_dcm(np.asarray(st.pos_eci) * 1e3,
                                        np.asarray(st.vel_eci) * 1e3)
        return att.dcm_to_quat(C)


def make_model(overrides: dict | None = None, seed: int | None = None) -> AOCSBasicModel:
    cfg = load_cfg()
    if overrides:
        for path, val in overrides.items():
            d = cfg
            keys = path.split(".")
            for k in keys[:-1]:
                d = d.setdefault(k, {})
            d[keys[-1]] = val
    m = AOCSBasicModel()
    m.configure(cfg)
    if seed is not None:
        import random
        m.rng = random.Random(seed)
    return m


def run(model, orbit, t0, t1, dt=1.0, params=None, record=None, stop=None):
    """Tick the model from t0 to t1; record(model, t, orbit_state) -> dict."""
    params = {} if params is None else params
    rows = []
    t = t0
    while t < t1 - 1e-9:
        st = orbit.state(t)
        model.tick(dt, st, params)
        t += dt
        if record is not None:
            rows.append(record(model, t, st))
        if stop is not None and stop(model, t):
            break
    return rows, t
