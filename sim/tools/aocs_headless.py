#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Headless AOCS scenario runner for the EOSAT-1 simulator.

Runs one AOCS scenario (currently "detumble") through the simulator's own AOCS model, with no
server or UI. It is part of the simulator (GPL-3.0) and is called as a separate program by
outside tools such as c2o-gnc_lab (MIT), which keeps the licences apart (TOOL_MAP principle 8).

Usage: python -I -B aocs_headless.py   (run in a directory holding job.json)
Input job.json: sim_src (list of source paths), aocs_yaml (path), scenario, omega0_rad_s,
duration_s, dt_s, alt_km, inc_deg, beta_deg, phase0_deg, gmst0_deg, seed, trace_every.
Output out.json: loaded (bool), schema_error, t_exit_s, mode_final, trace [[t, |w| deg/s]].
The model is driven through its public interface: configure(dict) with a configuration
validated by the simulator's own schema, handle_command({...}) and tick(dt, orbit_state, params).
"""
import json
import math
import random
import sys
from types import SimpleNamespace

job = json.load(open("job.json", encoding="utf-8"))
for p in job["sim_src"]:
    sys.path.insert(0, p)
import numpy as np
import yaml
from smo_common.config.schemas import AOCSConfig
from smo_simulator.models.aocs_basic import AOCSBasicModel

out = {"loaded": False}
cfg = yaml.safe_load(open(job["aocs_yaml"], encoding="utf-8"))
try:
    valid = AOCSConfig.model_validate(cfg).model_dump()
    out["loaded"] = True
except Exception as exc:  # the simulator would refuse this file at start-up
    out["schema_error"] = str(exc)
    json.dump(out, open("out.json", "w", encoding="utf-8"))
    sys.exit(0)

MU, RE_KM, WE, DEG = 3.986004418e14, 6378.137, 7.2921159e-5, math.pi / 180.0
r_km = RE_KM + job["alt_km"]
n = math.sqrt(MU / (r_km * 1e3) ** 3)
v_kms = math.sqrt(MU / (r_km * 1e3)) / 1e3
inc = job["inc_deg"] * DEG
X = np.array([1.0, 0.0, 0.0])
J = np.array([0.0, math.cos(inc), math.sin(inc)])
NRM = np.cross(X, J)
b = job["beta_deg"] * DEG
SUN = math.cos(b) * X + math.sin(b) * NRM


def state(t):
    ph = job["phase0_deg"] * DEG + n * t
    r = r_km * (math.cos(ph) * X + math.sin(ph) * J)
    v = v_kms * (-math.sin(ph) * X + math.cos(ph) * J)
    g = job["gmst0_deg"] * DEG + WE * t
    lon = (math.degrees(math.atan2(r[1], r[0]) - g) + 180.0) % 360.0 - 180.0
    lat = math.degrees(math.asin(r[2] / r_km))
    rs = float(r @ SUN)
    ecl = rs < 0.0 and float(np.linalg.norm(r - rs * SUN)) < RE_KM
    return SimpleNamespace(pos_eci=r, vel_eci=v, sun_eci=SUN, in_eclipse=ecl,
                           solar_beta_deg=job["beta_deg"], lat_deg=lat, lon_deg=lon,
                           alt_km=r_km - RE_KM, vel_x=v[0], vel_y=v[1], vel_z=v[2],
                           in_contact=False)


m = AOCSBasicModel()
m.configure(valid)
m.rng = random.Random(job["seed"])
if job["scenario"] == "detumble":
    m._state.omega_true = list(job["omega0_rad_s"])
    m.handle_command({"command": "set_mode", "mode": 2})
    t, dt, trace = 0.0, job["dt_s"], []
    k = 0
    while t < job["duration_s"] - 1e-9:
        m.tick(dt, state(t), {})
        t += dt
        k += 1
        if k % job["trace_every"] == 0:
            trace.append([t, math.degrees(float(np.linalg.norm(m._state.omega_true)))])
        if m._state.mode != 2:
            break
    out.update(t_exit_s=(t if m._state.mode != 2 else None), mode_final=int(m._state.mode),
               trace=trace)
json.dump(out, open("out.json", "w", encoding="utf-8"))
