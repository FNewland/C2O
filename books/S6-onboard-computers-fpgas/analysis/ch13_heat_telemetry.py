#!/usr/bin/env python3
"""S6 Ch 13 -- design-review check: the OBDH model's heat-dissipation telemetry (0x031F) against
the board power used by the thermal and power models.

Route 1 (formula, obdh_basic.py tick(): application image)
    P = 12 + cpu_load/10 * 2 + mode_heat,  mode_heat = {NOMINAL 3, SAFE 0.5, EMERGENCY 6} W
    with cpu_load = cpu_baseline_pct (35 %, obdh.yaml) + mode offset {0, -10, +20} %
Route 2 (measured): the SimulationEngine run headless, application booted, 300 s in NOMINAL,
    then SAFE and EMERGENCY by OBC_SET_MODE (S8.1 func 50); mean of 0x031F per mode.
Reference: tcs.yaml default_dissipation_w.obc 3.0 W and dissipation split (OBC 3 W + PDU 3 W
of eps.yaml obc_power_w 6.0); GR712RC 1.5 W at 80 MHz.
"""
import json, os, sys, tempfile, logging
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SIM = REPO / "sim"
for pkg in ("smo-common", "smo-simulator"):
    sys.path.insert(0, str(SIM / "packages" / pkg / "src"))
_SCR = Path(__file__).resolve().parent / "_scratch"; _SCR.mkdir(exist_ok=True)  # keep dumps inside the volume
os.environ.setdefault("SMO_DUMP_DIR", tempfile.mkdtemp(prefix="s6ch13_", dir=_SCR))
logging.disable(logging.WARNING)
import yaml  # noqa
obdh = yaml.safe_load((SIM / "configs/eosat1/subsystems/obdh.yaml").read_text())
base = float(obdh["cpu_baseline_pct"])
R = {"formula": {}}
for name, off, mh in (("NOMINAL", 0, 3.0), ("SAFE", -10, 0.5), ("EMERGENCY", 20, 6.0)):
    cpu = base + off
    R["formula"][name] = {"cpu_pct": cpu, "P_W": 12 + cpu / 10 * 2 + mh}
from smo_simulator.engine import SimulationEngine  # noqa
eng = SimulationEngine(SIM / "configs/eosat1", speed=1.0)
def tc(*d):
    r = eng._dispatcher.dispatch(8, 1, bytes(d), None)
    assert r.error is None, r.error
tc(55)
for _ in range(30):
    eng._tick_once(1.0)
meas = {}
for name, mode in (("NOMINAL", 0), ("SAFE", 1), ("EMERGENCY", 2)):
    tc(50, mode)
    for _ in range(20):
        eng._tick_once(1.0)
    vals = []
    for _ in range(300):
        eng._tick_once(1.0)
        vals.append(float(eng.params.get(0x031F)))
    meas[name] = {"mean_W": sum(vals) / len(vals), "min_W": min(vals), "max_W": max(vals),
                  "obc_mode": eng.params.get(0x0300)}
R["measured"] = meas
R["thermal_model_obc_W"] = 3.0
R["eps_obc_line_W"] = 6.0
R["ratio_nominal_to_board"] = R["formula"]["NOMINAL"]["P_W"] / 3.0
R["ratio_nominal_to_line"] = R["formula"]["NOMINAL"]["P_W"] / 6.0
R["ratio_nominal_to_spacecraft_load_28p8W"] = R["formula"]["NOMINAL"]["P_W"] / 28.8
(HERE / "results_ch13_heat.json").write_text(json.dumps(R, indent=1))
print(json.dumps(R, indent=1))
