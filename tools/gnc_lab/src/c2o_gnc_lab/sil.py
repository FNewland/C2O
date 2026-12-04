"""Software-in-the-loop route against the EOSAT-1 simulator.

P1 scope: run the simulator's AOCS model, configured from a gnc_lab export, as a separate
program and compare its detumble with gnc_lab's own prediction for the same geometry.

* ``run_simulator_detumble`` writes ``job.json`` and the driver
  (the simulator's ``sim/tools/aocs_headless.py``) to a temporary directory and runs it with
  ``c2o_core.external.run_external([python, -I, -B, driver])``. The GPL simulator is loaded
  only by that separate interpreter; no gnc_lab module imports it (TOOL_MAP principle 8). The
  driver first validates the exported ``aocs.yaml`` with the simulator's own configuration
  schema, so "the simulator can load it" is checked by the simulator itself.
* ``predict_detumble`` runs gnc_lab's closed loop with the simulator's sensor pipeline
  (magnetometer noise 50 nT, 1 s sampling, IIR weight 0.3 on the differenced field, 1 s
  control) on the same circular orbit, phase and Earth rotation angle.

The two models differ in detail (the simulator adds gyro-based exit logic, its own field
evaluation and mode guards), so the comparison is a ratio with a tolerance given in the case,
not an exact match. The live route over the simulator's TC/TM interface (server with
``--config DIR``, telecommands through the MCS) is not built yet (README).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

from . import dynamics as D

DATA = Path(__file__).resolve().parent / "data"


def sim_sources(repo: Path) -> list[str]:
    return [str(repo / "sim" / "packages" / "smo-simulator" / "src"),
            str(repo / "sim" / "packages" / "smo-common" / "src")]


def sim_driver(repo: Path) -> Path:
    """The simulator's own headless AOCS runner (GPL-3.0, part of sim/)."""
    return repo / "sim" / "tools" / "aocs_headless.py"


def simulator_available(repo: Path | None) -> bool:
    if repo is None:
        return False
    return all(Path(p).is_dir() for p in sim_sources(repo)) and sim_driver(repo).is_file()


def run_simulator_detumble(repo: Path, aocs_yaml: Path, omega0, duration: float = 4 * 5669.0,
                           dt: float = 1.0, alt_km: float = 513.0, inc_deg: float = 97.39,
                           beta_deg: float = -20.8, phase0_deg: float = 0.0,
                           gmst0_deg: float = 0.0, seed: int = 1, trace_every: int = 10,
                           timeout: float = 900.0) -> dict:
    from c2o_core.external import run_external
    job = {"sim_src": sim_sources(repo), "aocs_yaml": str(Path(aocs_yaml).resolve()),
           "scenario": "detumble", "omega0_rad_s": [float(x) for x in omega0],
           "duration_s": duration, "dt_s": dt, "alt_km": alt_km, "inc_deg": inc_deg,
           "beta_deg": beta_deg, "phase0_deg": phase0_deg, "gmst0_deg": gmst0_deg,
           "seed": seed, "trace_every": trace_every}
    res = run_external([sys.executable, "-I", "-B", "driver.py"],
                       inputs={"driver.py": sim_driver(repo).read_text(encoding="utf-8"),
                               "job.json": json.dumps(job)},
                       timeout=timeout, version_args=None)
    if not res.ok:
        raise RuntimeError(f"simulator driver failed: {res.stderr[-2000:]}")
    out = json.loads(res.files["out.json"].read_text(encoding="utf-8"))
    out["program"] = {"cmd": "python -I -B driver.py", "python": sys.version.split()[0]}
    return out


def predict_detumble(inertia, k: float, m_max: float, omega0, duration: float = 4 * 5669.0,
                     alt: float = 513e3, inc_deg: float = 97.39, phase0_deg: float = 0.0,
                     gmst0_deg: float = 0.0, exit_rate: float = 0.5 * D.DEG, exit_hold: float = 30.0,
                     mag_sigma: float = 50e-9, seed: int = 1, ideal: bool = False) -> dict:
    orb = D.CircularOrbit(alt, math.radians(inc_deg), u0=math.radians(phase0_deg),
                          gmst0=math.radians(gmst0_deg))
    env = D.Environment(orb)
    sc = D.Spacecraft(inertia, rod_max_dipole=m_max)
    ms = D.ModeSettings(mode="detumble", bdot_gain=k, exit_rate=exit_rate, exit_hold=exit_hold)
    if ideal:
        sens, h, cdt = D.Sensors(mag_period=0.5), 0.5, 0.5
    else:
        sens, h, cdt = D.Sensors(mag_sigma=mag_sigma, mag_period=1.0, bdot_filter=0.3), 0.5, 1.0
    r = D.simulate(sc, env, ms, sens, q0=[0, 0, 0, 1.0], omega0=omega0, duration=duration, h=h,
                   ctrl_dt=cdt, seed=seed, record_every=10)
    return {"t_exit_s": r.exit_time, "mean_dipole_am2": float(np.linalg.norm(r.dipole, axis=1).mean()),
            "trace": [[float(t), math.degrees(float(np.linalg.norm(w)))] for t, w in zip(r.t, r.omega)]}
